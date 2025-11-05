package com.libras.librasbucketservice.common.error

import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.ExceptionHandler
import org.springframework.web.bind.annotation.RestControllerAdvice

@RestControllerAdvice
class GlobalExceptionHandler {

    @ExceptionHandler(ApiException::class)
    fun onApi(ex: ApiException): ResponseEntity<Map<String, Any>> =
        ResponseEntity.status(ex.httpStatus).body(
            mapOf(
                "status" to "error",
                "statusCode" to ex.httpStatus,
                "message" to ex.message
            )
        )

    @ExceptionHandler(Exception::class)
    fun onAny(ex: Exception): ResponseEntity<Map<String, Any>> =
        ResponseEntity.status(500).body(
            mapOf(
                "status" to "error",
                "statusCode" to 500,
                "message" to (ex.message ?: "internal error")
            )
        )
}