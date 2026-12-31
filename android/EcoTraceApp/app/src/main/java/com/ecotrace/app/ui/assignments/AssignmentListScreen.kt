package com.ecotrace.app.ui.assignments

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.ecotrace.app.data.api.CollectionAssignment
import com.ecotrace.app.ui.dashboard.ErrorBanner
import com.ecotrace.app.ui.theme.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AssignmentListScreen(
    vm: AssignmentsViewModel,
    onDetail: (Int) -> Unit,
    onBack: () -> Unit
) {
    val state by vm.ui.collectAsState()
    var selectedTab by remember { mutableIntStateOf(0) }
    val tabs = listOf("Active", "Completed", "All")

    LaunchedEffect(Unit) { vm.loadAll() }

    val filtered = when (selectedTab) {
        0 -> state.assignments.filter { it.assignmentStatus in listOf("Assigned", "Accepted", "In Progress", "Collected") }
        1 -> state.assignments.filter { it.assignmentStatus == "Completed" }
        else -> state.assignments
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("My Assignments", fontWeight = FontWeight.Bold) },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.Default.ArrowBack, contentDescription = "Back")
                    }
                },
                actions = {
                    IconButton(onClick = { vm.loadAll() }) {
                        Icon(Icons.Default.Refresh, contentDescription = "Refresh")
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = MaterialTheme.colorScheme.primary,
                    titleContentColor = Color.White,
                    navigationIconContentColor = Color.White,
                    actionIconContentColor = Color.White
                )
            )
        }
    ) { padding ->
        Column(
            Modifier
                .fillMaxSize()
                .background(MaterialTheme.colorScheme.background)
                .padding(padding)
        ) {
            // Tab row
            TabRow(selectedTabIndex = selectedTab) {
                tabs.forEachIndexed { index, title ->
                    Tab(
                        selected = selectedTab == index,
                        onClick  = { selectedTab = index },
                        text     = { Text(title) }
                    )
                }
            }

            if (state.isLoading) {
                Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator()
                }
                return@Scaffold
            }

            state.error?.let {
                ErrorBanner(it, onDismiss = { vm.clearMessages() })
            }

            if (filtered.isEmpty()) {
                Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        Text("📋", style = MaterialTheme.typography.displaySmall)
                        Spacer(Modifier.height(8.dp))
                        Text("No assignments here", style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
                return@Scaffold
            }

            LazyColumn(
                contentPadding = PaddingValues(16.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                items(filtered, key = { it.id }) { assignment ->
                    AssignmentCard(assignment = assignment, onClick = { onDetail(assignment.id) })
                }
            }
        }
    }
}

@Composable
fun AssignmentCard(
    assignment: CollectionAssignment,
    onClick: () -> Unit
) {
    val req = assignment.collectionRequest
    val (statusColor, statusBg) = statusColors(assignment.assignmentStatus)

    Card(
        onClick   = onClick,
        modifier  = Modifier.fillMaxWidth(),
        shape     = RoundedCornerShape(12.dp),
        colors    = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        elevation = CardDefaults.cardElevation(2.dp)
    ) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(
                Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    req?.requestCode ?: "Task #${assignment.id}",
                    style = MaterialTheme.typography.labelMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
                StatusBadge(assignment.assignmentStatus, statusColor, statusBg)
            }

            Text(
                req?.reportTitle ?: "Waste Collection Task",
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.SemiBold
            )

            req?.wasteCategory?.let {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                    Icon(Icons.Default.Category, contentDescription = null, modifier = Modifier.size(14.dp), tint = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }

            req?.address?.let {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                    Icon(Icons.Default.LocationOn, contentDescription = null, modifier = Modifier.size(14.dp), tint = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 2)
                }
            }

            req?.priority?.let {
                PriorityBadge(it)
            }

            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
                Icon(Icons.Default.ChevronRight, contentDescription = null, tint = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}

@Composable
fun StatusBadge(status: String, color: Color, bg: Color) {
    Surface(shape = RoundedCornerShape(50), color = bg) {
        Text(
            status,
            modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp),
            style    = MaterialTheme.typography.labelSmall,
            color    = color,
            fontWeight = FontWeight.SemiBold
        )
    }
}

@Composable
fun PriorityBadge(priority: String) {
    val (color, bg) = when (priority.lowercase()) {
        "critical" -> Pair(Color(0xFFDC2626), Color(0xFFFEE2E2))
        "high"     -> Pair(Color(0xFFEA580C), Color(0xFFFEF3C7))
        "medium"   -> Pair(Color(0xFF2563EB), Color(0xFFDBEAFE))
        else       -> Pair(StatusGray, Color(0xFFF1F5F9))
    }
    Surface(shape = RoundedCornerShape(4.dp), color = bg) {
        Text(
            "● $priority",
            modifier = Modifier.padding(horizontal = 8.dp, vertical = 2.dp),
            style = MaterialTheme.typography.labelSmall,
            color = color,
            fontWeight = FontWeight.SemiBold
        )
    }
}

fun statusColors(status: String): Pair<Color, Color> = when (status) {
    "Assigned"    -> Pair(StatusAmber,  StatusAmber.copy(alpha = 0.12f))
    "Accepted"    -> Pair(StatusBlue,   StatusBlue.copy(alpha = 0.12f))
    "In Progress" -> Pair(StatusOrange, StatusOrange.copy(alpha = 0.12f))
    "Collected"   -> Pair(StatusTeal,   StatusTeal.copy(alpha = 0.12f))
    else          -> Pair(StatusGray,   StatusGray.copy(alpha = 0.12f))
}

