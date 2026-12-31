package com.ecotrace.app.ui.evidence

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.core.content.FileProvider
import com.ecotrace.app.ui.assignments.AssignmentsViewModel
import com.ecotrace.app.ui.dashboard.ErrorBanner
import com.ecotrace.app.ui.theme.*
import com.google.android.gms.location.LocationServices
import java.io.ByteArrayOutputStream
import java.io.File

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun EvidenceScreen(
    assignmentId: Int,
    vm: AssignmentsViewModel,
    onBack: () -> Unit
) {
    val context = LocalContext.current
    val state by vm.ui.collectAsState()
    val assignment = state.assignments.find { it.id == assignmentId }
    val req = assignment?.collectionRequest

    var beforeUri by remember { mutableStateOf<Uri?>(null) }
    var afterUri by remember { mutableStateOf<Uri?>(null) }

    var beforeBitmap by remember { mutableStateOf<Bitmap?>(null) }
    var afterBitmap by remember { mutableStateOf<Bitmap?>(null) }

    var tempCameraUri by remember { mutableStateOf<Uri?>(null) }
    var currentTarget by remember { mutableStateOf<String?>(null) } // "before" or "after"

    var quantity by remember {
        mutableStateOf(req?.estimatedWasteQuantity?.toString() ?: "10.0")
    }
    var unit by remember {
        mutableStateOf(req?.quantityUnit ?: "kg")
    }
    var notes by remember { mutableStateOf("") }
    var locationTag by remember { mutableStateOf<String?>(null) }
    var evidenceLatitude by remember { mutableStateOf<Double?>(null) }
    var evidenceLongitude by remember { mutableStateOf<Double?>(null) }
    var localError by remember { mutableStateOf<String?>(null) }

    // Helper to create a temp file URI for camera
    fun createTempImageUri(): Uri {
        val tempFile = File.createTempFile("evidence_", ".jpg", context.cacheDir).apply {
            createNewFile()
            deleteOnExit()
        }
        return FileProvider.getUriForFile(
            context,
            "${context.packageName}.fileprovider",
            tempFile
        )
    }

    // Camera launcher
    val cameraLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.TakePicture()
    ) { success ->
        if (success && tempCameraUri != null) {
            try {
                val stream = context.contentResolver.openInputStream(tempCameraUri!!)
                val bmp = BitmapFactory.decodeStream(stream)
                if (currentTarget == "before") {
                    beforeUri = tempCameraUri
                    beforeBitmap = bmp
                } else if (currentTarget == "after") {
                    afterUri = tempCameraUri
                    afterBitmap = bmp
                }
            } catch (e: Exception) {
                localError = "Failed to load camera image: ${e.message}"
            }
        }
    }

    // Gallery picker
    val galleryLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.GetContent()
    ) { uri ->
        if (uri != null) {
            try {
                val stream = context.contentResolver.openInputStream(uri)
                val bmp = BitmapFactory.decodeStream(stream)
                if (currentTarget == "before") {
                    beforeUri = uri
                    beforeBitmap = bmp
                } else if (currentTarget == "after") {
                    afterUri = uri
                    afterBitmap = bmp
                }
            } catch (e: Exception) {
                localError = "Failed to load gallery image: ${e.message}"
            }
        }
    }

    // Camera permission launcher
    val cameraPermissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission()
    ) { isGranted ->
        if (isGranted) {
            val uri = createTempImageUri()
            tempCameraUri = uri
            cameraLauncher.launch(uri)
        } else {
            localError = "Camera permission is required to take photos."
        }
    }

    // GPS location check
    val locationPermissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission()
    ) { isGranted ->
        if (isGranted) {
            val fusedClient = LocationServices.getFusedLocationProviderClient(context)
            try {
                fusedClient.lastLocation.addOnSuccessListener { loc ->
                    if (loc != null) {
                        evidenceLatitude = loc.latitude
                        evidenceLongitude = loc.longitude
                        locationTag = "Lat: %.5f, Lon: %.5f".format(loc.latitude, loc.longitude)
                    } else {
                        locationTag = "Location active (GPS ready)"
                    }
                }
            } catch (e: SecurityException) {
                locationTag = "Location permission unavailable"
            }
        }
    }

    LaunchedEffect(Unit) {
        if (ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED) {
            val fusedClient = LocationServices.getFusedLocationProviderClient(context)
            try {
                fusedClient.lastLocation.addOnSuccessListener { loc ->
                    if (loc != null) {
                        evidenceLatitude = loc.latitude
                        evidenceLongitude = loc.longitude
                        locationTag = "Lat: %.5f, Lon: %.5f".format(loc.latitude, loc.longitude)
                    }
                }
            } catch (_: SecurityException) {}
        } else {
            locationPermissionLauncher.launch(Manifest.permission.ACCESS_FINE_LOCATION)
        }
    }

    // Process and submit
    fun handleSubmit() {
        localError = null
        if (beforeBitmap == null || afterBitmap == null) {
            localError = "Both before and after photos are required."
            return
        }
        val qVal = quantity.toDoubleOrNull()
        if (qVal == null || qVal <= 0) {
            localError = "Please enter a valid collected waste quantity (> 0)."
            return
        }
        if (unit.isBlank()) {
            localError = "Please specify a unit (e.g. kg, tons)."
            return
        }

        try {
            val beforeStream = ByteArrayOutputStream()
            beforeBitmap!!.compress(Bitmap.CompressFormat.JPEG, 85, beforeStream)
            val beforeBytes = beforeStream.toByteArray()

            val afterStream = ByteArrayOutputStream()
            afterBitmap!!.compress(Bitmap.CompressFormat.JPEG, 85, afterStream)
            val afterBytes = afterStream.toByteArray()

            val combinedNotes = buildString {
                if (notes.isNotBlank()) append(notes.trim())
                if (locationTag != null) {
                    if (isNotEmpty()) append(" | ")
                    append("GPS: $locationTag")
                }
            }

            vm.submitEvidence(
                assignmentId = assignmentId,
                beforeBytes = beforeBytes,
                afterBytes = afterBytes,
                quantity = quantity.trim(),
                unit = unit.trim(),
                notes = combinedNotes,
                latitude = evidenceLatitude,
                longitude = evidenceLongitude,
            )
        } catch (e: Exception) {
            localError = "Image processing failed: ${e.message}"
        }
    }

    // React to success message
    LaunchedEffect(state.successMessage) {
        if (state.successMessage != null) {
            // Give user a brief moment to see success or navigate back
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Upload Evidence", fontWeight = FontWeight.Bold) },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.Default.ArrowBack, contentDescription = "Back")
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = MaterialTheme.colorScheme.primary,
                    titleContentColor = androidx.compose.ui.graphics.Color.White,
                    navigationIconContentColor = androidx.compose.ui.graphics.Color.White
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
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            // Task info header
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                elevation = CardDefaults.cardElevation(2.dp)
            ) {
                Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text(
                        req?.requestCode ?: "Task #$assignmentId",
                        style = MaterialTheme.typography.labelMedium,
                        color = MaterialTheme.colorScheme.primary,
                        fontWeight = FontWeight.Bold
                    )
                    Text(
                        req?.reportTitle ?: "Waste Collection",
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = FontWeight.SemiBold
                    )
                    req?.address?.let {
                        Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
            }

            // Error & Success Banners
            localError?.let { ErrorBanner(it) { localError = null } }
            state.error?.let { ErrorBanner(it) { vm.clearMessages() } }
            state.successMessage?.let {
                Surface(
                    shape = RoundedCornerShape(10.dp),
                    color = StatusTeal.copy(alpha = 0.15f),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Row(
                        modifier = Modifier.padding(14.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        Icon(Icons.Default.CheckCircle, null, tint = StatusTeal)
                        Column(modifier = Modifier.weight(1f)) {
                            Text(it, color = StatusTeal, fontWeight = FontWeight.SemiBold)
                        }
                        Button(
                            onClick = onBack,
                            colors = ButtonDefaults.buttonColors(containerColor = StatusTeal),
                            shape = RoundedCornerShape(8.dp)
                        ) {
                            Text("Done")
                        }
                    }
                }
            }

            // Before Photo
            EvidencePhotoCard(
                title = "1. Before Collection Photo",
                subtitle = "Take or choose a clear photo showing accumulated waste",
                bitmap = beforeBitmap,
                onTakePhoto = {
                    currentTarget = "before"
                    if (ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) {
                        val uri = createTempImageUri()
                        tempCameraUri = uri
                        cameraLauncher.launch(uri)
                    } else {
                        cameraPermissionLauncher.launch(Manifest.permission.CAMERA)
                    }
                },
                onPickGallery = {
                    currentTarget = "before"
                    galleryLauncher.launch("image/*")
                }
            )

            // After Photo
            EvidencePhotoCard(
                title = "2. After Collection Photo",
                subtitle = "Take or choose a photo of the cleaned site",
                bitmap = afterBitmap,
                onTakePhoto = {
                    currentTarget = "after"
                    if (ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) {
                        val uri = createTempImageUri()
                        tempCameraUri = uri
                        cameraLauncher.launch(uri)
                    } else {
                        cameraPermissionLauncher.launch(Manifest.permission.CAMERA)
                    }
                },
                onPickGallery = {
                    currentTarget = "after"
                    galleryLauncher.launch("image/*")
                }
            )

            // Quantity & Unit
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                elevation = CardDefaults.cardElevation(2.dp)
            ) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    Text("Collection Metrics", style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold)

                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        OutlinedTextField(
                            value = quantity,
                            onValueChange = { quantity = it },
                            label = { Text("Quantity") },
                            placeholder = { Text("e.g. 15.5") },
                            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
                            singleLine = true,
                            modifier = Modifier.weight(1.5f)
                        )
                        OutlinedTextField(
                            value = unit,
                            onValueChange = { unit = it },
                            label = { Text("Unit") },
                            placeholder = { Text("kg") },
                            singleLine = true,
                            modifier = Modifier.weight(1f)
                        )
                    }

                    OutlinedTextField(
                        value = notes,
                        onValueChange = { notes = it },
                        label = { Text("Notes / Observations (Optional)") },
                        placeholder = { Text("e.g. Cleaned using vehicle MH-04-AB-1234, segregated plastic") },
                        minLines = 2,
                        maxLines = 4,
                        modifier = Modifier.fillMaxWidth()
                    )

                    // GPS location badge
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Icon(
                            Icons.Default.LocationOn,
                            contentDescription = null,
                            tint = if (locationTag != null) StatusTeal else MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.size(18.dp)
                        )
                        Text(
                            locationTag ?: "Location tag ready (requesting GPS...)",
                            style = MaterialTheme.typography.bodySmall,
                            color = if (locationTag != null) StatusTeal else MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }

            // Submit Button
            Button(
                onClick = { handleSubmit() },
                enabled = !state.actionLoading && beforeBitmap != null && afterBitmap != null,
                modifier = Modifier
                    .fillMaxWidth()
                    .height(52.dp),
                shape = RoundedCornerShape(12.dp),
                colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.primary)
            ) {
                if (state.actionLoading) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(22.dp),
                        color = androidx.compose.ui.graphics.Color.White,
                        strokeWidth = 2.dp
                    )
                    Spacer(Modifier.width(10.dp))
                    Text("Uploading Evidence...")
                } else {
                    Icon(Icons.Default.CloudUpload, contentDescription = null)
                    Spacer(Modifier.width(8.dp))
                    Text("Submit Collection Evidence")
                }
            }

            Spacer(Modifier.height(16.dp))
        }
    }
}

@Composable
private fun EvidencePhotoCard(
    title: String,
    subtitle: String,
    bitmap: Bitmap?,
    onTakePhoto: () -> Unit,
    onPickGallery: () -> Unit
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        elevation = CardDefaults.cardElevation(2.dp)
    ) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Text(title, style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold)
            Text(subtitle, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)

            // Preview box
            if (bitmap != null) {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(180.dp)
                        .clip(RoundedCornerShape(8.dp))
                        .border(1.dp, BorderLight, RoundedCornerShape(8.dp))
                ) {
                    Image(
                        bitmap = bitmap.asImageBitmap(),
                        contentDescription = title,
                        modifier = Modifier.fillMaxSize(),
                        contentScale = ContentScale.Crop
                    )
                    Surface(
                        color = androidx.compose.ui.graphics.Color.Black.copy(alpha = 0.6f),
                        shape = RoundedCornerShape(4.dp),
                        modifier = Modifier
                            .align(Alignment.BottomEnd)
                            .padding(8.dp)
                    ) {
                        Text(
                            "Photo attached ✓",
                            color = androidx.compose.ui.graphics.Color.White,
                            style = MaterialTheme.typography.labelSmall,
                            modifier = Modifier.padding(horizontal = 6.dp, vertical = 2.dp)
                        )
                    }
                }
            } else {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(130.dp)
                        .clip(RoundedCornerShape(8.dp))
                        .background(SurfaceVariant)
                        .border(1.dp, BorderLight, RoundedCornerShape(8.dp)),
                    contentAlignment = Alignment.Center
                ) {
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        Icon(
                            Icons.Default.AddPhotoAlternate,
                            contentDescription = null,
                            modifier = Modifier.size(36.dp),
                            tint = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        Spacer(Modifier.height(4.dp))
                        Text(
                            "No photo selected",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }

            // Buttons
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(
                    onClick = onTakePhoto,
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(8.dp)
                ) {
                    Icon(Icons.Default.CameraAlt, contentDescription = null, modifier = Modifier.size(18.dp))
                    Spacer(Modifier.width(6.dp))
                    Text("Camera")
                }
                OutlinedButton(
                    onClick = onPickGallery,
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(8.dp)
                ) {
                    Icon(Icons.Default.PhotoLibrary, contentDescription = null, modifier = Modifier.size(18.dp))
                    Spacer(Modifier.width(6.dp))
                    Text("Gallery")
                }
            }
        }
    }
}

