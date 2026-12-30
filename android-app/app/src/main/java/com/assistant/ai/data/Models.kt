package com.assistant.ai.data

import java.util.UUID

data class ChatMessage(
    val id: String = UUID.randomUUID().toString(),
    val text: String,
    val isUser: Boolean,
    val timestamp: Long = System.currentTimeMillis(),
    val model: String? = null,
    val isStreaming: Boolean = false,
    val attachedImageBase64: String? = null,
    val language: String? = null
)

data class SupportedLanguage(
    val id: String,
    val displayName: String,
    val nativeName: String,
    val localeTag: String,
    val ttsLocale: String
)

enum class LiveState {
    IDLE,
    LISTENING,
    THINKING,
    SPEAKING,
    ERROR
}

data class AppConfig(
    val backendUrl: String = "http://10.0.2.2:8000",
    val userEmail: String = "user@example.com",
    val geminiApiKey: String = "AIzaSyCt41vUyLZjh80b60VjLQ0iuvDRMJnMO-U",
    val selectedModel: String = "gemini-3.5-flash",
    val selectedLanguage: String = "en-IN"
)
