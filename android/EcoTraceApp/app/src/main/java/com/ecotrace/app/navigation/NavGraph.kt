package com.ecotrace.app.navigation

import android.app.Application
import androidx.compose.runtime.Composable
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.ecotrace.app.data.local.TokenStore
import com.ecotrace.app.data.repository.AuthRepository
import com.ecotrace.app.ui.assignments.AssignmentDetailScreen
import com.ecotrace.app.ui.assignments.AssignmentListScreen
import com.ecotrace.app.ui.assignments.AssignmentsViewModel
import com.ecotrace.app.ui.auth.LoginScreen
import com.ecotrace.app.ui.auth.LoginViewModel
import com.ecotrace.app.ui.dashboard.DashboardScreen
import com.ecotrace.app.ui.evidence.EvidenceScreen
import com.ecotrace.app.ui.notifications.NotificationScreen
import com.ecotrace.app.ui.qr.QrScanScreen
import com.ecotrace.app.ui.route.RouteScreen

object Routes {
    const val LOGIN            = "login"
    const val DASHBOARD        = "dashboard"
    const val ASSIGNMENT_LIST  = "assignment_list"
    const val ASSIGNMENT_DETAIL = "assignment_detail/{assignmentId}"
    const val EVIDENCE         = "evidence/{assignmentId}"
    const val QR_SCAN          = "qr_scan?assignmentId={assignmentId}"
    const val ROUTE            = "route"
    const val NOTIFICATIONS    = "notifications"

    fun assignmentDetail(id: Int) = "assignment_detail/$id"
    fun evidence(id: Int)         = "evidence/$id"
    fun qrScan(assignmentId: Int? = null) = if (assignmentId != null) "qr_scan?assignmentId=$assignmentId" else "qr_scan"
}

@Composable
fun EcoTraceNavGraph() {
    val context    = LocalContext.current
    val store      = TokenStore(context)
    val authRepo   = AuthRepository(store)
    val hasSession = authRepo.restoreSession()

    val navController = rememberNavController()
    val startDest     = if (hasSession) Routes.DASHBOARD else Routes.LOGIN

    NavHost(navController = navController, startDestination = startDest) {

        composable(Routes.LOGIN) {
            val vm: LoginViewModel = viewModel()
            LoginScreen(
                vm          = vm,
                onLoggedIn  = {
                    navController.navigate(Routes.DASHBOARD) {
                        popUpTo(Routes.LOGIN) { inclusive = true }
                    }
                }
            )
        }

        composable(Routes.DASHBOARD) {
            val vm: AssignmentsViewModel = viewModel()
            DashboardScreen(
                vm           = vm,
                onViewTasks  = { navController.navigate(Routes.ASSIGNMENT_LIST) },
                onQrScan     = { navController.navigate(Routes.QR_SCAN) },
                onViewRoute  = { navController.navigate(Routes.ROUTE) },
                onViewNotifications = { navController.navigate(Routes.NOTIFICATIONS) },
                onLogout     = {
                    authRepo.logout()
                    navController.navigate(Routes.LOGIN) {
                        popUpTo(0) { inclusive = true }
                    }
                }
            )
        }

        composable(Routes.ASSIGNMENT_LIST) {
            val vm: AssignmentsViewModel = viewModel()
            AssignmentListScreen(
                vm         = vm,
                onDetail   = { id -> navController.navigate(Routes.assignmentDetail(id)) },
                onBack     = { navController.popBackStack() }
            )
        }

        composable(
            Routes.ASSIGNMENT_DETAIL,
            arguments = listOf(navArgument("assignmentId") { type = NavType.IntType })
        ) { backStack ->
            val id = backStack.arguments?.getInt("assignmentId") ?: return@composable
            val vm: AssignmentsViewModel = viewModel()
            AssignmentDetailScreen(
                assignmentId = id,
                vm           = vm,
                onEvidence   = { navController.navigate(Routes.evidence(id)) },
                onVerifyQr   = { navController.navigate(Routes.qrScan(id)) },
                onBack       = { navController.popBackStack() }
            )
        }

        composable(
            Routes.EVIDENCE,
            arguments = listOf(navArgument("assignmentId") { type = NavType.IntType })
        ) { backStack ->
            val id = backStack.arguments?.getInt("assignmentId") ?: return@composable
            val vm: AssignmentsViewModel = viewModel()
            EvidenceScreen(
                assignmentId = id,
                vm           = vm,
                onBack       = { navController.popBackStack() }
            )
        }

        composable(
            Routes.QR_SCAN,
            arguments = listOf(
                navArgument("assignmentId") {
                    type = NavType.StringType
                    nullable = true
                    defaultValue = null
                }
            )
        ) { backStack ->
            val assignId = backStack.arguments?.getString("assignmentId")?.toIntOrNull()
            QrScanScreen(
                initialAssignmentId = assignId,
                onBack = { navController.popBackStack() }
            )
        }

        composable(Routes.ROUTE) {
            RouteScreen(onBack = { navController.popBackStack() })
        }

        composable(Routes.NOTIFICATIONS) {
            NotificationScreen(onBack = { navController.popBackStack() })
        }
    }
}

