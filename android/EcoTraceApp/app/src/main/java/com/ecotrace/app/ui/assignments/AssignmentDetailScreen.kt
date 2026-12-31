package com.ecotrace.app.ui.assignments

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.ecotrace.app.data.api.CollectionAssignment
import com.ecotrace.app.service.LocationTrackingService
import com.ecotrace.app.ui.dashboard.ErrorBanner
import com.ecotrace.app.ui.theme.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AssignmentDetailScreen(
    assignmentId: Int,
    vm: AssignmentsViewModel,
    onEvidence: () -> Unit,
    onVerifyQr: () -> Unit = {},
    onBack: () -> Unit
) {
    val state      by vm.ui.collectAsState()
    val assignment = state.assignments.find { it.id == assignmentId }
    val req        = assignment?.collectionRequest

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(req?.requestCode ?: "Assignment #$assignmentId", fontWeight = FontWeight.Bold) },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.Default.ArrowBack, contentDescription = "Back")
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = MaterialTheme.colorScheme.primary,
                    titleContentColor = Color.White,
                    navigationIconContentColor = Color.White
                )
            )
        }
    ) { padding ->
        if (assignment == null) {
            Box(Modifier.fillMaxSize().padding(padding), contentAlignment = Alignment.Center) {
                CircularProgressIndicator()
            }
            return@Scaffold
        }

        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            // Error / success
            state.error?.let { ErrorBanner(it) { vm.clearMessages() } }
            state.successMessage?.let {
                Surface(shape = RoundedCornerShape(10.dp), color = StatusTeal.copy(0.12f), modifier = Modifier.fillMaxWidth()) {
                    Text(it, Modifier.padding(12.dp), color = StatusTeal, fontWeight = FontWeight.Medium)
                }
            }

            // Status card
            val (sColor, sBg) = statusColors(assignment.assignmentStatus)
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape    = RoundedCornerShape(12.dp),
                colors   = CardDefaults.cardColors(containerColor = sBg)
            ) {
                Row(
                    Modifier.padding(16.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    Icon(statusIcon(assignment.assignmentStatus), contentDescription = null, tint = sColor, modifier = Modifier.size(28.dp))
                    Column {
                        Text("Status", style = MaterialTheme.typography.labelSmall, color = sColor)
                        Text(assignment.assignmentStatus, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold, color = sColor)
                    }
                }
            }

            // Report details
            SectionHeader("Report Details")
            DetailCard {
                req?.reportTitle?.let { InfoRow(Icons.Default.Title, "Title", it) }
                req?.reportDescription?.let { InfoRow(Icons.Default.Description, "Description", it) }
                req?.wasteCategory?.let { InfoRow(Icons.Default.Category, "Category", it) }
                req?.priority?.let { InfoRow(Icons.Default.Flag, "Priority", it) }
                req?.status?.let { InfoRow(Icons.Default.Info, "Report Status", it) }
            }

            // Location
            SectionHeader("Location")
            DetailCard {
                req?.address?.let { InfoRow(Icons.Default.LocationOn, "Address", it) }
                assignment.vehicleRegistration?.let { InfoRow(Icons.Default.DirectionsBus, "Vehicle", it) }
                req?.scheduledAt?.let { InfoRow(Icons.Default.Schedule, "Scheduled", it.take(16).replace("T", " ")) }
            }

            // Waste estimate
            if (req?.estimatedWasteQuantity != null) {
                SectionHeader("Waste Estimate")
                DetailCard {
                    InfoRow(Icons.Default.Scale, "Estimated Quantity",
                        "${req.estimatedWasteQuantity} ${req.quantityUnit ?: "kg"}")
                }
            }

            // Status timeline
            SectionHeader("Status Timeline")
            StatusTimeline(assignment.assignmentStatus)

            val isTracking by LocationTrackingService.isTracking.collectAsState()
            val coords by LocationTrackingService.lastCoordinates.collectAsState()
            val context = LocalContext.current

            if (assignment.assignmentStatus in listOf("Accepted", "In Progress")) {
                SectionHeader("Live GPS Tracking")
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(12.dp),
                    colors = CardDefaults.cardColors(
                        containerColor = if (isTracking) Emerald50 else MaterialTheme.colorScheme.surface
                    ),
                    elevation = CardDefaults.cardElevation(1.dp)
                ) {
                    Row(
                        modifier = Modifier.padding(14.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Column(modifier = Modifier.weight(1f)) {
                            Text(
                                if (isTracking) "Live Tracking Active" else "Location Tracking Inactive",
                                fontWeight = FontWeight.Bold,
                                color = if (isTracking) Emerald600 else MaterialTheme.colorScheme.onSurface
                            )
                            Text(
                                if (isTracking && coords != null) "%.4f, %.4f".format(coords!!.first, coords!!.second)
                                else "Broadcast vehicle coordinates for this task",
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                        Button(
                            onClick = {
                                if (isTracking) LocationTrackingService.stop(context)
                                else LocationTrackingService.start(context, assignmentId = assignment.id)
                            },
                            colors = ButtonDefaults.buttonColors(
                                containerColor = if (isTracking) Color(0xFFDC2626) else Emerald600
                            ),
                            shape = RoundedCornerShape(8.dp)
                        ) {
                            Text(if (isTracking) "Stop" else "Track GPS")
                        }
                    }
                }
            }

            Spacer(Modifier.height(8.dp))

            // Action button
            ActionButton(
                assignment    = assignment,
                actionLoading = state.actionLoading,
                vm            = vm,
                onEvidence    = onEvidence,
                onVerifyQr    = onVerifyQr
            )
        }
    }
}

@Composable
private fun ActionButton(
    assignment: CollectionAssignment,
    actionLoading: Boolean,
    vm: AssignmentsViewModel,
    onEvidence: () -> Unit,
    onVerifyQr: () -> Unit = {}
) {
    when (assignment.assignmentStatus) {
        "Assigned" -> Button(
            onClick  = { vm.acceptAssignment(assignment.id) },
            enabled  = !actionLoading,
            modifier = Modifier.fillMaxWidth().height(52.dp),
            shape    = RoundedCornerShape(12.dp),
            colors   = ButtonDefaults.buttonColors(containerColor = StatusBlue)
        ) {
            if (actionLoading) CircularProgressIndicator(Modifier.size(20.dp), color = Color.White, strokeWidth = 2.dp)
            else { Icon(Icons.Default.CheckCircle, null); Spacer(Modifier.width(8.dp)); Text("Accept Assignment") }
        }

        "Accepted" -> Button(
            onClick  = { vm.startAssignment(assignment.id) },
            enabled  = !actionLoading,
            modifier = Modifier.fillMaxWidth().height(52.dp),
            shape    = RoundedCornerShape(12.dp),
            colors   = ButtonDefaults.buttonColors(containerColor = StatusOrange)
        ) {
            if (actionLoading) CircularProgressIndicator(Modifier.size(20.dp), color = Color.White, strokeWidth = 2.dp)
            else { Icon(Icons.Default.PlayArrow, null); Spacer(Modifier.width(8.dp)); Text("Start Collection") }
        }

        "In Progress" -> Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedButton(
                onClick  = onVerifyQr,
                modifier = Modifier.fillMaxWidth().height(48.dp),
                shape    = RoundedCornerShape(12.dp)
            ) {
                Icon(Icons.Default.QrCodeScanner, null)
                Spacer(Modifier.width(8.dp))
                Text("Verify On-Site QR Code")
            }
            Button(
                onClick  = onEvidence,
                enabled  = !actionLoading,
                modifier = Modifier.fillMaxWidth().height(52.dp),
                shape    = RoundedCornerShape(12.dp),
                colors   = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.primary)
            ) {
                Icon(Icons.Default.CameraAlt, null); Spacer(Modifier.width(8.dp)); Text("Upload Evidence")
            }
        }

        "Collected" -> Button(
            onClick  = { vm.completeAssignment(assignment.id) },
            enabled  = !actionLoading,
            modifier = Modifier.fillMaxWidth().height(52.dp),
            shape    = RoundedCornerShape(12.dp),
            colors   = ButtonDefaults.buttonColors(containerColor = StatusTeal)
        ) {
            if (actionLoading) CircularProgressIndicator(Modifier.size(20.dp), color = Color.White, strokeWidth = 2.dp)
            else { Icon(Icons.Default.Done, null); Spacer(Modifier.width(8.dp)); Text("Complete Collection") }
        }

        else -> { /* Completed — no action needed */ }
    }
}

@Composable
private fun StatusTimeline(currentStatus: String) {
    val stages = listOf("Assigned", "Accepted", "In Progress", "Collected", "Completed")
    val currentIdx = stages.indexOf(currentStatus).takeIf { it >= 0 } ?: 0

    Card(
        modifier = Modifier.fillMaxWidth(),
        shape    = RoundedCornerShape(12.dp),
        colors   = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        elevation = CardDefaults.cardElevation(1.dp)
    ) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            stages.forEachIndexed { index, stage ->
                val done = index <= currentIdx
                val (color, _) = statusColors(stage)
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    Surface(
                        shape = RoundedCornerShape(50),
                        color = if (done) color else StatusGray.copy(alpha = 0.15f),
                        modifier = Modifier.size(28.dp)
                    ) {
                        Box(contentAlignment = Alignment.Center) {
                            if (done) Icon(Icons.Default.Check, null, tint = Color.White, modifier = Modifier.size(16.dp))
                            else Text("${index + 1}", style = MaterialTheme.typography.labelSmall, color = StatusGray)
                        }
                    }
                    Text(
                        stage,
                        style = MaterialTheme.typography.bodyMedium,
                        fontWeight = if (index == currentIdx) FontWeight.Bold else FontWeight.Normal,
                        color = if (done) color else StatusGray
                    )
                }
            }
        }
    }
}

@Composable
private fun SectionHeader(title: String) {
    Text(title, style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold, color = MaterialTheme.colorScheme.onSurfaceVariant)
}

@Composable
private fun DetailCard(content: @Composable ColumnScope.() -> Unit) {
    Card(
        modifier  = Modifier.fillMaxWidth(),
        shape     = RoundedCornerShape(12.dp),
        colors    = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        elevation = CardDefaults.cardElevation(1.dp)
    ) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp), content = content)
    }
}

@Composable
private fun InfoRow(icon: ImageVector, label: String, value: String) {
    Row(verticalAlignment = Alignment.Top, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        Icon(icon, contentDescription = null, modifier = Modifier.size(18.dp).padding(top = 2.dp), tint = MaterialTheme.colorScheme.primary)
        Column {
            Text(label, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Text(value, style = MaterialTheme.typography.bodyMedium)
        }
    }
}

private fun statusIcon(status: String): ImageVector = when (status) {
    "Assigned"    -> Icons.Default.Assignment
    "Accepted"    -> Icons.Default.CheckCircle
    "In Progress" -> Icons.Default.DirectionsBus
    "Collected"   -> Icons.Default.Inventory
    else          -> Icons.Default.Done
}

