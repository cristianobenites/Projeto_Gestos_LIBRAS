package com.libras.librasintegrationservice.dto

import java.io.Serializable

data class ChatbotRequest(
    val type: String,      // "text" | "word"
    val language: String,  // mantém igual ao serviço
    val message: String
) : Serializable


data class NormalizationDto(
    val neutralText: String,
    val tokens: List<String>,
    val lengthWords: Int,
    val lengthLetters: Int,
    val lettersByToken: List<List<String>>
) : Serializable


data class ChatbotResponse(
    val status: String,
    val statusCode: Int,
    val language: String,
    val type: String,
    val normalization: NormalizationDto
) : Serializable
