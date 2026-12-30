package com.assistant.ai.gemini

import android.util.Log
import com.assistant.ai.speech.LanguageRegistry
import com.google.gson.Gson
import com.google.gson.JsonArray
import com.google.gson.JsonObject
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import java.util.concurrent.TimeUnit

class GeminiLiveClient(private val gson: Gson = Gson()) {

    private val client = OkHttpClient.Builder()
        .connectTimeout(20, TimeUnit.SECONDS)
        .readTimeout(45, TimeUnit.SECONDS)
        .writeTimeout(30, TimeUnit.SECONDS)
        .build()

    private val jsonMediaType = "application/json; charset=utf-8".toMediaType()

    suspend fun streamLiveTurn(
        apiKey: String,
        modelName: String = "gemini-2.5-flash",
        promptText: String,
        imageBase64: String? = null,
        languageLocaleTag: String = "en-IN",
        conversationHistory: List<Pair<String, Boolean>> = emptyList() // text, isUser
    ): Result<String> = withContext(Dispatchers.IO) {
        try {
            val selectedLang = LanguageRegistry.getLanguageByTag(languageLocaleTag)
            val cleanModel = when {
                modelName.contains("2.5") -> "gemini-2.5-flash"
                modelName.contains("lite") -> "gemini-2.5-flash"
                else -> "gemini-2.5-flash"
            }

            val url = "https://generativelanguage.googleapis.com/v1beta/models/$cleanModel:generateContent?key=$apiKey"

            val systemInstruction = JsonObject().apply {
                val parts = JsonArray().apply {
                    val partObj = JsonObject().apply {
                        addProperty(
                            "text",
                            "You are the Gemini Live Multimodal Assistant for Android. " +
                            "You are currently interacting with the user in ${selectedLang.displayName} (${selectedLang.nativeName}). " +
                            "The user is speaking or interacting in ${selectedLang.displayName}. " +
                            "Respond naturally, concisely, and conversationally in ${selectedLang.displayName} (or English if the user asks in English). " +
                            "If the user shares camera images, analyze what you see in the image and provide helpful, direct visual context and answers."
                        )
                    }
                    add(partObj)
                }
                add("parts", parts)
            }

            val contentsArray = JsonArray()

            // Append last few turns of conversation history for continuous context
            val recentHistory = conversationHistory.takeLast(6)
            for ((histText, isUser) in recentHistory) {
                val turn = JsonObject().apply {
                    addProperty("role", if (isUser) "user" else "model")
                    val parts = JsonArray().apply {
                        val p = JsonObject().apply { addProperty("text", histText) }
                        add(p)
                    }
                    add("parts", parts)
                }
                contentsArray.add(turn)
            }

            // Current Turn
            val currentTurn = JsonObject().apply {
                addProperty("role", "user")
                val parts = JsonArray()

                // Add image if camera is ON and frame is provided
                if (!imageBase64.isNullOrBlank()) {
                    val inlineData = JsonObject().apply {
                        addProperty("mime_type", "image/jpeg")
                        addProperty("data", imageBase64)
                    }
                    val imagePart = JsonObject().apply {
                        add("inline_data", inlineData)
                    }
                    parts.add(imagePart)
                }

                // Add speech/text query
                val queryText = if (promptText.isNotBlank()) {
                    promptText
                } else if (!imageBase64.isNullOrBlank()) {
                    "Look at this live camera feed and tell me what you see in ${selectedLang.displayName}."
                } else {
                    "Hello Gemini Live!"
                }

                val textPart = JsonObject().apply {
                    addProperty("text", queryText)
                }
                parts.add(textPart)

                add("parts", parts)
            }
            contentsArray.add(currentTurn)

            val payload = JsonObject().apply {
                add("system_instruction", systemInstruction)
                add("contents", contentsArray)
                val genConfig = JsonObject().apply {
                    addProperty("temperature", 0.7)
                    addProperty("maxOutputTokens", 1024)
                }
                add("generationConfig", genConfig)
            }

            val request = Request.Builder()
                .url(url)
                .post(payload.toString().toRequestBody(jsonMediaType))
                .build()

            client.newCall(request).execute().use { response ->
                val body = response.body?.string() ?: ""
                if (response.isSuccessful) {
                    val jsonObj = gson.fromJson(body, JsonObject::class.java)
                    val candidates = jsonObj.getAsJsonArray("candidates")
                    if (candidates != null && candidates.size() > 0) {
                        val candidate = candidates[0].asJsonObject
                        val content = candidate.getAsJsonObject("content")
                        val parts = content?.getAsJsonArray("parts")
                        val text = parts?.get(0)?.asJsonObject?.get("text")?.asString ?: "I heard you, but received no text."
                        return@withContext Result.success(text)
                    }
                    return@withContext Result.success("No response generated.")
                } else {
                    Log.e("GeminiLiveClient", "API Error: ${response.code} $body")
                    val errorMsg = try {
                        val jsonObj = gson.fromJson(body, JsonObject::class.java)
                        jsonObj.getAsJsonObject("error")?.get("message")?.asString ?: "Gemini API error: ${response.code}"
                    } catch (e: Exception) {
                        "HTTP ${response.code}: $body"
                    }
                    return@withContext Result.failure(Exception(errorMsg))
                }
            }
        } catch (e: Exception) {
            Log.e("GeminiLiveClient", "Live session error", e)
            return@withContext Result.failure(e)
        }
    }
}
