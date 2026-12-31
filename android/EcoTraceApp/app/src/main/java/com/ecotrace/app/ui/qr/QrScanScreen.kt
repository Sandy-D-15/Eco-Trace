package com.ecotrace.app.ui.qr

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.compose.foundation.background
import androidx.compose.foundation.border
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
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.ecotrace.app.data.api.CollectionAssignment
import com.ecotrace.app.data.api.QrVerifyResult
import com.ecotrace.app.data.repository.WorkerRepository
import com.ecotrace.app.service.LocationTrackingService
import com.ecotrace.app.ui.dashboard.ErrorBanner
import com.ecotrace.app.ui.theme.*
import com.journeyapps.barcodescanner.ScanContract
import com.journeyapps.barcodescanner.ScanOptions
import kotlinx.coroutines.launch

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun QrScanScreen(
    initialAssignmentId: Int? = null,
    onBack: () -> Unit
) {
    val context = LocalContext.current
    val repository = remember { WorkerRepository(context) }
    val scope = rememberCoroutineScope()

    var assignmentIdInput by remember { mutableStateOf(initialAssignmentId?.toString() ?: "") }
    var scannedContent by remember { mutableStateOf<String?>(null) }
    var manualInput by remember { mutableStateOf("") }

    var verifying by remember { mutableStateOf(false) }
    var verifyResult by remember { mutableStateOf<QrVerifyResult?>(null) }
    var errorMessage by remember { mutableStateOf<String?>(null) }
    var noticeMessage by remember { mutableStateOf<String?>(null) }

    // Worker's active assignments for selector if assignmentId wasn't passed directly
    var activeAssignments by remember { mutableStateOf<List<CollectionAssignment>>(emptyList()) }

    LaunchedEffect(Unit) {
        if (initialAssignmentId == null) {
            try {
                val list = repository.getAssignments()
                activeAssignments = list.filter { it.assignmentStatus in listOf("In Progress", "Accepted") }
                if (activeAssignments.isNotEmpty() && assignmentIdInput.isBlank()) {
                    assignmentIdInput = activeAssignments.first().id.toString()
                }
            } catch (_: Exception) {}
        }
    }

    fun executeVerification(codeToVerify: String) {
        val targetAssignmentId = assignmentIdInput.toIntOrNull()
        if (targetAssignmentId == null) {
            errorMessage = "Please enter or select a valid Assignment ID before scanning."
            return
        }

        verifying = true
        errorMessage = null
        noticeMessage = null

        val currentCoords = LocationTrackingService.lastCoordinates.value

        scope.launch {
            try {
                val result = repository.verifyQr(
                    code = codeToVerify.trim(),
                    assignmentId = targetAssignmentId,
                    latitude = currentCoords?.first,
                    longitude = currentCoords?.second
                )
                verifyResult = result
                noticeMessage = result.message
            } catch (e: Exception) {
                errorMessage = e.message ?: "Verification failed."
                verifyResult = null
            } finally {
                verifying = false
            }
        }
    }

    val scanLauncher = rememberLauncherForActivityResult(contract = ScanContract()) { result ->
        if (result.contents != null) {
            scannedContent = result.contents
            executeVerification(result.contents)
        } else {
            noticeMessage = "Scan cancelled or no QR code detected."
        }
    }

    fun launchScanner() {
        if (assignmentIdInput.toIntOrNull() == null) {
            errorMessage = "Please enter or select an Assignment ID first."
            return
        }
        val options = ScanOptions().apply {
            setPrompt("Align the EcoTrace collection point or bin QR code within the frame")
            setBeepEnabled(true)
            setOrientationLocked(false)
            setBarcodeImageEnabled(false)
        }
        scanLauncher.launch(options)
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("On-Site QR Verification", fontWeight = FontWeight.Bold) },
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
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .background(MaterialTheme.colorScheme.background)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            // Error banner
            errorMessage?.let {
                ErrorBanner(it, onDismiss = { errorMessage = null })
            }

            // Notice
            noticeMessage?.let { notice ->
                Surface(
                    shape = RoundedCornerShape(10.dp),
                    color = if (verifyResult?.verified == true) StatusTeal.copy(alpha = 0.12f) else MaterialTheme.colorScheme.surfaceVariant,
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Row(
                        modifier = Modifier.padding(12.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Icon(
                            if (verifyResult?.verified == true) Icons.Default.CheckCircle else Icons.Default.Info,
                            contentDescription = null,
                            tint = if (verifyResult?.verified == true) StatusTeal else MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        Text(
                            notice,
                            style = MaterialTheme.typography.bodyMedium,
                            color = if (verifyResult?.verified == true) StatusTeal else MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }

            // Assignment ID Context Card
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                elevation = CardDefaults.cardElevation(1.dp)
            ) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Target Assignment", style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.Bold)

                    if (activeAssignments.isNotEmpty() && initialAssignmentId == null) {
                        Text("Select active collection assignment to verify:", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            activeAssignments.forEach { a ->
                                val isSelected = assignmentIdInput == a.id.toString()
                                FilterChip(
                                    selected = isSelected,
                                    onClick = { assignmentIdInput = a.id.toString() },
                                    label = { Text("Task #${a.id} (${a.collectionRequest?.requestCode ?: ""})") }
                                )
                            }
                        }
                    } else {
                        OutlinedTextField(
                            value = assignmentIdInput,
                            onValueChange = { assignmentIdInput = it },
                            label = { Text("Assignment ID") },
                            placeholder = { Text("e.g. 12") },
                            singleLine = true,
                            enabled = initialAssignmentId == null,
                            modifier = Modifier.fillMaxWidth()
                        )
                    }
                }
            }

            // Verification Success Card
            if (verifyResult != null && verifyResult!!.verified) {
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(16.dp),
                    colors = CardDefaults.cardColors(containerColor = Emerald50),
                    border = CardDefaults.outlinedCardBorder().copy(brush = androidx.compose.ui.graphics.SolidColor(Emerald600)),
                    elevation = CardDefaults.cardElevation(2.dp)
                ) {
                    Column(
                        modifier = Modifier.padding(20.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(10.dp)
                        ) {
                            Icon(Icons.Default.CheckCircle, contentDescription = null, tint = Emerald600, modifier = Modifier.size(28.dp))
                            Column {
                                Text("Arrival Verified On-Site", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold, color = Forest900)
                                Text(
                                    if (verifyResult!!.alreadyVerified) "Already recorded on ledger" else "Audit record confirmed",
                                    style = MaterialTheme.typography.bodySmall,
                                    color = Emerald600
                                )
                            }
                        }

                        verifyResult!!.verification?.let { v ->
                            Divider(color = Emerald200)
                            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                                Text("Method", style = MaterialTheme.typography.bodySmall, color = Forest800)
                                Text(v.verificationMethod, style = MaterialTheme.typography.bodySmall, fontWeight = FontWeight.Bold, color = Forest900)
                            }
                            v.distanceMeters?.let { dist ->
                                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                                    Text("GPS Distance", style = MaterialTheme.typography.bodySmall, color = Forest800)
                                    Text("${dist.toInt()} meters from site", style = MaterialTheme.typography.bodySmall, fontWeight = FontWeight.Bold, color = Forest900)
                                }
                            }
                        }

                        Button(
                            onClick = onBack,
                            modifier = Modifier.fillMaxWidth(),
                            shape = RoundedCornerShape(10.dp),
                            colors = ButtonDefaults.buttonColors(containerColor = Emerald600)
                        ) {
                            Icon(Icons.Default.Done, contentDescription = null)
                            Spacer(Modifier.width(8.dp))
                            Text("Confirm & Return to Assignment")
                        }
                    }
                }
            }

            // Scanner Viewfinder Card
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                elevation = CardDefaults.cardElevation(2.dp)
            ) {
                Column(
                    modifier = Modifier.padding(24.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(16.dp)
                ) {
                    Box(
                        modifier = Modifier
                            .size(140.dp)
                            .clip(RoundedCornerShape(16.dp))
                            .background(Emerald50)
                            .border(2.dp, MaterialTheme.colorScheme.primary, RoundedCornerShape(16.dp)),
                        contentAlignment = Alignment.Center
                    ) {
                        if (verifying) {
                            CircularProgressIndicator(color = MaterialTheme.colorScheme.primary)
                        } else {
                            Icon(
                                Icons.Default.QrCodeScanner,
                                contentDescription = "QR Scanner",
                                modifier = Modifier.size(70.dp),
                                tint = MaterialTheme.colorScheme.primary
                            )
                        }
                    }

                    Text(
                        "Scan Collection Point QR",
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = FontWeight.Bold
                    )
                    Text(
                        "Point the camera at the physical QR placard installed at the waste location or smart bin to cryptographically verify your on-site presence.",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        textAlign = androidx.compose.ui.text.style.TextAlign.Center
                    )

                    Button(
                        onClick = { launchScanner() },
                        enabled = !verifying,
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(50.dp),
                        shape = RoundedCornerShape(12.dp)
                    ) {
                        Icon(Icons.Default.CameraAlt, contentDescription = null)
                        Spacer(Modifier.width(8.dp))
                        Text(if (verifying) "Verifying with server…" else "Open Camera Scanner")
                    }
                }
            }

            // Manual Code Entry Fallback Card
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                elevation = CardDefaults.cardElevation(1.dp)
            ) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Text("Manual Code Entry (Fallback)", style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold)
                    Text(
                        "If the camera is unavailable or the QR is damaged, enter the QR token, Task Code, or Report Code manually:",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )

                    OutlinedTextField(
                        value = manualInput,
                        onValueChange = { manualInput = it },
                        label = { Text("QR Token / Task Code") },
                        placeholder = { Text("e.g. ECO-QR-XXXX or TASK-20261102-0001") },
                        singleLine = true,
                        modifier = Modifier.fillMaxWidth()
                    )

                    Button(
                        onClick = {
                            if (manualInput.isNotBlank()) {
                                executeVerification(manualInput.trim())
                            }
                        },
                        enabled = manualInput.isNotBlank() && !verifying,
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(8.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.primary)
                    ) {
                        if (verifying) {
                            CircularProgressIndicator(Modifier.size(18.dp), color = Color.White, strokeWidth = 2.dp)
                            Spacer(Modifier.width(8.dp))
                            Text("Verifying…")
                        } else {
                            Text("Submit Manual Verification")
                        }
                    }
                }
            }

            Spacer(Modifier.height(16.dp))
        }
    }
}
