package com.libras.librasintegrationservice.dto

data class IntegratedTranslateRequest(
    val type: String,     // "text" | "word"
    val language: String,  // pt-br / en-us
    val message: String
)

data class IntegratedTranslateResponse(
    val status: String = "ok",
    val language: String,
    val type: String,
    val normalization: NormalizationDto,
    val words: List<WordBlockDto>?,
    val missing: List<String>?
)
