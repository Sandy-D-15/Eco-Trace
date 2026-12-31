package com.ecotrace.app.ui.dashboard

import android.Manifest
import android.content.pm.PackageManager
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import com.ecotrace.app.service.LocationTrackingService
import com.ecotrace.app.ui.assignments.AssignmentsViewModel
import com.ecotrace.app.ui.theme.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DashboardScreen(
    vm: AssignmentsViewModel,
    onViewTasks: () -> Unit,
    onQrScan: () -> Unit,
    onViewRoute: () -> Unit = {},
    onViewNotifications: () -> Unit = {},
    onLogout: () -> Unit
) {
    val context = LocalContext.current
    val state by vm.ui.collectAsState()
    val profile = state.profile

    // Real-time tracking state from foreground service
    val isTracking by LocationTrackingService.isTracking.collectAsState()
    val coordinates by LocationTrackingService.lastCoordinates.collectAsState()
    val speed by LocationTrackingService.lastSpeed.collectAsState()
    val trackingStatus by LocationTrackingService.statusMessage.collectAsState()

    var permissionError by remember { mutableStateOf<String?>(null) }

    // Multi-permission launcher
    val permissionsToRequest = buildList {
        add(Manifest.permission.ACCESS_FINE_LOCATION)
        add(Manifest.permission.ACCESS_COARSE_LOCATION)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            add(Manifest.permission.POST_NOTIFICATIONS)
        }
    }.toTypedArray()

    val permissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestMultiplePermissions()
    ) { results ->
        val fineGranted = results[Manifest.permission.ACCESS_FINE_LOCATION] == true
        if (fineGranted) {
            permissionError = null
            LocationTrackingService.start(context)
        } else {
            permissionError = "Fine GPS location permission is required for real-time fleet tracking."
        }
    }

    fun toggleTracking() {
        if (isTracking) {
            LocationTrackingService.stop(context)
        } else {
            val hasFine = ContextCompat.checkSelfPermission(
                context,
                Manifest.permission.ACCESS_FINE_LOCATION
            ) == PackageManager.PERMISSION_GRANTED

            if (hasFine) {
                LocationTrackingService.start(context)
            } else {
                permissionLauncher.launch(permissionsToRequest)
            }
        }
    }

    // Compute summary counts
    val activeCount    = state.assignments.count { it.assignmentStatus in listOf("Assigned", "Accepted", "In Progress") }
    val pendingCount   = state.assignments.count { it.assignmentStatus == "Assigned" }
    val completedCount = state.assignments.count { it.assignmentStatus in listOf("Collected", "Completed") }

    LaunchedEffect(Unit) { vm.loadAll() }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("EcoTrace Worker", fontWeight = FontWeight.Bold) },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor    = MaterialTheme.colorScheme.primary,
                    titleContentColor = Color.White,
                    actionIconContentColor = Color.White
                ),
                actions = {
                    IconButton(onClick = onViewNotifications) {
                        Icon(Icons.Default.Notifications, contentDescription = "Notifications")
                    }
                    IconButton(onClick = { vm.loadAll() }) {
                        Icon(Icons.Default.Refresh, contentDescription = "Refresh")
                    }
                    IconButton(onClick = {
                        if (isTracking) LocationTrackingService.stop(context)
                        onLogout()
                    }) {
                        Icon(Icons.Default.ExitToApp, contentDescription = "Logout")
                    }
                }
            )
        }
    ) { padding ->
        if (state.isLoading) {
            Box(Modifier.fillMaxSize().padding(padding), contentAlignment = Alignment.Center) {
                CircularProgressIndicator()
            }
            return@Scaffold
        }

        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .background(MaterialTheme.colorScheme.background)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            // Error banners
            permissionError?.let {
                ErrorBanner(it, onDismiss = { permissionError = null })
            }
            state.error?.let {
                ErrorBanner(it, onDismiss = { vm.clearMessages() })
            }

            // Worker profile card
            if (profile != null) {
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    shape    = RoundedCornerShape(16.dp),
                    colors   = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.primary)
                ) {
                    Row(
                        modifier = Modifier.padding(20.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(16.dp)
                    ) {
                        Box(
                            Modifier
                                .size(52.dp)
                                .clip(CircleShape)
                                .background(Color.White.copy(alpha = 0.25f)),
                            contentAlignment = Alignment.Center
                        ) {
                            Text("👷", fontSize = 26.sp)
                        }
                        Column {
                            Text(
                                profile.user?.fullName ?: "Collection Worker",
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.Bold,
                                color = Color.White
                            )
                            Text(
                                profile.employeeCode,
                                style = MaterialTheme.typography.bodySmall,
                                color = Color.White.copy(alpha = 0.85f)
                            )
                            Spacer(Modifier.height(4.dp))
                            StatusChip(profile.availabilityStatus)
                        }
                    }
                }
            }

            // Live GPS Fleet Tracking Control Card (Phase 7)
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(
                    containerColor = if (isTracking) Emerald50 else MaterialTheme.colorScheme.surface
                ),
                elevation = CardDefaults.cardElevation(2.dp)
            ) {
                Column(
                    modifier = Modifier.padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            Icon(
                                Icons.Default.LocationOn,
                                contentDescription = null,
                                tint = if (isTracking) Emerald600 else MaterialTheme.colorScheme.onSurfaceVariant
                            )
                            Text(
                                "Live Fleet Tracking",
                                style = MaterialTheme.typography.titleSmall,
                                fontWeight = FontWeight.Bold
                            )
                        }

                        Surface(
                            shape = RoundedCornerShape(50),
                            color = if (isTracking) Emerald600.copy(alpha = 0.15f) else Color.LightGray.copy(alpha = 0.25f)
                        ) {
                            Text(
                                if (isTracking) "● Tracking On" else "● Stopped",
                                modifier = Modifier.padding(horizontal = 8.dp, vertical = 3.dp),
                                style = MaterialTheme.typography.labelSmall,
                                color = if (isTracking) Emerald600 else Color.DarkGray,
                                fontWeight = FontWeight.Bold
                            )
                        }
                    }

                    Text(
                        if (isTracking && coordinates != null) {
                            "Coordinates: %.5f, %.5f | Speed: %.1f km/h".format(
                                coordinates!!.first,
                                coordinates!!.second,
                                speed ?: 0f
                            )
                        } else {
                            "Broadcast your live GPS coordinates to the municipal administrator map during your collection shift."
                        },
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )

                    Button(
                        onClick = { toggleTracking() },
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(10.dp),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = if (isTracking) Color(0xFFDC2626) else Emerald600
                        )
                    ) {
                        Icon(
                            if (isTracking) Icons.Default.Stop else Icons.Default.PlayArrow,
                            contentDescription = null
                        )
                        Spacer(Modifier.width(8.dp))
                        Text(if (isTracking) "Stop Live GPS Tracking" else "Start Live GPS Tracking")
                    }
                }
            }

            // Summary row
            Text("Today's Overview", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                SummaryCard("Active", activeCount.toString(),    Icons.Default.DirectionsBus, StatusBlue,   Modifier.weight(1f))
                SummaryCard("Pending", pendingCount.toString(),  Icons.Default.Schedule,      StatusAmber,  Modifier.weight(1f))
                SummaryCard("Done", completedCount.toString(),   Icons.Default.CheckCircle,   StatusTeal,   Modifier.weight(1f))
            }

            // Quick actions
            Text("Quick Actions", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)

            QuickActionCard(
                title       = "Assigned Route & Stops",
                subtitle    = "View turn-by-turn waste collection route",
                icon        = Icons.Default.AltRoute,
                iconBg      = Emerald50,
                iconTint    = Emerald600,
                onClick     = onViewRoute
            )

            QuickActionCard(
                title       = "My Assignments",
                subtitle    = "$activeCount task(s) need attention",
                icon        = Icons.Default.Assignment,
                iconBg      = MaterialTheme.colorScheme.primaryContainer,
                iconTint    = MaterialTheme.colorScheme.primary,
                onClick     = onViewTasks
            )

            QuickActionCard(
                title       = "QR Code Scanner",
                subtitle    = "Scan task QR codes on-site",
                icon        = Icons.Default.QrCodeScanner,
                iconBg      = StatusTeal.copy(alpha = 0.12f),
                iconTint    = StatusTeal,
                onClick     = onQrScan
            )

            QuickActionCard(
                title       = "Notifications & Alerts",
                subtitle    = "View route assignments and dispatch notices",
                icon        = Icons.Default.Notifications,
                iconBg      = MaterialTheme.colorScheme.primaryContainer,
                iconTint    = MaterialTheme.colorScheme.primary,
                onClick     = onViewNotifications
            )

            Spacer(Modifier.height(8.dp))
        }
    }
}

@Composable
private fun StatusChip(status: String) {
    val color = when (status) {
        "Active"     -> StatusTeal
        "On Leave"   -> StatusAmber
        "Inactive"   -> StatusGray
        else         -> MaterialTheme.colorScheme.primary
    }
    Surface(
        shape = RoundedCornerShape(50),
        color = color.copy(alpha = 0.18f)
    ) {
        Text(
            status,
            modifier = Modifier.padding(horizontal = 10.dp, vertical = 3.dp),
            style = MaterialTheme.typography.labelSmall,
            color = color,
            fontWeight = FontWeight.SemiBold
        )
    }
}

@Composable
private fun SummaryCard(
    label: String,
    value: String,
    icon: ImageVector,
    color: Color,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier,
        shape    = RoundedCornerShape(12.dp),
        colors   = CardDefaults.cardColors(containerColor = color.copy(alpha = 0.08f))
    ) {
        Column(
            modifier = Modifier.padding(12.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Icon(icon, contentDescription = null, tint = color, modifier = Modifier.size(24.dp))
            Spacer(Modifier.height(4.dp))
            Text(value, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold, color = color)
            Text(label, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

@Composable
private fun QuickActionCard(
    title: String,
    subtitle: String,
    icon: ImageVector,
    iconBg: Color,
    iconTint: Color,
    onClick: () -> Unit
) {
    Card(
        onClick  = onClick,
        modifier = Modifier.fillMaxWidth(),
        shape    = RoundedCornerShape(12.dp),
        colors   = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        elevation = CardDefaults.cardElevation(2.dp)
    ) {
        Row(
            modifier = Modifier.padding(16.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            Box(
                Modifier
                    .size(48.dp)
                    .clip(RoundedCornerShape(12.dp))
                    .background(iconBg),
                contentAlignment = Alignment.Center
            ) {
                Icon(icon, contentDescription = null, tint = iconTint, modifier = Modifier.size(26.dp))
            }
            Column(Modifier.weight(1f)) {
                Text(title, style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold)
                Text(subtitle, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            Icon(Icons.Default.ChevronRight, contentDescription = null, tint = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

@Composable
fun ErrorBanner(message: String, onDismiss: () -> Unit) {
    Surface(
        shape  = RoundedCornerShape(10.dp),
        color  = MaterialTheme.colorScheme.errorContainer,
        modifier = Modifier.fillMaxWidth()
    ) {
        Row(
            Modifier.padding(12.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Icon(Icons.Default.Error, contentDescription = null, tint = MaterialTheme.colorScheme.error, modifier = Modifier.size(20.dp))
            Text(message, Modifier.weight(1f), color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodyMedium)
            IconButton(onClick = onDismiss, modifier = Modifier.size(20.dp)) {
                Icon(Icons.Default.Close, contentDescription = "Dismiss", tint = MaterialTheme.colorScheme.error)
            }
        }
    }
}
