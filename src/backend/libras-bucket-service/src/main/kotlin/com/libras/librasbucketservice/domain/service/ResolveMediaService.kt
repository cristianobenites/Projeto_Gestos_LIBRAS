package com.libras.librasbucketservice.domain.service

import com.libras.librasbucketservice.common.error.BadRequestException
import com.libras.librasbucketservice.common.error.NotFoundException
import com.libras.librasbucketservice.domain.model.*
import com.libras.librasbucketservice.repository.MediaRepository
import com.libras.librasbucketservice.repository.RepoHit
import org.springframework.beans.factory.annotation.Value
import org.springframework.stereotype.Service
import java.text.Normalizer
import java.util.Base64

@Service
class ResolveMediaService(
    private val mediaRepository: MediaRepository,
    @param:Value("\${assets.gcs.bucket}") private val bucket: String,
    @param:Value("\${assets.try-extensions:png,jpg,jpeg,webp,gif,mp4,webm}") private val tryExtensionsProp: String
) {

    private val tryExtensions: List<String> =
        tryExtensionsProp.split(",")
            .map { it.trim().lowercase() }
            .filter { it.isNotEmpty() }

    fun resolve(payload: IncomingPayload): ResolveResponse {
        val lang = normalizeLang(payload.language)

        val resolveType = when (payload.type.lowercase()) {
            "text" -> ResolveType.TEXT
            "letter" -> ResolveType.LETTER
            else -> throw BadRequestException("type inválido: ${payload.type} (use 'text' ou 'letter').")
        }

        val strategy = when (resolveType) {
            ResolveType.TEXT -> Strategy.WORDS
            ResolveType.LETTER -> Strategy.LETTERS
        }

        val basePath = when (strategy) {
            Strategy.WORDS -> "$lang/words"
            Strategy.LETTERS -> "$lang/letters"
        }

        data class Req(
            val wordIndex: Int,
            val kind: Kind,
            val token: String,
            val letters: List<String>
        )

        val requests: List<Req> = when (strategy) {
            Strategy.WORDS -> {
                payload.normalization.lettersByToken.mapIndexed { wIdx, letters ->
                    val token = normalizeToken(letters.joinToString(""))
                    Req(
                        wordIndex = wIdx,
                        kind = Kind.word,
                        token = token,
                        letters = letters
                    )
                }
            }

            Strategy.LETTERS -> {
                val list = mutableListOf<Req>()
                payload.normalization.lettersByToken.forEachIndexed { wIdx, letters ->
                    letters.forEach { ch ->
                        list += Req(
                            wordIndex = wIdx,
                            kind = Kind.letter,
                            token = normalizeToken(ch),
                            letters = listOf(ch)
                        )
                    }
                }
                list
            }
        }

        val items = mutableListOf<ItemResult>()
        val missingTokens = mutableListOf<String>()

        val wordLettersMap: MutableMap<Int, MutableList<WordLetter>> = mutableMapOf()

        for (req in requests) {
            val objectBase = "$basePath/${req.token}"
            val hit = findObjectInBucket(objectBase)

            if (hit == null) {
                if (!missingTokens.contains(req.token)) {
                    missingTokens += req.token
                }
                continue
            }

            val storageKey = "gs://$bucket/${hit.objectName}"
            val base64 = Base64.getEncoder().encodeToString(hit.bytes)

            val inputMap: Map<String, Any> = when (req.kind) {
                Kind.word -> mapOf(
                    "token" to req.token,
                    "letters" to req.letters
                )

                Kind.letter -> mapOf(
                    "letter" to req.token
                )
            }

            val item = ItemResult(
                kind = req.kind,
                input = inputMap,
                storageKey = storageKey,
                mediaType = hit.contentType ?: "application/octet-stream",
                sizeBytes = hit.bytes.size.toLong(),
                data = base64
            )
            items += item

            val lettersList = wordLettersMap.getOrPut(req.wordIndex) { mutableListOf() }

            when (resolveType) {
                ResolveType.LETTER -> {
                    val ch = req.letters.firstOrNull() ?: ""
                    lettersList += WordLetter(
                        char = ch,
                        storageKey = storageKey,
                        mediaType = item.mediaType,
                        sizeBytes = item.sizeBytes,
                        data = item.data
                    )
                }

                ResolveType.TEXT -> {
                    lettersList.clear()
                    val wordTokenOriginal = req.letters.joinToString("")
                    lettersList += WordLetter(
                        char = wordTokenOriginal,
                        storageKey = storageKey,
                        mediaType = item.mediaType,
                        sizeBytes = item.sizeBytes,
                        data = item.data
                    )
                }
            }
        }

        if (items.isEmpty()) {
            throw NotFoundException("Nenhuma mídia encontrada para a requisição.")
        }

        val words: List<WordBlock> =
            payload.normalization.lettersByToken.mapIndexed { index, letters ->
                val wordToken = normalizeToken(letters.joinToString(""))
                val lettersForWord = wordLettersMap[index] ?: mutableListOf()
                WordBlock(
                    token = wordToken,
                    letters = lettersForWord
                )
            }

        val counts = mapOf(
            "requested" to requests.size,
            "found" to items.size,
            "missing" to missingTokens.size
        )

        val status = if (missingTokens.isEmpty()) "ok" else "partial"
        val code = if (missingTokens.isEmpty()) 200 else 206

        val requestInfo: Map<String, Any> = mapOf(
            "language" to payload.language,
            "type" to payload.type
        )

        val resolutionInfo: Map<String, Any> = mapOf(
            "strategy" to strategy.name,
            "basePath" to basePath,
            "responseMode" to "grouped-by-word"
        )

        return ResolveResponse(
            status = status,
            statusCode = code,
            request = requestInfo,
            resolution = resolutionInfo,
            counts = counts,
            missing = if (missingTokens.isEmpty()) null else missingTokens,
            items = items,
            words = words
        )
    }

    private fun findObjectInBucket(objectBase: String): RepoHit? {
        for (ext in tryExtensions) {
            val candidateLower = "$objectBase.$ext".lowercase()
            val candidateUpper = "$objectBase.$ext".uppercase()

            val lowerHit = mediaRepository.getObject(bucket, candidateLower)
            if (lowerHit != null) return lowerHit

            val upperHit = mediaRepository.getObject(bucket, candidateUpper)
            if (upperHit != null) return upperHit
        }
        return null
    }

    private fun normalizeLang(lang: String): String =
        when (lang.lowercase()) {
            "pt-br", "ptbr", "pt_br" -> "ptbr"
            "en-us", "enus", "en_us" -> "enus"
            else -> throw BadRequestException("language inválido: $lang (use 'pt-br' ou 'en-us').")
        }

    private fun normalizeToken(s: String): String {
        val lower = s.lowercase()
        val normalized = Normalizer.normalize(lower, Normalizer.Form.NFD)
        return normalized
            .replace("\\p{M}+".toRegex(), "")     // remove acentos
            .replace("[^a-z0-9]".toRegex(), "")   // deixa só a-z e 0-9
    }
}
