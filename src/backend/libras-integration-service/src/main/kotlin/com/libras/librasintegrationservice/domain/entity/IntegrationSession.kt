package com.libras.librasintegrationservice.domain.entity

import jakarta.persistence.*
import java.time.OffsetDateTime

@Entity
@Table(name = "integration_session")
data class IntegrationSession(
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long? = null,

    @Column(nullable = false)
    val language: String,

    @Column(nullable = false)
    val type: String, // text | word

    @Column(nullable = false)
    val startedAt: OffsetDateTime = OffsetDateTime.now(),

    @Column
    val endedAt: OffsetDateTime? = null
)
