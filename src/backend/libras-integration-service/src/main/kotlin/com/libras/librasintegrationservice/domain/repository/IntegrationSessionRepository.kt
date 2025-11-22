package com.libras.librasintegrationservice.domain.repository

import com.libras.librasintegrationservice.domain.entity.IntegrationSession
import org.springframework.data.jpa.repository.JpaRepository

interface IntegrationSessionRepository : JpaRepository<IntegrationSession, Long>{
    fun findFirstByLanguageOrderByStartedAtDesc(language: String): IntegrationSession?
}
