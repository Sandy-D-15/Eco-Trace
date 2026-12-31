package com.ecotrace.app.ui.assignments

import android.app.Application
import android.net.Uri
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.ecotrace.app.data.api.CollectionAssignment
import com.ecotrace.app.data.api.WorkerProfile
import com.ecotrace.app.data.repository.WorkerRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

data class AssignmentsUiState(
    val profile: WorkerProfile? = null,
    val assignments: List<CollectionAssignment> = emptyList(),
    val isLoading: Boolean = false,
    val actionLoading: Boolean = false,  // spinner for accept/start/complete
    val error: String? = null,
    val successMessage: String? = null
)

class AssignmentsViewModel(app: Application) : AndroidViewModel(app) {

    private val repository = WorkerRepository(app)

    private val _ui = MutableStateFlow(AssignmentsUiState(isLoading = true))
    val ui: StateFlow<AssignmentsUiState> = _ui.asStateFlow()

    init { loadAll() }

    fun loadAll() {
        _ui.value = _ui.value.copy(isLoading = true, error = null)
        viewModelScope.launch {
            try {
                val profile     = repository.getProfile()
                val assignments = repository.getAssignments()
                _ui.value = _ui.value.copy(
                    profile     = profile,
                    assignments = assignments,
                    isLoading   = false
                )
            } catch (e: Exception) {
                _ui.value = _ui.value.copy(isLoading = false, error = e.message)
            }
        }
    }

    fun acceptAssignment(id: Int) = launchAction("Assignment accepted.") {
        repository.acceptAssignment(id)
    }

    fun startAssignment(id: Int) = launchAction("Collection started.") {
        repository.startAssignment(id)
    }

    fun completeAssignment(id: Int) = launchAction("Collection completed ✓") {
        repository.completeAssignment(id)
    }

    fun submitEvidence(
        assignmentId: Int,
        beforeBytes: ByteArray,
        afterBytes: ByteArray,
        quantity: String,
        unit: String,
        notes: String,
        latitude: Double?,
        longitude: Double?
    ) {
        _ui.value = _ui.value.copy(actionLoading = true, error = null, successMessage = null)
        viewModelScope.launch {
            try {
                repository.submitEvidence(
                    assignmentId,
                    beforeBytes,
                    afterBytes,
                    quantity,
                    unit,
                    notes,
                    latitude,
                    longitude,
                )
                _ui.value = _ui.value.copy(
                    actionLoading  = false,
                    successMessage = "Evidence submitted. Tap 'Complete Collection' when ready."
                )
                reload()
            } catch (e: Exception) {
                _ui.value = _ui.value.copy(actionLoading = false, error = e.message)
            }
        }
    }

    fun clearMessages() {
        _ui.value = _ui.value.copy(error = null, successMessage = null)
    }

    // ---- private helpers ------------------------------------------------

    private fun launchAction(successMsg: String, block: suspend () -> Unit) {
        _ui.value = _ui.value.copy(actionLoading = true, error = null, successMessage = null)
        viewModelScope.launch {
            try {
                block()
                _ui.value = _ui.value.copy(actionLoading = false, successMessage = successMsg)
                reload()
            } catch (e: Exception) {
                _ui.value = _ui.value.copy(actionLoading = false, error = e.message)
            }
        }
    }

    private suspend fun reload() {
        try {
            val assignments = repository.getAssignments()
            _ui.value = _ui.value.copy(assignments = assignments)
        } catch (_: Exception) { /* silent – the user can pull-to-refresh */ }
    }
}

