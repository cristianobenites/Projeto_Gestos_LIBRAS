package com.libras.librasbucketservice.common.error

open class ApiException(val httpStatus: Int, override val message: String): RuntimeException(message)
class BadRequestException(message: String): ApiException(400, message)
class NotFoundException(message: String): ApiException(404, message)