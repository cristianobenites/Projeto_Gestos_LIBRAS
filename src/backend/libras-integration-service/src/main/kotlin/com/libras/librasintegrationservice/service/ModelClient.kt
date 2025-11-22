package com.libras.librasintegrationservice.service

import com.libras.librasintegrationservice.dto.ModelStartSessionRequest
import org.slf4j.LoggerFactory
import org.springframework.beans.factory.annotation.Value
import org.springframework.stereotype.Service
import org.springframework.web.client.RestTemplate
import org.springframework.web.util.UriComponentsBuilder

@Service
class ModelClient(
    private val restTemplate: RestTemplate,
    @Value("\${model.base-url}") private val baseUrl: String
) {

    private val log = LoggerFactory.getLogger(ModelClient::class.java)

    fun startSession(request: ModelStartSessionRequest): Map<String, Any> {
        val url = UriComponentsBuilder
            .fromUriString("$baseUrl/vision/session/start")
            .toUriString()

        log.info("Calling Model vision/session/start at {}", url)

        @Suppress("UNCHECKED_CAST")
        return restTemplate.postForObject(url, request, Map::class.java)
                as Map<String, Any>? ?: emptyMap()
    }

    fun getProgress(language: String): Map<String, Any> {
        val url = UriComponentsBuilder
            .fromUriString("$baseUrl/vision/session/progress")
            .queryParam("language", language)
            .toUriString()

        log.debug("Calling Model vision/session/progress at {}", url)

        @Suppress("UNCHECKED_CAST")
        return restTemplate.getForObject(url, Map::class.java)
                as Map<String, Any>? ?: emptyMap()
    }

    fun stopSession(language: String): Map<String, Any> {
        val url = UriComponentsBuilder
            .fromUriString("$baseUrl/vision/session/stop")
            .queryParam("language", language)
            .toUriString()

        log.info("Calling Model vision/session/stop at {}", url)

        @Suppress("UNCHECKED_CAST")
        return restTemplate.postForObject(url, null, Map::class.java)
                as Map<String, Any>? ?: emptyMap()
    }
}
