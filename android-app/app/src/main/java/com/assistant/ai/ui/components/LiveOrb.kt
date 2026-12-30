package com.assistant.ai.ui.components

import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.assistant.ai.data.LiveState
import com.assistant.ai.ui.theme.AccentCyan
import com.assistant.ai.ui.theme.GlowOrbColor1
import com.assistant.ai.ui.theme.GlowOrbColor3
import com.assistant.ai.ui.theme.PrimaryPurple
import kotlin.math.cos
import kotlin.math.sin

@Composable
fun LiveOrb(
    modifier: Modifier = Modifier,
    liveState: LiveState = LiveState.IDLE,
    audioLevel: Float = 0f,
    sizeDp: Dp = 220.dp
) {
    val infiniteTransition = rememberInfiniteTransition(label = "orb_pulse")

    val basePulse by infiniteTransition.animateFloat(
        initialValue = 0.85f,
        targetValue = 1.15f,
        animationSpec = infiniteRepeatable(
            animation = tween(durationMillis = 2400, easing = FastOutSlowInEasing),
            repeatMode = RepeatMode.Reverse
        ),
        label = "base_pulse"
    )

    val rotationAngle by infiniteTransition.animateFloat(
        initialValue = 0f,
        targetValue = 360f,
        animationSpec = infiniteRepeatable(
            animation = tween(durationMillis = 8000, easing = LinearEasing),
            repeatMode = RepeatMode.Restart
        ),
        label = "rotation"
    )

    val waveScale by infiniteTransition.animateFloat(
        initialValue = 1f,
        targetValue = 1.4f,
        animationSpec = infiniteRepeatable(
            animation = tween(durationMillis = 1800, easing = LinearEasing),
            repeatMode = RepeatMode.Restart
        ),
        label = "wave_scale"
    )

    Box(
        modifier = modifier.size(sizeDp),
        contentAlignment = Alignment.Center
    ) {
        Canvas(modifier = Modifier.matchParentSize()) {
            val center = Offset(size.width / 2f, size.height / 2f)
            val baseRadius = (size.minDimension / 2.8f)

            // Audio reactive scale
            val audioBoost = (audioLevel * 0.45f).coerceIn(0f, 0.6f)
            val currentRadius = baseRadius * (basePulse + audioBoost)

            // Outer reactive wave rings when active
            if (liveState == LiveState.LISTENING || liveState == LiveState.SPEAKING) {
                drawCircle(
                    color = AccentCyan.copy(alpha = (0.25f * (1f - (waveScale - 1f) / 0.4f)).coerceIn(0f, 0.3f)),
                    radius = currentRadius * waveScale,
                    center = center
                )
                drawCircle(
                    color = PrimaryPurple.copy(alpha = (0.35f * (1f - (waveScale - 1f) / 0.4f)).coerceIn(0f, 0.4f)),
                    radius = currentRadius * (waveScale * 0.85f),
                    center = center
                )
            }

            // Glow Aura Gradient
            val auraBrush = Brush.radialGradient(
                colors = listOf(
                    when (liveState) {
                        LiveState.LISTENING -> AccentCyan.copy(alpha = 0.6f)
                        LiveState.SPEAKING -> GlowOrbColor3.copy(alpha = 0.65f)
                        LiveState.THINKING -> GlowOrbColor1.copy(alpha = 0.7f)
                        else -> PrimaryPurple.copy(alpha = 0.4f)
                    },
                    Color.Transparent
                ),
                center = center,
                radius = currentRadius * 1.5f
            )
            drawCircle(
                brush = auraBrush,
                radius = currentRadius * 1.5f,
                center = center
            )

            // Dynamic Orb Core
            val rad = Math.toRadians(rotationAngle.toDouble())
            val offset1 = Offset(
                x = center.x + (cos(rad) * currentRadius * 0.35f).toFloat(),
                y = center.y + (sin(rad) * currentRadius * 0.35f).toFloat()
            )
            val offset2 = Offset(
                x = center.x - (cos(rad) * currentRadius * 0.35f).toFloat(),
                y = center.y - (sin(rad) * currentRadius * 0.35f).toFloat()
            )

            val coreBrush = Brush.linearGradient(
                colors = when (liveState) {
                    LiveState.SPEAKING -> listOf(GlowOrbColor3, PrimaryPurple, AccentCyan)
                    LiveState.LISTENING -> listOf(AccentCyan, PrimaryPurple, GlowOrbColor1)
                    LiveState.THINKING -> listOf(PrimaryPurple, GlowOrbColor3, GlowOrbColor1)
                    else -> listOf(PrimaryPurple, AccentCyan, GlowOrbColor1)
                },
                start = offset1,
                end = offset2
            )

            drawCircle(
                brush = coreBrush,
                radius = currentRadius,
                center = center
            )

            // Inner Highlight Reflection
            val highlightBrush = Brush.radialGradient(
                colors = listOf(
                    Color.White.copy(alpha = 0.55f),
                    Color.Transparent
                ),
                center = Offset(center.x - currentRadius * 0.3f, center.y - currentRadius * 0.3f),
                radius = currentRadius * 0.6f
            )
            drawCircle(
                brush = highlightBrush,
                radius = currentRadius * 0.6f,
                center = Offset(center.x - currentRadius * 0.2f, center.y - currentRadius * 0.2f)
            )
        }
    }
}
