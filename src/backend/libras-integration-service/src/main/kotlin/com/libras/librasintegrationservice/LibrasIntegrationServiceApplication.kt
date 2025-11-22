package com.libras.librasintegrationservice

import org.springframework.boot.autoconfigure.SpringBootApplication
import org.springframework.boot.runApplication
import org.springframework.cache.annotation.EnableCaching

@EnableCaching
@SpringBootApplication
class LibrasIntegrationServiceApplication

fun main(args: Array<String>) {
    runApplication<LibrasIntegrationServiceApplication>(*args)
}
