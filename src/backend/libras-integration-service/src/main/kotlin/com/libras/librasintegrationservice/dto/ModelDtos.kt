package com.libras.librasintegrationservice.dto

data class ModelStartSessionRequest(
    val language: String,
    val type: String, // "text" | "letter"
    val normalization: NormalizationDto
)

data class ModelSessionProgressResponse(
    val status: String,
    val language: String,
    val type: String,
    val currentLetter: String? = null,
    val currentWord: String? = null,
    val currentIndex: Int? = null,
    val currentHoldTime: Double? = null,
    val requiredHoldTime: Double? = null,
    val isCorrect: Boolean,
    val attempts: Int,
    val completedLettersCount: Int? = null,
    val totalLetters: Int? = null,
    val completedWords: List<String>? = null,
    val totalWords: Int? = null,
    val lastPredictedLabel: String? = null,
    val lastPredictedConfidence: Double? = null
)

data class ModelSessionStopResponse(
    val status: String,
    val language: String,
    val type: String,
    val tokens: List<String>,
    val recognized: Map<String, Any>,
    val summary: Map<String, Any>
)
