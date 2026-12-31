package com.ecotrace.app.data.api

import com.google.gson.annotations.SerializedName
import okhttp3.MultipartBody
import okhttp3.RequestBody
import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.Multipart
import retrofit2.http.POST
import retrofit2.http.Part
import retrofit2.http.PartMap
import retrofit2.http.Path

data class HealthResponse(
    @SerializedName("status") val status: String,
    @SerializedName("message") val message: String,
    @SerializedName("timestamp") val timestamp: String,
    @SerializedName("version") val version: String
)

data class LoginRequest(
    val email: String,
    val password: String
)

data class LoginResponse(
    @SerializedName("status") val status: String,
    @SerializedName("message") val message: String,
    @SerializedName("access_token") val accessToken: String?,
    @SerializedName("user") val user: ApiUser?
)

data class ApiUser(
    val id: Int,
    @SerializedName("full_name") val fullName: String,
    val email: String,
    val role: String
)

data class ApiEnvelope<T>(
    val status: String,
    val message: String,
    val data: T?
)

data class WorkerProfile(
    val id: Int,
    @SerializedName("employee_code") val employeeCode: String,
    @SerializedName("availability_status") val availabilityStatus: String,
    val user: ApiUser?
)

data class CollectionRequest(
    @SerializedName("request_code") val requestCode: String?,
    @SerializedName("report_title") val reportTitle: String?,
    @SerializedName("report_description") val reportDescription: String?,
    @SerializedName("waste_category") val wasteCategory: String?,
    val address: String?,
    val priority: String?,
    @SerializedName("scheduled_at") val scheduledAt: String?,
    @SerializedName("estimated_waste_quantity") val estimatedWasteQuantity: Double?,
    @SerializedName("quantity_unit") val quantityUnit: String?,
    val status: String?
)

data class CollectionAssignment(
    val id: Int,
    @SerializedName("assignment_status") val assignmentStatus: String,
    @SerializedName("vehicle_registration") val vehicleRegistration: String?,
    @SerializedName("assigned_at") val assignedAt: String?,
    @SerializedName("collection_request") val collectionRequest: CollectionRequest?
)

data class LocationUpdateRequest(
    val latitude: Double,
    val longitude: Double,
    val accuracy: Float? = null,
    val speed: Float? = null,
    val heading: Float? = null,
    @SerializedName("assignment_id") val assignmentId: Int? = null,
    @SerializedName("vehicle_id") val vehicleId: Int? = null
)

data class RouteStop(
    val id: Int,
    @SerializedName("stop_order") val stopOrder: Int,
    @SerializedName("collection_task_id") val collectionTaskId: Int,
    @SerializedName("task_code") val taskCode: String?,
    @SerializedName("report_title") val reportTitle: String?,
    val address: String?,
    val latitude: Double,
    val longitude: Double,
    @SerializedName("waste_category") val wasteCategory: String?,
    val priority: String?,
    @SerializedName("estimated_quantity") val estimatedQuantity: Double?,
    @SerializedName("quantity_unit") val quantityUnit: String?,
    @SerializedName("distance_from_prev_km") val distanceFromPrevKm: Double?,
    @SerializedName("duration_from_prev_mins") val durationFromPrevMins: Double?,
    val status: String
)

data class WorkerRoute(
    val id: Int,
    @SerializedName("route_code") val routeCode: String,
    @SerializedName("vehicle_registration") val vehicleRegistration: String?,
    val status: String,
    @SerializedName("total_distance_km") val totalDistanceKm: Double,
    @SerializedName("total_duration_minutes") val totalDurationMinutes: Double,
    @SerializedName("distance_saved_km") val distanceSavedKm: Double?,
    @SerializedName("total_waste_kg") val totalWasteKg: Double?,
    val stops: List<RouteStop>?
)

interface ApiService {
    @GET("api/v1/health")
    suspend fun getHealthStatus(): Response<HealthResponse>

    @POST("api/v1/auth/login")
    suspend fun login(@Body credentials: LoginRequest): Response<LoginResponse>

    @GET("api/v1/worker/me")
    suspend fun getWorkerProfile(): Response<ApiEnvelope<WorkerProfile>>

    @GET("api/v1/worker/assignments")
    suspend fun getAssignments(): Response<ApiEnvelope<List<CollectionAssignment>>>

    @POST("api/v1/worker/assignments/{assignmentId}/accept")
    suspend fun acceptAssignment(
        @Path("assignmentId") assignmentId: Int
    ): Response<ApiEnvelope<CollectionAssignment>>

    @POST("api/v1/worker/assignments/{assignmentId}/start")
    suspend fun startAssignment(
        @Path("assignmentId") assignmentId: Int
    ): Response<ApiEnvelope<CollectionAssignment>>

    @Multipart
    @POST("api/v1/worker/assignments/{assignmentId}/evidence")
    suspend fun submitEvidence(
        @Path("assignmentId") assignmentId: Int,
        @PartMap fields: Map<String, @JvmSuppressWildcards RequestBody>,
        @Part beforeImage: MultipartBody.Part,
        @Part afterImage: MultipartBody.Part
    ): Response<ApiEnvelope<Any>>

    @POST("api/v1/worker/assignments/{assignmentId}/complete")
    suspend fun completeAssignment(
        @Path("assignmentId") assignmentId: Int
    ): Response<ApiEnvelope<CollectionAssignment>>

    @POST("api/v1/worker/location/update")
    suspend fun updateLocation(
        @Body locationUpdate: LocationUpdateRequest
    ): Response<ApiEnvelope<Any>>

    @GET("api/v1/worker/routes/current")
    suspend fun getCurrentRoute(): Response<ApiEnvelope<WorkerRoute>>

    @POST("api/v1/worker/qr/verify")
    suspend fun verifyQr(
        @Body request: QrVerifyRequest
    ): Response<ApiEnvelope<QrVerifyResult>>

    @GET("api/v1/notifications")
    suspend fun getNotifications(): Response<ApiEnvelope<NotificationListResponse>>

    @GET("api/v1/notifications/unread-count")
    suspend fun getUnreadNotificationCount(): Response<UnreadCountResponse>

    @POST("api/v1/notifications/{id}/read")
    suspend fun markNotificationRead(
        @Path("id") id: Int
    ): Response<ApiEnvelope<Any>>

    @POST("api/v1/notifications/mark-all-read")
    suspend fun markAllNotificationsRead(): Response<ApiEnvelope<Any>>
}

data class ApiNotification(
    val id: Int,
    @SerializedName("recipient_user_id") val recipientUserId: Int,
    val role: String,
    @SerializedName("notification_type") val notificationType: String,
    val title: String,
    val message: String,
    @SerializedName("related_entity_type") val relatedEntityType: String?,
    @SerializedName("related_entity_id") val relatedEntityId: Int?,
    @SerializedName("is_read") val isRead: Boolean,
    @SerializedName("created_at") val createdAt: String?
)

data class NotificationListResponse(
    val notifications: List<ApiNotification>,
    val total: Int,
    val page: Int,
    @SerializedName("unread_count") val unreadCount: Int
)

data class UnreadCountResponse(
    @SerializedName("unread_count") val unreadCount: Int
)

data class QrVerifyRequest(
    @SerializedName("qr_code") val qrCode: String,
    @SerializedName("assignment_id") val assignmentId: Int,
    @SerializedName("latitude") val latitude: Double? = null,
    @SerializedName("longitude") val longitude: Double? = null
)

data class QrVerifyResult(
    @SerializedName("verified") val verified: Boolean,
    @SerializedName("already_verified") val alreadyVerified: Boolean,
    @SerializedName("message") val message: String,
    @SerializedName("verification") val verification: QrVerificationData?
)

data class QrVerificationData(
    @SerializedName("id") val id: Int,
    @SerializedName("verification_status") val verificationStatus: String,
    @SerializedName("verification_method") val verificationMethod: String,
    @SerializedName("distance_meters") val distanceMeters: Double?,
    @SerializedName("verified_at") val verifiedAt: String?
)
