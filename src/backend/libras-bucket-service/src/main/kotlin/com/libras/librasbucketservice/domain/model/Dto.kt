package com.libras.librasbucketservice.domain.model

data class NormalizationDto(
    val neutralText: String?,
    val tokens: List<String>?,
    val lengthWords: Int?,
    val lengthLetters: Int?,
    val lettersByToken: List<List<String>>
)

data class IncomingPayload(
    val status: String?,
    val statusCode: Int?,
    val langage: String,
    val type: String,
    val normalization: NormalizationDto
)

data class ItemResult(
    val kind: Kind,
    val input: Map<String, Any>,
    val storageKey: String,
    val mediaType: String,
    val encoding: String = "base64",
    val sizeBytes: Long,
    val data: String
)

data class ResolveResponse(
    val status: String,
    val statusCode: Int,
    val request: Map<String, Any>,
    val resolution: Map<String, Any>,
    val counts: Map<String, Int>,
    val missing: List<String>? = null,
    val items: List<ItemResult>? = null,
    val words: List<WordBlock>? = null,
    val message: String? = null
)

data class WordLetter(
    val char: String,
    val storageKey: String,
    val mediaType: String,
    val encoding: String = "base64",
    val sizeBytes: Long,
    val data: String
)

data class WordBlock(
    val token: String,
    val letters: List<WordLetter>
)
