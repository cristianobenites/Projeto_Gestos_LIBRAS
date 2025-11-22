package com.libras.librasintegrationservice.service

import com.libras.librasintegrationservice.dto.BucketResolveResponse
import com.libras.librasintegrationservice.dto.IncomingPayloadBucket
import org.slf4j.LoggerFactory
import org.springframework.beans.factory.annotation.Value
import org.springframework.cache.annotation.Cacheable
import org.springframework.context.annotation.Bean
import org.springframework.http.client.SimpleClientHttpRequestFactory
import org.springframework.stereotype.Service
import org.springframework.web.client.RestTemplate

@Service
class BucketClient(
    private val restTemplate: RestTemplate,
    @Value("\${bucket.base-url}") private val baseUrl: String
) {
    private val log = LoggerFactory.getLogger(BucketClient::class.java)

    @Cacheable("bucket-media")
    fun resolve(payload: IncomingPayloadBucket): BucketResolveResponse {
        val url = "$baseUrl/resolve"
        log.info("Calling Bucket at {}", baseUrl)
        return restTemplate.postForObject(url, payload, BucketResolveResponse::class.java)
            ?: throw IllegalStateException("Bucket returned null")
    }
}
