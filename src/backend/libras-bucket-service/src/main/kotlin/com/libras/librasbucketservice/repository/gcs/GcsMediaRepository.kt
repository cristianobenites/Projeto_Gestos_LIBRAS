package com.libras.librasbucketservice.repository.gcs

import com.google.cloud.storage.Storage
import com.libras.librasbucketservice.repository.MediaRepository
import com.libras.librasbucketservice.repository.RepoHit
import org.springframework.stereotype.Repository

@Repository
class GcsMediaRepository(
    private val storage: Storage
) : MediaRepository {
    override fun getObject(bucket: String, objectName: String): RepoHit? {
        val blob = storage.get(bucket, objectName) ?: return null
        val bytes = blob.getContent()
        return RepoHit(objectName = objectName, contentType = blob.contentType, bytes = bytes)
    }
}
