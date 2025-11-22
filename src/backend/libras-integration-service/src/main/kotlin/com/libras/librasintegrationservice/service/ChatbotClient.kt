package com.libras.librasintegrationservice.service

import com.libras.librasintegrationservice.dto.ChatbotRequest
import com.libras.librasintegrationservice.dto.ChatbotResponse
import org.slf4j.LoggerFactory
import org.springframework.beans.factory.annotation.Value
import org.springframework.cache.annotation.Cacheable
import org.springframework.stereotype.Service
import org.springframework.web.client.RestTemplate

@Service
class ChatbotClient(
    private val restTemplate: RestTemplate,
    @Value("\${chatbot.base-url}") private val baseUrl: String
) {
    private val log = LoggerFactory.getLogger(ChatbotClient::class.java)

    @Cacheable("chatbot-normalization")
    fun interpret(request: ChatbotRequest): ChatbotResponse {

        val url = "$baseUrl/api/v1/interpreter"

        log.info("Calling Chatbot at {}", baseUrl)
        return restTemplate.postForObject(url, request, ChatbotResponse::class.java)
            ?: throw IllegalStateException("Chatbot returned null")
    }
}
