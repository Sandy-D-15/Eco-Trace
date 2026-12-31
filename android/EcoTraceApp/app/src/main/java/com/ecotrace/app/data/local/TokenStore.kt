package com.ecotrace.app.data.local

import android.content.Context
import android.content.SharedPreferences

/**
 * Thin wrapper around SharedPreferences for token + settings storage.
 * Acceptable for an academic project; production would use EncryptedSharedPreferences.
 */
class TokenStore(context: Context) {

    private val prefs: SharedPreferences =
        context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE)

    fun saveToken(token: String) {
        prefs.edit().putString(KEY_TOKEN, token).apply()
    }

    fun getToken(): String? = prefs.getString(KEY_TOKEN, null)

    fun clearToken() {
        prefs.edit().remove(KEY_TOKEN).apply()
    }

    fun saveEmail(email: String) {
        prefs.edit().putString(KEY_EMAIL, email).apply()
    }

    fun getEmail(): String = prefs.getString(KEY_EMAIL, "") ?: ""

    fun saveBaseUrl(url: String) {
        prefs.edit().putString(KEY_BASE_URL, url).apply()
    }

    fun getBaseUrl(): String =
        prefs.getString(KEY_BASE_URL, DEFAULT_BASE_URL) ?: DEFAULT_BASE_URL

    companion object {
        private const val PREF_NAME      = "ecotrace_worker"
        private const val KEY_TOKEN      = "access_token"
        private const val KEY_EMAIL      = "email"
        private const val KEY_BASE_URL   = "base_url"
        const val DEFAULT_BASE_URL       = "http://192.168.0.104:5000/"
    }
}

