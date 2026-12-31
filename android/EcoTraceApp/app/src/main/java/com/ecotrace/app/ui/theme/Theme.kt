package com.ecotrace.app.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val LightColorScheme = lightColorScheme(
    primary           = Emerald600,
    onPrimary         = Color.White,
    primaryContainer  = Emerald50,
    onPrimaryContainer = Forest900,
    secondary         = Forest700,
    onSecondary       = Color.White,
    secondaryContainer = Emerald200,
    onSecondaryContainer = Forest950,
    background        = BackgroundLight,
    onBackground      = TextPrimary,
    surface           = SurfaceLight,
    onSurface         = TextPrimary,
    surfaceVariant    = SurfaceVariant,
    onSurfaceVariant  = TextSecondary,
    outline           = BorderLight,
    error             = ErrorRed,
    onError           = Color.White
)

@Composable
fun EcoTraceTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = LightColorScheme,
        typography  = Typography,
        content     = content
    )
}
