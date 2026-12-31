package com.ecotrace.app.data.repository

import android.content.Context
import com.ecotrace.app.data.api.ApiNotification
import com.ecotrace.app.data.api.CollectionAssignment
import com.ecotrace.app.data.api.LocationUpdateRequest
import com.ecotrace.app.data.api.QrVerifyRequest
import com.ecotrace.app.data.api.QrVerifyResult
import com.ecotrace.app.data.api.RetrofitClient
import com.ecotrace.app.data.api.WorkerProfile
import com.ecotrace.app.data.api.WorkerRoute
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.MultipartBody
import okhttp3.RequestBody
import okhttp3.RequestBody.Companion.toRequestBody
import java.io.IOException

/**
 * All worker-facing API calls – profile, assignments, evidence.
 */
class WorkerRepository(private val context: Context) {

    private val api get() = RetrofitClient.apiService

    suspend fun getProfile(): WorkerProfile {
        val response = api.getWorkerProfile()
        val body = response.body()
        if (!response.isSuccessful || body?.data == null) {
            throw IOException("Could not load worker profile (${response.code()}).")
        }
        return body.data!!
    }

    suspend fun getAssignments(): List<CollectionAssignment> {
        val response = api.getAssignments()
        val body = response.body()
        if (!response.isSuccessful) {
            throw IOException("Could not load assignments (${response.code()}).")
        }
        return body?.data.orEmpty()
    }

    suspend fun acceptAssignment(id: Int): CollectionAssignment {
        val response = api.acceptAssignment(id)
        val body = response.body()
        if (!response.isSuccessful || body?.data == null) {
            throw IOException(body?.message ?: "Accept failed (${response.code()}).")
        }
        return body.data!!
    }

    suspend fun startAssignment(id: Int): CollectionAssignment {
        val response = api.startAssignment(id)
        val body = response.body()
        if (!response.isSuccessful || body?.data == null) {
            throw IOException(body?.message ?: "Start failed (${response.code()}).")
        }
        return body.data!!
    }

    suspend fun completeAssignment(id: Int): CollectionAssignment {
        val response = api.completeAssignment(id)
        val body = response.body()
        if (!response.isSuccessful || body?.data == null) {
            throw IOException(body?.message ?: "Complete failed (${response.code()}).")
        }
        return body.data!!
    }

    suspend fun submitEvidence(
        assignmentId: Int,
        beforeBytes: ByteArray,
        afterBytes: ByteArray,
        quantity: String,
        unit: String,
        notes: String,
        latitude: Double?,
        longitude: Double?
    ) {
        if (beforeBytes.size > 5 * 1024 * 1024 || afterBytes.size > 5 * 1024 * 1024) {
            throw IOException("Each evidence photo must be at most 5 MB.")
        }
        val beforePart = MultipartBody.Part.createFormData(
            "before_image", "before.jpg",
            beforeBytes.toRequestBody("image/jpeg".toMediaTypeOrNull())
        )
        val afterPart = MultipartBody.Part.createFormData(
            "after_image", "after.jpg",
            afterBytes.toRequestBody("image/jpeg".toMediaTypeOrNull())
        )
        val fields = mutableMapOf<String, @JvmSuppressWildcards RequestBody>(
            "collected_quantity" to quantity.toRequestBody("text/plain".toMediaTypeOrNull()),
            "quantity_unit"      to unit.toRequestBody("text/plain".toMediaTypeOrNull())
        )
        if (notes.isNotBlank()) {
            fields["notes"] = notes.toRequestBody("text/plain".toMediaTypeOrNull())
        }
        latitude?.let {
            fields["latitude"] = it.toString().toRequestBody("text/plain".toMediaTypeOrNull())
        }
        longitude?.let {
            fields["longitude"] = it.toString().toRequestBody("text/plain".toMediaTypeOrNull())
        }
        val response = api.submitEvidence(assignmentId, fields, beforePart, afterPart)
        if (!response.isSuccessful) {
            val errBody = response.errorBody()?.string()
            throw IOException(errBody?.takeIf { it.isNotBlank() } ?: "Evidence upload failed (${response.code()}).")
        }
    }

    suspend fun sendLocationUpdate(
        latitude: Double,
        longitude: Double,
        accuracy: Float? = null,
        speed: Float? = null,
        heading: Float? = null,
        assignmentId: Int? = null,
        vehicleId: Int? = null
    ) {
        val req = LocationUpdateRequest(
            latitude = latitude,
            longitude = longitude,
            accuracy = accuracy,
            speed = speed,
            heading = heading,
            assignmentId = assignmentId,
            vehicleId = vehicleId
        )
        val response = api.updateLocation(req)
        if (!response.isSuccessful) {
            val errBody = response.errorBody()?.string()
            throw IOException(errBody?.takeIf { it.isNotBlank() } ?: "Location update failed (${response.code()}).")
        }
    }

    suspend fun getCurrentRoute(): WorkerRoute? {
        val response = api.getCurrentRoute()
        if (!response.isSuccessful) {
            return null
        }
        return response.body()?.data
    }

    suspend fun verifyQr(
        code: String,
        assignmentId: Int,
        latitude: Double? = null,
        longitude: Double? = null
    ): QrVerifyResult {
        val req = QrVerifyRequest(
            qrCode = code,
            assignmentId = assignmentId,
            latitude = latitude,
            longitude = longitude
        )
        val response = api.verifyQr(req)
        val body = response.body()
        if (!response.isSuccessful || body?.data == null) {
            val err = response.errorBody()?.string()
            throw IOException(err?.takeIf { it.isNotBlank() } ?: (body?.message ?: "QR verification failed (${response.code()})."))
        }
        return body.data!!
    }

    suspend fun getNotifications(): List<ApiNotification> {
        val response = api.getNotifications()
        val body = response.body()
        if (!response.isSuccessful || body?.data == null) {
            throw IOException(body?.message ?: "Could not load notifications (${response.code()}).")
        }
        return body.data.notifications
    }

    suspend fun getUnreadNotificationCount(): Int {
        val response = api.getUnreadNotificationCount()
        if (!response.isSuccessful || response.body() == null) {
            return 0
        }
        return response.body()!!.unreadCount
    }

    suspend fun markNotificationRead(id: Int) {
        val response = api.markNotificationRead(id)
        if (!response.isSuccessful) {
            throw IOException("Failed to mark notification read (${response.code()}).")
        }
    }

    suspend fun markAllNotificationsRead() {
        val response = api.markAllNotificationsRead()
        if (!response.isSuccessful) {
            throw IOException("Failed to mark all notifications read (${response.code()}).")
        }
    }
}

