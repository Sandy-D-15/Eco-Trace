package com.ecotrace.app.ui.auth

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.ecotrace.app.data.local.TokenStore
import com.ecotrace.app.data.repository.AuthRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

data class LoginUiState(
    val email: String    = "",
    val password: String = "",
    val baseUrl: String  = TokenStore.DEFAULT_BASE_URL,
    val isLoading: Boolean = false,
    val error: String?   = null,
    val isLoggedIn: Boolean = false
)

class LoginViewModel(app: Application) : AndroidViewModel(app) {

    private val store      = TokenStore(app)
    val repository         = AuthRepository(store)

    private val _uiState = MutableStateFlow(
        LoginUiState(
            email   = store.getEmail(),
            baseUrl = store.getBaseUrl()
        )
    )
    val uiState: StateFlow<LoginUiState> = _uiState.asStateFlow()

    fun onEmailChange(v: String)    { _uiState.value = _uiState.value.copy(email = v, error = null) }
    fun onPasswordChange(v: String) { _uiState.value = _uiState.value.copy(password = v, error = null) }
    fun onBaseUrlChange(v: String)  { _uiState.value = _uiState.value.copy(baseUrl = v, error = null) }

    fun login() {
        val s = _uiState.value
        if (s.email.isBlank() || s.password.isBlank()) return
        _uiState.value = s.copy(isLoading = true, error = null)
        viewModelScope.launch {
            try {
                repository.login(s.email, s.password, s.baseUrl)
                _uiState.value = _uiState.value.copy(isLoading = false, isLoggedIn = true)
            } catch (e: Exception) {
                _uiState.value = _uiState.value.copy(isLoading = false, error = e.message)
            }
        }
    }

    fun clearError() { _uiState.value = _uiState.value.copy(error = null) }
}

