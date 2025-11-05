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
    private val repo: MediaRepository,
    @param:Value("\${assets.gcs.bucket}") private val bucket: String,
    @param:Value("\${assets.try-extensions:png,jpg,jpeg,webp,gif,mp4,webm}") private val tryExtensionsProp: String
) {

    private val tryExtensions: List<String> =
        tryExtensionsProp.split(",").map { it.trim().lowercase() }.filter { it.isNotEmpty() }

    fun resolve(payload: IncomingPayload): ResolveResponse {
        val lang = normalizeLang(payload.langage)
        val type = payload.type.lowercase()
        val strategy = when (type) {
            "text" -> Strategy.WORDS
            "letter" -> Strategy.LETTERS
            else -> throw BadRequestException("type inválido: $type (use 'text' ou 'letter').")
        }

        val basePath = when (strategy) {
            Strategy.WORDS -> "$lang/words"
            Strategy.LETTERS -> "$lang/letters"
        }

        // ---- 1) construir requests mantendo o agrupamento por palavra ----
        // guardamos o índice da palavra para reconstruir a hierarquia no response
        data class IndexedReq(val wordIndex: Int, val req: ResolvedRequest)

        val indexedRequests: List<IndexedReq> = when (strategy) {
            Strategy.WORDS -> payload.normalization.lettersByToken.mapIndexed { wIdx, letters ->
                val token = normalizeToken(letters.joinToString(""))
                IndexedReq(wIdx, ResolvedRequest(kind = Kind.word, token = token, letters = letters))
            }
            Strategy.LETTERS -> {
                val list = mutableListOf<IndexedReq>()
                payload.normalization.lettersByToken.forEachIndexed { wIdx, letters ->
                    letters.forEach { l ->
                        list += IndexedReq(
                            wIdx,
                            ResolvedRequest(kind = Kind.letter, token = normalizeToken(l), letters = listOf(l))
                        )
                    }
                }
                list
            }
        }

        // ---- 2) buscar objetos no GCS (tentando minúsculo e maiúsculo) ----
        val found = mutableListOf<FoundItem>() // mantemos a qual palavra pertence
        val missing = mutableListOf<String>()

        for (ir in indexedRequests) {
            val objectBase = "$basePath/${ir.req.token}"
            var hit: RepoHit? = null

            for (ext in tryExtensions) {
                val candidateLower = "$objectBase.$ext".lowercase()
                val candidateUpper = "$objectBase.$ext".uppercase()
                val gotLower = repo.getObject(bucket, candidateLower)
                val gotUpper = if (gotLower == null) repo.getObject(bucket, candidateUpper) else null
                hit = gotLower ?: gotUpper
                if (hit != null) break
            }

            if (hit == null) {
                missing += ir.req.token
            } else {
                val storageKey = "gs://$bucket/${hit.objectName}"
                val inputMap = when (ir.req.kind) {
                    Kind.word -> mapOf("letters" to ir.req.letters, "token" to ir.req.token)
                    Kind.letter -> mapOf("letter" to ir.req.token)
                }
                val item = ItemResult(
                    kind = ir.req.kind,
                    input = inputMap,
                    storageKey = storageKey,
                    mediaType = hit.contentType ?: "application/octet-stream",
                    sizeBytes = hit.bytes.size.toLong(),
                    data = Base64.getEncoder().encodeToString(hit.bytes)
                )
                found += FoundItem(ir.wordIndex, ir.req, item)
            }
        }

        val counts = mapOf(
            "requested" to indexedRequests.size,
            "found" to found.size,
            "missing" to missing.size
        )

        val resolution = mapOf(
            "strategy" to strategy.name,
            "basePath" to basePath,
            "responseMode" to "grouped-by-token"
        )

        val reqInfo = mapOf(
            "langage" to payload.langage,
            "type" to payload.type
        )

        if (found.isEmpty()) {
            throw NotFoundException("Nenhuma mídia encontrada para a requisição.")
        }

        val words: List<WordBlock> = when (strategy) {
            Strategy.LETTERS -> {
                payload.normalization.lettersByToken.mapIndexed { wIdx, letters ->
                    val wordToken = normalizeToken(letters.joinToString(""))
                    val wordLetters = letters.map { ch ->
                        val token = normalizeToken(ch)
                        val hit = found.firstOrNull { it.wordIndex == wIdx && it.req.kind == Kind.letter && it.req.token == token }?.item
                            ?: return@map WordLetter(
                                char = ch,
                                storageKey = "",
                                mediaType = "application/octet-stream",
                                sizeBytes = 0,
                                data = ""
                            )
                        WordLetter(
                            char = ch,
                            storageKey = hit.storageKey,
                            mediaType = hit.mediaType,
                            sizeBytes = hit.sizeBytes,
                            data = hit.data
                        )
                    }
                    WordBlock(token = wordToken, letters = wordLetters)
                }
            }
            Strategy.WORDS -> {
                payload.normalization.lettersByToken.mapIndexed { wIdx, letters ->
                    val wordToken = normalizeToken(letters.joinToString(""))
                    val hit = found.firstOrNull { it.wordIndex == wIdx && it.req.kind == Kind.word && it.req.token == wordToken }?.item
                    val asLetter = if (hit != null)
                        listOf(
                            WordLetter(
                                char = wordToken,
                                storageKey = hit.storageKey,
                                mediaType = hit.mediaType,
                                sizeBytes = hit.sizeBytes,
                                data = hit.data
                            )
                        )
                    else emptyList()
                    WordBlock(token = wordToken, letters = asLetter)
                }
            }
        }

        val status = if (missing.isEmpty()) "ok" else "partial"
        val code = if (missing.isEmpty()) 200 else 206

        return ResolveResponse(
            status = status,
            statusCode = code,
            request = reqInfo,
            resolution = resolution,
            counts = counts,
            missing = if (missing.isEmpty()) null else missing,
            items = null,
            words = words
        )
    }

    private fun normalizeLang(lang: String): String =
        when (lang.lowercase()) {
            "pt-br", "ptbr", "pt_br" -> "ptbr"
            "en-us", "enus", "en_us" -> "enus"
            else -> throw BadRequestException("langage inválido: $lang (use 'pt-br' ou 'en-us').")
        }

    private fun normalizeToken(s: String): String {
        val lower = s.lowercase()
        val normalized = Normalizer.normalize(lower, Normalizer.Form.NFD)
        return normalized.replace("\\p{M}+".toRegex(), "") // remove acentos
            .replace("[^a-z0-9]".toRegex(), "")
    }

    private data class ResolvedRequest(val kind: Kind, val token: String, val letters: List<String>)
    private data class FoundItem(val wordIndex: Int, val req: ResolvedRequest, val item: ItemResult)
}
