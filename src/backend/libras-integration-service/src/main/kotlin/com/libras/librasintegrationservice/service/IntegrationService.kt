package com.libras.librasintegrationservice.service

import com.libras.librasintegrationservice.dto.ChatbotRequest
import com.libras.librasintegrationservice.dto.ChatbotResponse
import com.libras.librasintegrationservice.dto.IncomingPayloadBucket
import com.libras.librasintegrationservice.dto.IntegratedTranslateRequest
import com.libras.librasintegrationservice.dto.IntegratedTranslateResponse
import org.springframework.stereotype.Service

@Service
class IntegrationService(
    private val chatbotClient: ChatbotClient,
    private val bucketClient: BucketClient
) {

    fun translateAndResolveMedia(request: IntegratedTranslateRequest): IntegratedTranslateResponse {
        val chatbotResp = chatbotClient.interpret(
            ChatbotRequest(
                type = request.type,
                language = request.language,
                message = request.message
            )
        )

        val normalization = chatbotResp.normalization

        val bucketPayload = IncomingPayloadBucket(
            status = chatbotResp.status,
            statusCode = chatbotResp.statusCode,
            language = chatbotResp.language,
            type = chatbotResp.type,
            normalization = normalization
        )

        val bucketResp = bucketClient.resolve(bucketPayload)

        return IntegratedTranslateResponse(
            status = bucketResp.status,
            language = chatbotResp.language,
            type = chatbotResp.type,
            normalization = normalization,
            words = bucketResp.words,
            missing = bucketResp.missing
        )
    }

    fun normalizeOnly(request: IntegratedTranslateRequest): ChatbotResponse {
        return chatbotClient.interpret(
            ChatbotRequest(
                type = request.type,
                language = request.language,
                message = request.message
            )
        )
    }
}
