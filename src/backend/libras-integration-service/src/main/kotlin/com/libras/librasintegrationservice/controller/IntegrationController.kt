package com.libras.librasintegrationservice.controller

import com.libras.librasintegrationservice.domain.entity.IntegrationSession
import com.libras.librasintegrationservice.domain.repository.IntegrationSessionRepository
import com.libras.librasintegrationservice.dto.IntegratedTranslateRequest
import com.libras.librasintegrationservice.dto.IntegratedTranslateResponse
import com.libras.librasintegrationservice.dto.ModelStartSessionRequest
import com.libras.librasintegrationservice.service.IntegrationService
import com.libras.librasintegrationservice.service.ModelClient
import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.*
import java.time.OffsetDateTime

@RestController
@RequestMapping("/api/v1/integration")
class IntegrationController(
    private val integrationService: IntegrationService,
    private val modelClient: ModelClient,
    private val sessionRepository: IntegrationSessionRepository
) {

    @PostMapping("/translate")
    fun translate(
        @RequestBody req: IntegratedTranslateRequest
    ): ResponseEntity<IntegratedTranslateResponse> {
        val resp = integrationService.translateAndResolveMedia(req)
        return ResponseEntity.ok(resp)
    }

    @PostMapping("/session/start")
    fun startSession(
        @RequestBody req: IntegratedTranslateRequest
    ): ResponseEntity<Any> {

        val chatbotResult = integrationService.normalizeOnly(req)

        sessionRepository.save(
            IntegrationSession(
                language = req.language,
                type = req.type,  // "text" ou "letter"
                startedAt = java.time.OffsetDateTime.now()
            )
        )

        val modelRequest = ModelStartSessionRequest(
            language = req.language,
            type = req.type, // "text" ou "letter"
            normalization = chatbotResult.normalization
        )

        val modelResp = modelClient.startSession(modelRequest)

        return ResponseEntity.ok(
            mapOf(
                "status" to "session_started",
                "language" to req.language,
                "type" to req.type,
                "normalization" to chatbotResult.normalization,
                "modelResponse" to modelResp
            )
        )
    }

    @GetMapping("/session/progress")
    fun sessionProgress(
        @RequestParam language: String
    ): ResponseEntity<Map<String, Any>> {
        val progress = modelClient.getProgress(language)
        return ResponseEntity.ok(progress)
    }

    @PostMapping("/session/stop")
    fun stopSession(
        @RequestParam language: String
    ): ResponseEntity<Map<String, Any>> {

        val lastSession = sessionRepository
            .findFirstByLanguageOrderByStartedAtDesc(language)

        if (lastSession != null && lastSession.endedAt == null) {
            val updated = lastSession.copy(endedAt = OffsetDateTime.now())
            sessionRepository.save(updated)
        }
        val result = modelClient.stopSession(language)
        return ResponseEntity.ok(result)
    }
}
