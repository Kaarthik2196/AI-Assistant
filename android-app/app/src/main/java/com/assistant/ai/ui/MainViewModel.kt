package com.assistant.ai.ui

import android.app.Application
import android.util.Log
import androidx.camera.view.PreviewView
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.LifecycleOwner
import androidx.lifecycle.viewModelScope
import com.assistant.ai.camera.CameraManager
import com.assistant.ai.data.AppConfig
import com.assistant.ai.data.ChatMessage
import com.assistant.ai.data.LiveState
import com.assistant.ai.data.SupportedLanguage
import com.assistant.ai.gemini.GeminiLiveClient
import com.assistant.ai.network.BackendClient
import com.assistant.ai.speech.LanguageRegistry
import com.assistant.ai.speech.SpeechManager
import com.assistant.ai.speech.TtsManager
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

enum class AppScreen {
    CHAT,
    GEMINI_LIVE
}

class MainViewModel(application: Application) : AndroidViewModel(application) {

    private val speechManager = SpeechManager(application)
    private val ttsManager = TtsManager(application)
    val cameraManager = CameraManager(application)
    private val backendClient = BackendClient()
    private val geminiLiveClient = GeminiLiveClient()

    // Screen navigation
    private val _currentScreen = MutableStateFlow(AppScreen.CHAT)
    val currentScreen: StateFlow<AppScreen> = _currentScreen.asStateFlow()

    // Configuration & Settings
    private val _config = MutableStateFlow(AppConfig())
    val config: StateFlow<AppConfig> = _config.asStateFlow()

    // Chat state
    private val _chatMessages = MutableStateFlow<List<ChatMessage>>(
        listOf(
            ChatMessage(
                text = "Hello! I am your AI Assistant powered by Gemini. You can chat with me in English or any Indian regional language (Tamil, Hindi, Telugu, Kannada, Malayalam, Bengali, etc.), or tap **Gemini Live** for real-time camera & voice interaction!",
                isUser = false
            )
        )
    )
    val chatMessages: StateFlow<List<ChatMessage>> = _chatMessages.asStateFlow()

    private val _chatInputText = MutableStateFlow("")
    val chatInputText: StateFlow<String> = _chatInputText.asStateFlow()

    private val _isChatLoading = MutableStateFlow(false)
    val isChatLoading: StateFlow<Boolean> = _isChatLoading.asStateFlow()

    // Speech & Audio state
    val isListening = speechManager.isListening
    val rmsAudioLevel = speechManager.rmsLevel
    val partialTranscript = speechManager.partialTranscript
    val isSpeaking = ttsManager.isSpeaking

    // Camera state
    val isCameraOn = cameraManager.isCameraOn
    val isFrontCamera = cameraManager.isFrontCamera
    val isTorchOn = cameraManager.isTorchOn

    // Gemini Live state
    private val _liveState = MutableStateFlow(LiveState.IDLE)
    val liveState: StateFlow<LiveState> = _liveState.asStateFlow()

    private val _isLiveMicActive = MutableStateFlow(false)
    val isLiveMicActive: StateFlow<Boolean> = _isLiveMicActive.asStateFlow()

    private val _liveConversationTurns = MutableStateFlow<List<Pair<String, Boolean>>>(emptyList())
    val liveConversationTurns: StateFlow<List<Pair<String, Boolean>>> = _liveConversationTurns.asStateFlow()

    private val _lastLiveModelResponse = MutableStateFlow<String?>(null)
    val lastLiveModelResponse: StateFlow<String?> = _lastLiveModelResponse.asStateFlow()

    init {
        speechManager.onResultListener = { recognizedText, isFinal ->
            handleSpeechResult(recognizedText, isFinal)
        }

        speechManager.onErrorListener = { error ->
            Log.w("MainViewModel", "Speech error: $error")
            if (_currentScreen.value == AppScreen.GEMINI_LIVE && _liveState.value == LiveState.LISTENING) {
                // Return to idle in live mode if failed
                _liveState.value = LiveState.IDLE
            }
        }

        ttsManager.onSpeakingFinished = {
            if (_currentScreen.value == AppScreen.GEMINI_LIVE && _isLiveMicActive.value) {
                // Resume listening automatically after Gemini finishes speaking in Live mode
                startLiveListening()
            } else {
                _liveState.value = LiveState.IDLE
            }
        }
    }

    fun setScreen(screen: AppScreen) {
        if (_currentScreen.value == screen) return
        _currentScreen.value = screen

        if (screen == AppScreen.GEMINI_LIVE) {
            // Stop TTS and reset live state
            ttsManager.stop()
            _liveState.value = LiveState.IDLE
        } else {
            // Leaving live screen, turn off camera & live speech
            stopGeminiLiveSession()
        }
    }

    fun updateConfig(backendUrl: String? = null, apiKey: String? = null, model: String? = null, email: String? = null) {
        _config.update { prev ->
            prev.copy(
                backendUrl = backendUrl ?: prev.backendUrl,
                geminiApiKey = apiKey ?: prev.geminiApiKey,
                selectedModel = model ?: prev.selectedModel,
                userEmail = email ?: prev.userEmail
            )
        }
    }

    fun setLanguage(language: SupportedLanguage) {
        _config.update { it.copy(selectedLanguage = language.localeTag) }
    }

    fun updateChatInput(text: String) {
        _chatInputText.value = text
    }

    // ==========================================
    // CHAT ACTIONS
    // ==========================================

    fun sendChatMessage() {
        val text = _chatInputText.value.trim()
        if (text.isBlank() || _isChatLoading.value) return

        val userMessage = ChatMessage(text = text, isUser = true)
        _chatMessages.update { it + userMessage }
        _chatInputText.value = ""
        _isChatLoading.value = true

        viewModelScope.launch {
            val result = backendClient.sendChatMessage(
                backendUrl = _config.value.backendUrl,
                userEmail = _config.value.userEmail,
                message = text,
                model = _config.value.selectedModel
            )

            result.onSuccess { responseText ->
                val aiMessage = ChatMessage(
                    text = responseText,
                    isUser = false,
                    model = _config.value.selectedModel
                )
                _chatMessages.update { it + aiMessage }
            }.onFailure { exception ->
                // Direct fallback to Gemini Live Client / Direct Gemini API if backend is unreachable
                val fallback = geminiLiveClient.streamLiveTurn(
                    apiKey = _config.value.geminiApiKey,
                    modelName = _config.value.selectedModel,
                    promptText = text,
                    imageBase64 = null,
                    languageLocaleTag = _config.value.selectedLanguage
                )
                fallback.onSuccess { fallbackText ->
                    val aiMessage = ChatMessage(
                        text = fallbackText,
                        isUser = false,
                        model = "Gemini Flash Direct"
                    )
                    _chatMessages.update { it + aiMessage }
                }.onFailure {
                    val errorMessage = ChatMessage(
                        text = "⚠️ Error: ${exception.message}",
                        isUser = false
                    )
                    _chatMessages.update { it + errorMessage }
                }
            }
            _isChatLoading.value = false
        }
    }

    // ==========================================
    // SPEECH RECOGNITION (Chat + Live)
    // ==========================================

    fun toggleChatSpeechRecognition() {
        if (speechManager.isListening.value) {
            speechManager.stopListening()
        } else {
            speechManager.startListening(localeTag = _config.value.selectedLanguage, continuous = false)
        }
    }

    private fun handleSpeechResult(rawText: String, isFinal: Boolean) {
        viewModelScope.launch {
            if (_currentScreen.value == AppScreen.CHAT) {
                if (isFinal) {
                    // Transliterate Tanglish/Hinglish to native script or pure English
                    val transliterated = backendClient.transliterateSpeech(_config.value.backendUrl, rawText)
                    _chatInputText.update { prev ->
                        if (prev.isBlank()) transliterated else "$prev $transliterated"
                    }
                }
            } else if (_currentScreen.value == AppScreen.GEMINI_LIVE) {
                if (isFinal && rawText.isNotBlank()) {
                    processLiveTurn(rawText)
                }
            }
        }
    }

    // ==========================================
    // GEMINI LIVE MULTIMODAL & CONTROLS
    // ==========================================

    fun toggleLiveMic() {
        if (_isLiveMicActive.value) {
            _isLiveMicActive.value = false
            speechManager.stopListening()
            _liveState.value = LiveState.IDLE
        } else {
            _isLiveMicActive.value = true
            startLiveListening()
        }
    }

    private fun startLiveListening() {
        _liveState.value = LiveState.LISTENING
        speechManager.startListening(localeTag = _config.value.selectedLanguage, continuous = true)
    }

    fun toggleCamera(lifecycleOwner: LifecycleOwner, previewView: PreviewView) {
        if (cameraManager.isCameraOn.value) {
            cameraManager.stopCamera()
        } else {
            viewModelScope.launch {
                cameraManager.startCamera(lifecycleOwner, previewView)
            }
        }
    }

    fun toggleCameraLens(lifecycleOwner: LifecycleOwner, previewView: PreviewView) {
        cameraManager.toggleCameraLens(lifecycleOwner, previewView)
    }

    fun toggleTorch() {
        cameraManager.toggleTorch()
    }

    fun triggerLiveVisualAnalysis(userSpokenText: String = "") {
        viewModelScope.launch {
            processLiveTurn(userSpokenText)
        }
    }

    private suspend fun processLiveTurn(userText: String) {
        _liveState.value = LiveState.THINKING
        speechManager.stopListening()

        // Capture live frame if camera is turned ON
        val frameBase64 = if (cameraManager.isCameraOn.value) {
            cameraManager.captureFrameBase64()
        } else null

        // Transliterate if speech query in Indian language
        val normalizedText = if (userText.isNotBlank()) {
            backendClient.transliterateSpeech(_config.value.backendUrl, userText)
        } else userText

        // Add user turn to live history
        val displayText = if (normalizedText.isNotBlank()) normalizedText else if (frameBase64 != null) "Look at this camera view" else "..."
        _liveConversationTurns.update { it + (displayText to true) }

        val result = geminiLiveClient.streamLiveTurn(
            apiKey = _config.value.geminiApiKey,
            modelName = "gemini-2.5-flash",
            promptText = normalizedText,
            imageBase64 = frameBase64,
            languageLocaleTag = _config.value.selectedLanguage,
            conversationHistory = _liveConversationTurns.value
        )

        result.onSuccess { modelReply ->
            _lastLiveModelResponse.value = modelReply
            _liveConversationTurns.update { it + (modelReply to false) }
            _liveState.value = LiveState.SPEAKING

            // Speak the response using TTS with the appropriate language locale
            ttsManager.speak(modelReply, _config.value.selectedLanguage)
        }.onFailure { err ->
            val errorMsg = "Gemini Live Error: ${err.message}"
            _lastLiveModelResponse.value = errorMsg
            _liveConversationTurns.update { it + (errorMsg to false) }
            _liveState.value = LiveState.ERROR
            ttsManager.speak("Sorry, I encountered an error. Please try again.", _config.value.selectedLanguage)
        }
    }

    fun stopGeminiLiveSession() {
        _isLiveMicActive.value = false
        speechManager.stopListening()
        cameraManager.stopCamera()
        ttsManager.stop()
        _liveState.value = LiveState.IDLE
    }

    fun clearChat() {
        _chatMessages.value = emptyList()
    }

    fun clearLiveTurns() {
        _liveConversationTurns.value = emptyList()
        _lastLiveModelResponse.value = null
    }

    override fun onCleared() {
        super.onCleared()
        speechManager.destroy()
        ttsManager.shutdown()
        cameraManager.stopCamera()
    }
}
