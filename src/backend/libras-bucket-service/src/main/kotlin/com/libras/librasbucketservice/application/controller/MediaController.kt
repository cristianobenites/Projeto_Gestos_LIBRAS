package com.libras.librasbucketservice.application.controller

import com.libras.librasbucketservice.domain.model.IncomingPayload
import com.libras.librasbucketservice.domain.model.ResolveResponse
import com.libras.librasbucketservice.domain.service.ResolveMediaService
import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.*

@RestController
@RequestMapping("/resolve")
class MediaController(
    private val service: ResolveMediaService
) {
    @PostMapping
    fun resolve(@RequestBody payload: IncomingPayload): ResponseEntity<ResolveResponse> {
        val resp = service.resolve(payload)
        return ResponseEntity.status(resp.statusCode).body(resp)
    }
}