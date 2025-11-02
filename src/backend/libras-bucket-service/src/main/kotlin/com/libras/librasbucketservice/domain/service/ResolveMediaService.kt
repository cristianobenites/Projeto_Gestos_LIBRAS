package com.libras.librasbucketservice.domain.service

import com.libras.librasbucketservice.domain.model.Kind
import com.libras.librasbucketservice.domain.model.Strategy
import com.libras.librasbucketservice.common.error.NotFoundException
import com.libras.librasbucketservice.domain.model.IncomingPayload
import com.libras.librasbucketservice.domain.model.ItemResult
import com.libras.librasbucketservice.domain.model.ResolveResponse
import com.libras.librasbucketservice.repository.MediaRepository
import com.libras.librasbucketservice.repository.RepoHit
import org.apache.coyote.BadRequestException
import org.springframework.beans.factory.annotation.Value
import org.springframework.stereotype.Service
import java.text.Normalizer
import java.util.Base64

@Service
class ResolveMediaService(
    private val repo: MediaRepository,
    @param:Value("\${assets.gcs.bucket}") private val bucket: String,
    @param:Value("\${assets.try-extensions:mp4,webm}") private val tryExtensionsProp: String
) {

    private val tryExtensions: List<String> =
        tryExtensionsProp.split(",").map { it.trim() }.filter { it.isNotEmpty() }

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

        val requests = when (strategy) {
            Strategy.WORDS ->
                payload.normalization.lettersByToken.map { letters ->
                    val token = normalizeToken(letters.joinToString(""))
                    ResolvedRequest(kind = Kind.word, token = token, letters = letters)
                }
            Strategy.LETTERS ->
                payload.normalization.lettersByToken.flatten().map { l ->
                    ResolvedRequest(kind = Kind.letter, token = normalizeToken(l), letters = listOf(l))
                }
        }

        val found = mutableListOf<ItemResult>()
        val missing = mutableListOf<String>()

        for (rq in requests) {
            val objectBase = when (rq.kind) {
                Kind.word -> "$basePath/${rq.token}"
                Kind.letter -> "$basePath/${rq.token}"
            }

            var hit: RepoHit? = null
            for (ext in tryExtensions) {
                val candidate = "$objectBase.$ext"
                val got = repo.getObject(bucket, candidate)
                if (got != null) { hit = got; break }
            }

            if (hit == null) {
                missing += rq.token
            } else {
                val storageKey = "gs://$bucket/${hit.objectName}"
                val inputMap = when (rq.kind) {
                    Kind.word -> mapOf("letters" to rq.letters, "token" to rq.token)
                    Kind.letter -> mapOf("letter" to rq.token)
                }
                found += ItemResult(
                    kind = rq.kind,
                    input = inputMap,
                    storageKey = storageKey,
                    mediaType = hit.contentType ?: "application/octet-stream",
                    sizeBytes = hit.bytes.size.toLong(),
                    data = Base64.getEncoder().encodeToString(hit.bytes)
                )
            }
        }

        val counts = mapOf(
            "requested" to requests.size,
            "found" to found.size,
            "missing" to missing.size
        )

        val baseInfo = mapOf(
            "strategy" to strategy.name,
            "basePath" to basePath
        )

        val reqInfo = mapOf(
            "langage" to payload.langage,
            "type" to payload.type
        )

        return when {
            found.isEmpty() -> throw NotFoundException("Nenhuma mídia encontrada para a requisição.")
            missing.isEmpty() -> ResolveResponse(
                status = "ok",
                statusCode = 200,
                request = reqInfo,
                resolution = baseInfo,
                counts = counts,
                items = found
            )
            else -> ResolveResponse(
                status = "partial",
                statusCode = 206,
                request = reqInfo,
                resolution = baseInfo,
                counts = counts,
                missing = missing,
                items = found
            )
        }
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
}