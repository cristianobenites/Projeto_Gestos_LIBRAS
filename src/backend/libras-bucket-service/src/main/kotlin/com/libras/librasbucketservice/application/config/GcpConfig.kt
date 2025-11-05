package com.libras.librasbucketservice.application.config

import com.google.auth.oauth2.GoogleCredentials
import com.google.cloud.storage.Storage
import com.google.cloud.storage.StorageOptions
import io.github.cdimascio.dotenv.Dotenv
import org.springframework.context.annotation.Bean
import org.springframework.context.annotation.Configuration
import org.springframework.core.io.ClassPathResource
import java.io.File
import java.io.FileInputStream
import java.io.InputStream

@Configuration
class GcpConfig {

    private val env = Dotenv.configure().ignoreIfMissing().load()

    @Bean
    fun storage(): Storage {
        val projectId: String =
            env["GCP_PROJECT_ID"] ?: error("GCP_PROJECT_ID ausente no .env")

        val credentialsPath: String =
            env["GCP_CREDENTIALS_PATH"] ?: error("GCP_CREDENTIALS_PATH ausente no .env")

        val credsStream: InputStream =
            if (credentialsPath.startsWith("classpath:", ignoreCase = true)) {
                val pathInCp = credentialsPath.removePrefix("classpath:").removePrefix("/")
                ClassPathResource(pathInCp).inputStream
            } else {
                val file = File(credentialsPath)
                require(file.exists()) { "Arquivo de credenciais não encontrado em: $credentialsPath" }
                FileInputStream(file)
            }

        val credentials = GoogleCredentials.fromStream(credsStream)

        return StorageOptions.newBuilder()
            .setProjectId(projectId)           // String, sem split
            .setCredentials(credentials)
            .build()
            .service
    }
}
