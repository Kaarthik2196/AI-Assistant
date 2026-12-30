package com.assistant.ai.network

import android.util.Log
import com.google.gson.Gson
import com.google.gson.JsonObject
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import java.util.concurrent.TimeUnit

class BackendClient(private val gson: Gson = Gson()) {

    private val client = OkHttpClient.Builder()
        .connectTimeout(30, TimeUnit.SECONDS)
        .readTimeout(60, TimeUnit.SECONDS)
        .writeTimeout(60, TimeUnit.SECONDS)
        .build()

    private val jsonMediaType = "application/json; charset=utf-8".toMediaType()

    suspend fun transliterateSpeech(backendUrl: String, rawText: String): String = withContext(Dispatchers.IO) {
        if (rawText.isBlank()) return@withContext rawText
        try {
            val url = "${backendUrl.trimEnd('/')}/api/transliterate/"
            val json = JsonObject().apply {
                addProperty("text", rawText)
            }
            val request = Request.Builder()
                .url(url)
                .post(json.toString().toRequestBody(jsonMediaType))
                .build()

            client.newCall(request).execute().use { response ->
                if (response.isSuccessful) {
                    val body = response.body?.string() ?: return@withContext rawText
                    val jsonObj = gson.fromJson(body, JsonObject::class.java)
                    return@withContext jsonObj.get("native_text")?.asString ?: rawText
                }
            }
        } catch (e: Exception) {
            Log.w("BackendClient", "Transliteration call failed, using raw: ${e.message}")
        }
        return@withContext rawText
    }

    suspend fun sendChatMessage(
        backendUrl: String,
        userEmail: String,
        message: String,
        model: String = "gemini-3.5-flash"
    ): Result<String> = withContext(Dispatchers.IO) {
        try {
            val url = "${backendUrl.trimEnd('/')}/api/chat/"
            val json = JsonObject().apply {
                addProperty("message", message)
                addProperty("model", model)
                addProperty("user_email", userEmail)
            }
            val request = Request.Builder()
                .url(url)
                .post(json.toString().toRequestBody(jsonMediaType))
                .build()

            client.newCall(request).execute().use { response ->
                val body = response.body?.string() ?: ""
                if (response.isSuccessful) {
                    val jsonObj = gson.fromJson(body, JsonObject::class.java)
                    val reply = jsonObj.get("response")?.asString ?: "No response received"
                    return@withContext Result.success(reply)
                } else {
                    val errorMsg = try {
                        val jsonObj = gson.fromJson(body, JsonObject::class.java)
                        jsonObj.get("error")?.asString ?: "Server returned code ${response.code}"
                    } catch (e: Exception) {
                        "Server error ${response.code}: $body"
                    }
                    return@withContext Result.failure(Exception(errorMsg))
                }
            }
        } catch (e: Exception) {
            Log.e("BackendClient", "Chat request error", e)
            return@withContext Result.failure(e)
        }
    }

    suspend fun fetchChatHistory(backendUrl: String, userEmail: String): Result<List<JsonObject>> = withContext(Dispatchers.IO) {
        try {
            val url = "${backendUrl.trimEnd('/')}/api/chat-history/?email=${userEmail}"
            val request = Request.Builder().url(url).get().build()
            client.newCall(request).execute().use { response ->
                if (response.isSuccessful) {
                    val body = response.body?.string() ?: "{}"
                    val jsonObj = gson.fromJson(body, JsonObject::class.java)
                    val historyArray = jsonObj.getAsJsonArray("history")
                    val list = mutableListOf<JsonObject>()
                    historyArray?.forEach {
                        if (it.isJsonObject) list.add(it.asJsonObject)
                    }
                    return@withContext Result.success(list)
                }
                return@withContext Result.failure(Exception("HTTP ${response.code}"))
            }
        } catch (e: Exception) {
            return@withContext Result.failure(e)
        }
    }
}
