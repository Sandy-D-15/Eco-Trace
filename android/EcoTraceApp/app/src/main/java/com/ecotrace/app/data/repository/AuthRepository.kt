package com.ecotrace.app.data.repository

import com.ecotrace.app.data.api.LoginRequest
import com.ecotrace.app.data.api.LoginResponse
import com.ecotrace.app.data.api.RetrofitClient
import com.ecotrace.app.data.local.TokenStore
import java.io.IOException

/**
 * Handles login / logout and token management.
 */
class AuthRepository(private val store: TokenStore) {

    suspend fun login(email: String, password: String, baseUrl: String): LoginResponse {
        RetrofitClient.updateBaseUrl(baseUrl)
        val response = RetrofitClient.apiService.login(LoginRequest(email.trim(), password))
        val body = response.body()
        if (!response.isSuccessful || body?.accessToken.isNullOrBlank()) {
            throw IOException(body?.message ?: "Login failed (${response.code()}).")
        }
        if (body?.user?.role != "worker") {
            throw IOException("This application is for waste collection worker accounts only.")
        }
        val token = body.accessToken!!
        store.saveToken(token)
        store.saveEmail(email.trim())
        store.saveBaseUrl(baseUrl)
        RetrofitClient.setAccessToken(token)
        return body
    }

    fun logout() {
        store.clearToken()
        RetrofitClient.setAccessToken(null)
    }

    fun restoreSession(): Boolean {
        val token = store.getToken() ?: return false
        val url   = store.getBaseUrl()
        RetrofitClient.updateBaseUrl(url)
        RetrofitClient.setAccessToken(token)
        return true
    }

    fun getSavedEmail(): String  = store.getEmail()
    fun getSavedBaseUrl(): String = store.getBaseUrl()
}

