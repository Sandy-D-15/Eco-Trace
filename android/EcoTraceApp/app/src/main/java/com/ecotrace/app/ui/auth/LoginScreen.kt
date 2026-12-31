package com.ecotrace.app.ui.auth

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Email
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.Visibility
import androidx.compose.material.icons.filled.VisibilityOff
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.FocusDirection
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.ecotrace.app.ui.theme.Emerald50

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun LoginScreen(
    vm: LoginViewModel,
    onLoggedIn: () -> Unit
) {
    val state by vm.uiState.collectAsState()
    val focus  = LocalFocusManager.current
    var passwordVisible by remember { mutableStateOf(false) }
    var showAdvanced    by remember { mutableStateOf(false) }

    LaunchedEffect(state.isLoggedIn) {
        if (state.isLoggedIn) onLoggedIn()
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.primary)
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState()),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            // ---- Header ----
            Spacer(Modifier.height(72.dp))
            Text("🌱", fontSize = 56.sp)
            Spacer(Modifier.height(12.dp))
            Text(
                "EcoTrace",
                style = MaterialTheme.typography.headlineLarge,
                fontWeight = FontWeight.Bold,
                color = Color.White
            )
            Text(
                "Smart Waste Management",
                style = MaterialTheme.typography.bodyLarge,
                color = Color.White.copy(alpha = 0.85f)
            )
            Text(
                "Worker Portal",
                style = MaterialTheme.typography.labelLarge,
                color = Color.White.copy(alpha = 0.70f)
            )

            Spacer(Modifier.height(40.dp))

            // ---- Card ----
            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 24.dp),
                shape  = RoundedCornerShape(topStart = 24.dp, topEnd = 24.dp, bottomStart = 24.dp, bottomEnd = 24.dp),
                colors = CardDefaults.cardColors(containerColor = Color.White),
                elevation = CardDefaults.cardElevation(8.dp)
            ) {
                Column(
                    modifier = Modifier.padding(24.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp)
                ) {
                    Text(
                        "Sign in to your account",
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.SemiBold,
                        color = MaterialTheme.colorScheme.onSurface
                    )

                    // Error banner
                    state.error?.let { err ->
                        Surface(
                            shape  = RoundedCornerShape(8.dp),
                            color  = MaterialTheme.colorScheme.errorContainer,
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Text(
                                err,
                                modifier = Modifier.padding(12.dp),
                                color    = MaterialTheme.colorScheme.error,
                                style    = MaterialTheme.typography.bodyMedium
                            )
                        }
                    }

                    // Email
                    OutlinedTextField(
                        value         = state.email,
                        onValueChange = vm::onEmailChange,
                        label         = { Text("Worker email") },
                        leadingIcon   = { Icon(Icons.Default.Email, null) },
                        singleLine    = true,
                        keyboardOptions  = KeyboardOptions(
                            keyboardType = KeyboardType.Email,
                            imeAction    = ImeAction.Next
                        ),
                        keyboardActions  = KeyboardActions(
                            onNext = { focus.moveFocus(FocusDirection.Down) }
                        ),
                        modifier = Modifier.fillMaxWidth()
                    )

                    // Password
                    OutlinedTextField(
                        value         = state.password,
                        onValueChange = vm::onPasswordChange,
                        label         = { Text("Password") },
                        leadingIcon   = { Icon(Icons.Default.Lock, null) },
                        trailingIcon  = {
                            IconButton(onClick = { passwordVisible = !passwordVisible }) {
                                Icon(
                                    if (passwordVisible) Icons.Default.VisibilityOff else Icons.Default.Visibility,
                                    contentDescription = "Toggle password"
                                )
                            }
                        },
                        visualTransformation = if (passwordVisible) VisualTransformation.None
                                               else PasswordVisualTransformation(),
                        singleLine    = true,
                        keyboardOptions  = KeyboardOptions(
                            keyboardType = KeyboardType.Password,
                            imeAction    = ImeAction.Done
                        ),
                        keyboardActions  = KeyboardActions(onDone = { focus.clearFocus(); vm.login() }),
                        modifier = Modifier.fillMaxWidth()
                    )

                    // Sign in button
                    Button(
                        onClick  = { focus.clearFocus(); vm.login() },
                        enabled  = !state.isLoading && state.email.isNotBlank() && state.password.isNotBlank(),
                        modifier = Modifier.fillMaxWidth().height(52.dp),
                        shape    = RoundedCornerShape(12.dp)
                    ) {
                        if (state.isLoading) {
                            CircularProgressIndicator(
                                modifier    = Modifier.size(22.dp),
                                strokeWidth = 2.5.dp,
                                color       = Color.White
                            )
                        } else {
                            Text("Sign in", style = MaterialTheme.typography.labelLarge)
                        }
                    }

                    // Advanced settings toggle
                    TextButton(onClick = { showAdvanced = !showAdvanced }) {
                        Text(if (showAdvanced) "Hide advanced settings" else "Advanced settings")
                    }

                    if (showAdvanced) {
                        OutlinedTextField(
                            value         = state.baseUrl,
                            onValueChange = vm::onBaseUrlChange,
                            label         = { Text("Backend URL") },
                            supportingText = { Text("Emulator: http://10.0.2.2:5000/   Device: http://<host-ip>:5000/") },
                            singleLine    = true,
                            modifier      = Modifier.fillMaxWidth()
                        )
                    }
                }
            }

            Spacer(Modifier.height(32.dp))
            Text(
                "EcoTrace · TYCS Sem 6 · University of Mumbai",
                style = MaterialTheme.typography.labelSmall,
                color = Color.White.copy(alpha = 0.6f)
            )
            Spacer(Modifier.height(24.dp))
        }
    }
}

