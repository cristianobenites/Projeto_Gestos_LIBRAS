package com.libras.librasbucketservice.domain.model

data class IncomingPayload(
    val language: String,            // "pt-br" | "en-us"
    val type: String,               // "text" | "letter"
    val normalization: NormalizationDto
)

data class NormalizationDto(
    val neutralText: String,
    val tokens: List<String>,
    val lengthWords: Int,
    val lengthLetters: Int,
    val lettersByToken: List<List<String>>
)

data class WordLetter(
    val char: String,          // letra ou a palavra inteira (no modo TEXT)
    val storageKey: String,    // gs://bucket/path.ext
    val mediaType: String,
    val sizeBytes: Long,
    val data: String           // base64
)

data class WordBlock(
    val token: String,             // token normalizado da palavra
    val letters: List<WordLetter>  // mídias associadas
)

data class ItemResult(
    val kind: Kind,                 // word | letter
    val input: Map<String, Any>,    // infos da entrada (token, letters, etc.)
    val storageKey: String,
    val mediaType: String,
    val sizeBytes: Long,
    val data: String                // base64
)

data class ResolveResponse(
    val status: String,                 // "ok" | "partial"
    val statusCode: Int,                // 200 | 206
    val request: Map<String, Any>,      // linguagem, type...
    val resolution: Map<String, Any>,   // strategy, basePath etc.
    val counts: Map<String, Int>,       // requested, found, missing
    val missing: List<String>?,         // tokens não encontrados
    val items: List<ItemResult>?,       // opcional – lista flat
    val words: List<WordBlock>?         // agrupado por palavra
)
