package com.assistant.ai.ui.screens

import androidx.camera.view.PreviewView
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.CameraAlt
import androidx.compose.material.icons.filled.DeleteOutline
import androidx.compose.material.icons.filled.Keyboard
import androidx.compose.material.icons.filled.Language
import androidx.compose.material.icons.filled.Mic
import androidx.compose.material.icons.filled.MicOff
import androidx.compose.material.icons.filled.PhotoCamera
import androidx.compose.material.icons.filled.Videocam
import androidx.compose.material.icons.filled.VideocamOff
import androidx.compose.material.icons.filled.Visibility
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TextFieldDefaults
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.scale
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLifecycleOwner
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import com.assistant.ai.data.LiveState
import com.assistant.ai.speech.LanguageRegistry
import com.assistant.ai.ui.AppScreen
import com.assistant.ai.ui.MainViewModel
import com.assistant.ai.ui.components.CameraOverlay
import com.assistant.ai.ui.components.LiveOrb
import com.assistant.ai.ui.theme.AccentAmber
import com.assistant.ai.ui.theme.AccentCyan
import com.assistant.ai.ui.theme.AccentGreen
import com.assistant.ai.ui.theme.AccentRed
import com.assistant.ai.ui.theme.BgCard
import com.assistant.ai.ui.theme.BgDark
import com.assistant.ai.ui.theme.BorderGlass
import com.assistant.ai.ui.theme.BubbleAi
import com.assistant.ai.ui.theme.BubbleUser
import com.assistant.ai.ui.theme.PrimaryPurple
import com.assistant.ai.ui.theme.TextMuted
import com.assistant.ai.ui.theme.TextPrimary
import com.assistant.ai.ui.theme.TextSecondary

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun GeminiLiveScreen(
    viewModel: MainViewModel,
    modifier: Modifier = Modifier
) {
    val context = LocalContext.current
    val lifecycleOwner = LocalLifecycleOwner.current

    val liveState by viewModel.liveState.collectAsState()
    val isLiveMicActive by viewModel.isLiveMicActive.collectAsState()
    val isCameraOn by viewModel.isCameraOn.collectAsState()
    val isTorchOn by viewModel.isTorchOn.collectAsState()
    val audioLevel by viewModel.rmsAudioLevel.collectAsState()
    val partialTranscript by viewModel.partialTranscript.collectAsState()
    val conversationTurns by viewModel.liveConversationTurns.collectAsState()
    val config by viewModel.config.collectAsState()

    var showLanguageMenu by remember { mutableStateOf(false) }
    var showTextInputDialog by remember { mutableStateOf(false) }
    var manualInputText by remember { mutableStateOf("") }

    val listState = rememberLazyListState()

    val currentLang = LanguageRegistry.getLanguageByTag(config.selectedLanguage)

    // Auto-scroll conversation
    LaunchedEffect(conversationTurns.size) {
        if (conversationTurns.isNotEmpty()) {
            listState.animateScrollToItem(conversationTurns.size - 1)
        }
    }

    val previewView = remember {
        PreviewView(context).apply {
            scaleType = PreviewView.ScaleType.FILL_CENTER
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Box(
                            modifier = Modifier
                                .size(10.dp)
                                .background(
                                    when (liveState) {
                                        LiveState.LISTENING -> AccentGreen
                                        LiveState.THINKING -> AccentAmber
                                        LiveState.SPEAKING -> AccentCyan
                                        LiveState.ERROR -> AccentRed
                                        else -> TextMuted
                                    },
                                    CircleShape
                                )
                        )
                        Text(
                            text = "Gemini Live",
                            fontSize = 18.sp,
                            fontWeight = FontWeight.Bold,
                            color = TextPrimary
                        )
                    }
                },
                navigationIcon = {
                    IconButton(onClick = { viewModel.setScreen(AppScreen.CHAT) }) {
                        Icon(
                            imageVector = Icons.AutoMirrored.Filled.ArrowBack,
                            contentDescription = "Back to Chat",
                            tint = TextPrimary
                        )
                    }
                },
                actions = {
                    // Language Selector Button
                    Box {
                        Row(
                            modifier = Modifier
                                .clip(RoundedCornerShape(20.dp))
                                .background(BgCard)
                                .border(1.dp, BorderGlass, RoundedCornerShape(20.dp))
                                .clickable { showLanguageMenu = true }
                                .padding(horizontal = 10.dp, vertical = 6.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(4.dp)
                        ) {
                            Icon(
                                imageVector = Icons.Default.Language,
                                contentDescription = "Language",
                                tint = AccentCyan,
                                modifier = Modifier.size(16.dp)
                            )
                            Text(
                                text = currentLang.nativeName,
                                fontSize = 12.sp,
                                color = TextPrimary,
                                fontWeight = FontWeight.Medium
                            )
                        }

                        DropdownMenu(
                            expanded = showLanguageMenu,
                            onDismissRequest = { showLanguageMenu = false },
                            modifier = Modifier.background(BgCard)
                        ) {
                            LanguageRegistry.languages.forEach { lang ->
                                DropdownMenuItem(
                                    text = {
                                        Row(
                                            modifier = Modifier.fillMaxWidth(),
                                            horizontalArrangement = Arrangement.SpaceBetween
                                        ) {
                                            Text(
                                                text = "${lang.displayName} (${lang.nativeName})",
                                                color = if (lang.localeTag == config.selectedLanguage) AccentCyan else TextPrimary,
                                                fontSize = 13.sp
                                            )
                                        }
                                    },
                                    onClick = {
                                        viewModel.setLanguage(lang)
                                        showLanguageMenu = false
                                    }
                                )
                            }
                        }
                    }

                    IconButton(onClick = { viewModel.clearLiveTurns() }) {
                        Icon(
                            imageVector = Icons.Default.DeleteOutline,
                            contentDescription = "Clear History",
                            tint = TextSecondary
                        )
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = BgDark
                )
            )
        },
        containerColor = BgDark
    ) { paddingValues ->
        Column(
            modifier = modifier
                .fillMaxSize()
                .padding(paddingValues)
                .padding(horizontal = 16.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            // Live Camera Preview Area (Visible when Camera is ON)
            if (isCameraOn) {
                CameraOverlay(
                    isCameraOn = isCameraOn,
                    cameraManager = viewModel.cameraManager,
                    isTorchOn = isTorchOn,
                    onToggleLens = { viewModel.toggleCameraLens(lifecycleOwner, previewView) },
                    onToggleTorch = { viewModel.toggleTorch() },
                    modifier = Modifier.padding(bottom = 12.dp)
                )
            }

            // Live State Indicator & Language pill
            Row(
                modifier = Modifier
                    .clip(RoundedCornerShape(16.dp))
                    .background(BgCard)
                    .border(1.dp, BorderGlass, RoundedCornerShape(16.dp))
                    .padding(horizontal = 12.dp, vertical = 6.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                Text(
                    text = when (liveState) {
                        LiveState.LISTENING -> "🎧 Listening in ${currentLang.nativeName}..."
                        LiveState.THINKING -> "🧠 Gemini is thinking..."
                        LiveState.SPEAKING -> "🔊 Speaking in ${currentLang.nativeName}..."
                        LiveState.ERROR -> "⚠️ Error in live turn"
                        else -> if (isLiveMicActive) "Ready. Speak now..." else "Mic is paused. Turn ON to speak."
                    },
                    fontSize = 12.sp,
                    color = when (liveState) {
                        LiveState.LISTENING -> AccentGreen
                        LiveState.THINKING -> AccentAmber
                        LiveState.SPEAKING -> AccentCyan
                        else -> TextSecondary
                    },
                    fontWeight = FontWeight.Medium
                )
            }

            Spacer(modifier = Modifier.height(10.dp))

            // Center Dynamic Glowing Orb Visualizer
            Box(
                modifier = Modifier
                    .weight(1f)
                    .fillMaxWidth(),
                contentAlignment = Alignment.Center
            ) {
                LiveOrb(
                    liveState = liveState,
                    audioLevel = audioLevel,
                    sizeDp = if (isCameraOn) 160.dp else 220.dp
                )

                // Conversation History Overlay (Scrollable)
                if (conversationTurns.isNotEmpty()) {
                    LazyColumn(
                        state = listState,
                        modifier = Modifier
                            .fillMaxSize()
                            .padding(top = 180.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        items(conversationTurns) { (text, isUser) ->
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = if (isUser) Arrangement.End else Arrangement.Start
                            ) {
                                Box(
                                    modifier = Modifier
                                        .clip(RoundedCornerShape(14.dp))
                                        .background(if (isUser) BubbleUser.copy(alpha = 0.85f) else BubbleAi.copy(alpha = 0.9f))
                                        .border(1.dp, BorderGlass, RoundedCornerShape(14.dp))
                                        .padding(horizontal = 12.dp, vertical = 8.dp)
                                ) {
                                    Text(
                                        text = text,
                                        color = TextPrimary,
                                        fontSize = 13.sp,
                                        lineHeight = 18.sp
                                    )
                                }
                            }
                        }
                    }
                }
            }

            // Real-time Partial Speech Transcript banner
            if (partialTranscript.isNotBlank()) {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 6.dp)
                        .clip(RoundedCornerShape(12.dp))
                        .background(BgCard.copy(alpha = 0.9f))
                        .padding(horizontal = 12.dp, vertical = 6.dp)
                ) {
                    Text(
                        text = "🗣️ \"$partialTranscript\"",
                        color = AccentCyan,
                        fontSize = 13.sp,
                        textAlign = TextAlign.Center,
                        modifier = Modifier.fillMaxWidth()
                    )
                }
            }

            Spacer(modifier = Modifier.height(12.dp))

            // ==========================================
            // BOTTOM CONTROLS BAR: Camera & Mic switches
            // ==========================================
            Surface(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(bottom = 20.dp)
                    .clip(RoundedCornerShape(28.dp))
                    .border(1.dp, BorderGlass, RoundedCornerShape(28.dp)),
                color = BgCard
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 12.dp),
                    horizontalArrangement = Arrangement.SpaceEvenly,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    // CAMERA TOGGLE BUTTON
                    Column(
                        horizontalAlignment = Alignment.CenterHorizontally,
                        modifier = Modifier.clickable {
                            viewModel.toggleCamera(lifecycleOwner, previewView)
                        }
                    ) {
                        Box(
                            modifier = Modifier
                                .size(54.dp)
                                .background(
                                    if (isCameraOn) AccentCyan.copy(alpha = 0.2f) else BgDark,
                                    CircleShape
                                )
                                .border(
                                    2.dp,
                                    if (isCameraOn) AccentCyan else BorderGlass,
                                    CircleShape
                                ),
                            contentAlignment = Alignment.Center
                        ) {
                            Icon(
                                imageVector = if (isCameraOn) Icons.Default.Videocam else Icons.Default.VideocamOff,
                                contentDescription = "Toggle Camera",
                                tint = if (isCameraOn) AccentCyan else TextSecondary,
                                modifier = Modifier.size(26.dp)
                            )
                        }
                        Spacer(modifier = Modifier.height(4.dp))
                        Text(
                            text = if (isCameraOn) "Camera ON" else "Camera OFF",
                            fontSize = 11.sp,
                            color = if (isCameraOn) AccentCyan else TextSecondary,
                            fontWeight = FontWeight.Medium
                        )
                    }

                    // MAIN MIC TOGGLE BUTTON (Turn ON / OFF Mic)
                    val infiniteTransition = rememberInfiniteTransition(label = "mic_pulse")
                    val pulseScale by infiniteTransition.animateFloat(
                        initialValue = 1f,
                        targetValue = if (isLiveMicActive) 1.15f else 1f,
                        animationSpec = infiniteRepeatable(
                            animation = tween(durationMillis = 900, easing = FastOutSlowInEasing),
                            repeatMode = RepeatMode.Reverse
                        ),
                        label = "mic_pulse"
                    )

                    Column(
                        horizontalAlignment = Alignment.CenterHorizontally,
                        modifier = Modifier.clickable {
                            viewModel.toggleLiveMic()
                        }
                    ) {
                        Box(
                            modifier = Modifier
                                .size(68.dp)
                                .scale(if (isLiveMicActive) pulseScale else 1f)
                                .background(
                                    brush = Brush.radialGradient(
                                        colors = if (isLiveMicActive) {
                                            listOf(PrimaryPurple, AccentCyan)
                                        } else {
                                            listOf(BgDark, BgCard)
                                        }
                                    ),
                                    shape = CircleShape
                                )
                                .border(
                                    2.dp,
                                    if (isLiveMicActive) AccentCyan else BorderGlass,
                                    CircleShape
                                ),
                            contentAlignment = Alignment.Center
                        ) {
                            Icon(
                                imageVector = if (isLiveMicActive) Icons.Default.Mic else Icons.Default.MicOff,
                                contentDescription = "Toggle Mic",
                                tint = if (isLiveMicActive) Color.White else TextSecondary,
                                modifier = Modifier.size(32.dp)
                            )
                        }
                        Spacer(modifier = Modifier.height(4.dp))
                        Text(
                            text = if (isLiveMicActive) "Mic ON" else "Mic OFF",
                            fontSize = 12.sp,
                            color = if (isLiveMicActive) AccentCyan else TextSecondary,
                            fontWeight = FontWeight.Bold
                        )
                    }

                    // CAMERA SNAPSHOT / VISUAL QUERY BUTTON
                    if (isCameraOn) {
                        Column(
                            horizontalAlignment = Alignment.CenterHorizontally,
                            modifier = Modifier.clickable {
                                viewModel.triggerLiveVisualAnalysis("Look at what the camera sees right now.")
                            }
                        ) {
                            Box(
                                modifier = Modifier
                                    .size(54.dp)
                                    .background(AccentGreen.copy(alpha = 0.15f), CircleShape)
                                    .border(1.dp, AccentGreen.copy(alpha = 0.5f), CircleShape),
                                contentAlignment = Alignment.Center
                            ) {
                                Icon(
                                    imageVector = Icons.Default.Visibility,
                                    contentDescription = "Ask Visual",
                                    tint = AccentGreen,
                                    modifier = Modifier.size(24.dp)
                                )
                            }
                            Spacer(modifier = Modifier.height(4.dp))
                            Text(
                                text = "Analyze Frame",
                                fontSize = 11.sp,
                                color = AccentGreen,
                                fontWeight = FontWeight.Medium
                            )
                        }
                    } else {
                        // KEYBOARD QUERY FALLBACK
                        Column(
                            horizontalAlignment = Alignment.CenterHorizontally,
                            modifier = Modifier.clickable {
                                showTextInputDialog = true
                            }
                        ) {
                            Box(
                                modifier = Modifier
                                    .size(54.dp)
                                    .background(BgDark, CircleShape)
                                    .border(1.dp, BorderGlass, CircleShape),
                                contentAlignment = Alignment.Center
                            ) {
                                Icon(
                                    imageVector = Icons.Default.Keyboard,
                                    contentDescription = "Type Query",
                                    tint = TextSecondary,
                                    modifier = Modifier.size(24.dp)
                                )
                            }
                            Spacer(modifier = Modifier.height(4.dp))
                            Text(
                                text = "Type",
                                fontSize = 11.sp,
                                color = TextSecondary,
                                fontWeight = FontWeight.Medium
                            )
                        }
                    }
                }
            }
        }
    }

    // Keyboard Input Dialog in Live Mode
    if (showTextInputDialog) {
        AlertDialog(
            onDismissRequest = { showTextInputDialog = false },
            title = { Text(text = "Send query to Gemini Live", color = TextPrimary) },
            text = {
                OutlinedTextField(
                    value = manualInputText,
                    onValueChange = { manualInputText = it },
                    placeholder = { Text("Ask anything in ${currentLang.displayName}...", color = TextMuted) },
                    colors = TextFieldDefaults.colors(
                        focusedContainerColor = BgDark,
                        unfocusedContainerColor = BgDark,
                        focusedTextColor = TextPrimary,
                        unfocusedTextColor = TextPrimary
                    ),
                    modifier = Modifier.fillMaxWidth()
                )
            },
            confirmButton = {
                Button(
                    onClick = {
                        if (manualInputText.isNotBlank()) {
                            viewModel.triggerLiveVisualAnalysis(manualInputText)
                            manualInputText = ""
                            showTextInputDialog = false
                        }
                    },
                    colors = ButtonDefaults.buttonColors(containerColor = PrimaryPurple)
                ) {
                    Text("Send", color = TextPrimary)
                }
            },
            dismissButton = {
                TextButton(onClick = { showTextInputDialog = false }) {
                    Text("Cancel", color = TextSecondary)
                }
            },
            containerColor = BgCard
        )
    }
}
