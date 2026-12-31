package com.ecotrace.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import com.ecotrace.app.navigation.EcoTraceNavGraph
import com.ecotrace.app.ui.theme.EcoTraceTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            EcoTraceTheme {
                EcoTraceNavGraph()
            }
        }
    }
}
