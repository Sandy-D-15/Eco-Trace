package com.ecotrace.app.service

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.Build
import android.os.IBinder
import android.os.Looper
import androidx.core.app.NotificationCompat
import androidx.core.app.ServiceCompat
import com.ecotrace.app.MainActivity
import com.ecotrace.app.data.repository.WorkerRepository
import com.google.android.gms.location.FusedLocationProviderClient
import com.google.android.gms.location.LocationCallback
import com.google.android.gms.location.LocationRequest
import com.google.android.gms.location.LocationResult
import com.google.android.gms.location.LocationServices
import com.google.android.gms.location.Priority
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

class LocationTrackingService : Service() {

    private val serviceScope = CoroutineScope(Dispatchers.IO + SupervisorJob())
    private lateinit var fusedLocationClient: FusedLocationProviderClient
    private lateinit var locationCallback: LocationCallback
    private lateinit var repository: WorkerRepository

    private var currentAssignmentId: Int? = null
    private var currentVehicleId: Int? = null

    companion object {
        const val ACTION_START = "com.ecotrace.app.service.START_TRACKING"
        const val ACTION_STOP  = "com.ecotrace.app.service.STOP_TRACKING"
        const val EXTRA_ASSIGNMENT_ID = "extra_assignment_id"
        const val EXTRA_VEHICLE_ID    = "extra_vehicle_id"

        const val CHANNEL_ID      = "ecotrace_fleet_channel"
        const val NOTIFICATION_ID = 2026

        private val _isTracking = MutableStateFlow(false)
        val isTracking = _isTracking.asStateFlow()

        private val _lastCoordinates = MutableStateFlow<Pair<Double, Double>?>(null)
        val lastCoordinates = _lastCoordinates.asStateFlow()

        private val _lastSpeed = MutableStateFlow<Float?>(null)
        val lastSpeed = _lastSpeed.asStateFlow()

        private val _statusMessage = MutableStateFlow("Idle")
        val statusMessage = _statusMessage.asStateFlow()

        fun start(context: Context, assignmentId: Int? = null, vehicleId: Int? = null) {
            val intent = Intent(context, LocationTrackingService::class.java).apply {
                action = ACTION_START
                if (assignmentId != null) putExtra(EXTRA_ASSIGNMENT_ID, assignmentId)
                if (vehicleId != null) putExtra(EXTRA_VEHICLE_ID, vehicleId)
            }
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                context.startForegroundService(intent)
            } else {
                context.startService(intent)
            }
        }

        fun stop(context: Context) {
            val intent = Intent(context, LocationTrackingService::class.java).apply {
                action = ACTION_STOP
            }
            context.startService(intent)
        }
    }

    override fun onCreate() {
        super.onCreate()
        repository = WorkerRepository(applicationContext)
        fusedLocationClient = LocationServices.getFusedLocationProviderClient(this)
        createNotificationChannel()

        locationCallback = object : LocationCallback() {
            override fun onLocationResult(result: LocationResult) {
                val loc = result.lastLocation ?: return
                val lat = loc.latitude
                val lon = loc.longitude
                val acc = loc.accuracy
                val speedKmh = if (loc.hasSpeed()) loc.speed * 3.6f else 0.0f
                val bearing = if (loc.hasBearing()) loc.bearing else null

                _lastCoordinates.value = Pair(lat, lon)
                _lastSpeed.value = speedKmh
                _statusMessage.value = "Lat: %.4f, Lon: %.4f (%.1f km/h)".format(lat, lon, speedKmh)

                updateNotification("Live GPS Active: %.4f, %.4f (%.1f km/h)".format(lat, lon, speedKmh))

                // Transmit location to Flask backend
                serviceScope.launch {
                    try {
                        repository.sendLocationUpdate(
                            latitude = lat,
                            longitude = lon,
                            accuracy = acc,
                            speed = speedKmh,
                            heading = bearing,
                            assignmentId = currentAssignmentId,
                            vehicleId = currentVehicleId
                        )
                    } catch (e: Exception) {
                        _statusMessage.value = "Sync warning: ${e.message}"
                    }
                }
            }
        }
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        when (intent?.action) {
            ACTION_START -> {
                currentAssignmentId = intent.getIntExtra(EXTRA_ASSIGNMENT_ID, -1).takeIf { it > 0 }
                currentVehicleId = intent.getIntExtra(EXTRA_VEHICLE_ID, -1).takeIf { it > 0 }
                startForegroundTracking()
            }
            ACTION_STOP -> {
                stopTracking()
                stopSelf()
            }
        }
        return START_NOT_STICKY
    }

    private fun startForegroundTracking() {
        val notification = buildNotification("EcoTrace GPS Tracking Initializing...")

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            ServiceCompat.startForeground(
                this,
                NOTIFICATION_ID,
                notification,
                ServiceInfo.FOREGROUND_SERVICE_TYPE_LOCATION
            )
        } else {
            startForeground(NOTIFICATION_ID, notification)
        }

        val locationRequest = LocationRequest.Builder(
            Priority.PRIORITY_HIGH_ACCURACY,
            8000L // 8-second interval for battery/network balance
        ).apply {
            setMinUpdateIntervalMillis(4000L)
            setMinUpdateDistanceMeters(2.0f)
        }.build()

        try {
            fusedLocationClient.requestLocationUpdates(
                locationRequest,
                locationCallback,
                Looper.getMainLooper()
            )
            _isTracking.value = true
            _statusMessage.value = "Tracking active"
        } catch (e: SecurityException) {
            _statusMessage.value = "Location permission denied"
            stopSelf()
        }
    }

    private fun stopTracking() {
        try {
            fusedLocationClient.removeLocationUpdates(locationCallback)
        } catch (_: Exception) {}
        _isTracking.value = false
        _statusMessage.value = "Tracking stopped"
        stopForeground(STOP_FOREGROUND_REMOVE)
    }

    private fun buildNotification(text: String): Notification {
        val contentIntent = PendingIntent.getActivity(
            this,
            0,
            Intent(this, MainActivity::class.java),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )

        val stopIntent = PendingIntent.getService(
            this,
            1,
            Intent(this, LocationTrackingService::class.java).apply { action = ACTION_STOP },
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )

        return NotificationCompat.Builder(this, CHANNEL_ID)
            .setContentTitle("EcoTrace Waste Collection Duty")
            .setContentText(text)
            .setSmallIcon(android.R.drawable.ic_menu_compass)
            .setContentIntent(contentIntent)
            .addAction(android.R.drawable.ic_menu_close_clear_cancel, "Stop Tracking", stopIntent)
            .setOngoing(true)
            .setPriority(NotificationCompat.PRIORITY_LOW)
            .build()
    }

    private fun updateNotification(text: String) {
        val manager = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        manager.notify(NOTIFICATION_ID, buildNotification(text))
    }

    private fun createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = NotificationChannel(
                CHANNEL_ID,
                "EcoTrace Fleet Location Tracking",
                NotificationManager.IMPORTANCE_LOW
            ).apply {
                description = "Shows live GPS collection route tracking status."
            }
            val manager = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            manager.createNotificationChannel(channel)
        }
    }

    override fun onDestroy() {
        super.onDestroy()
        stopTracking()
        serviceScope.cancel()
    }

    override fun onBind(intent: Intent?): IBinder? = null
}

