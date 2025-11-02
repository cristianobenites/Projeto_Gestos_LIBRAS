package com.libras.librasbucketservice.repository

import org.springframework.stereotype.Repository

data class RepoHit(val objectName: String, val contentType: String?, val bytes: ByteArray)

@Repository
interface MediaRepository {
    fun getObject(bucket: String, objectName: String): RepoHit?
}