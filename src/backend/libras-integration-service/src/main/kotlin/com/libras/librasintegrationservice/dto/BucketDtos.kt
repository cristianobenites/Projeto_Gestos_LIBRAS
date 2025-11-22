package com.libras.librasintegrationservice.dto

import com.fasterxml.jackson.annotation.JsonProperty
import java.io.Serializable

data class IncomingPayloadBucket(
    val status: String?,
    val statusCode: Int?,
    @JsonProperty("language")
    val language: String,
    val type: String,
    val normalization: NormalizationDto
) : Serializable

data class WordLetterDto(
    val char: String,
    val storageKey: String,
    val mediaType: String,
    // val encoding: String,
    val sizeBytes: Long,
    val data: String
) : Serializable

data class WordBlockDto(
    val token: String,
    val letters: List<WordLetterDto>
) : Serializable

data class BucketResolveResponse(
    val status: String,
    val statusCode: Int,
    val request: Map<String, Any>,
    val resolution: Map<String, Any>,
    val counts: Map<String, Int>,
    val missing: List<String>? = null,
    val items: List<Any>? = null,
    val words: List<WordBlockDto>? = null,
    val message: String? = null
) : Serializable
