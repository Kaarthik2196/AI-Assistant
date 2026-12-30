package com.assistant.ai.speech

import com.assistant.ai.data.SupportedLanguage

object LanguageRegistry {
    val languages = listOf(
        SupportedLanguage(
            id = "en-IN",
            displayName = "English (India)",
            nativeName = "English",
            localeTag = "en-IN",
            ttsLocale = "en-IN"
        ),
        SupportedLanguage(
            id = "en-US",
            displayName = "English (US)",
            nativeName = "English",
            localeTag = "en-US",
            ttsLocale = "en-US"
        ),
        SupportedLanguage(
            id = "ta-IN",
            displayName = "Tamil",
            nativeName = "தமிழ்",
            localeTag = "ta-IN",
            ttsLocale = "ta-IN"
        ),
        SupportedLanguage(
            id = "hi-IN",
            displayName = "Hindi",
            nativeName = "हिन्दी",
            localeTag = "hi-IN",
            ttsLocale = "hi-IN"
        ),
        SupportedLanguage(
            id = "te-IN",
            displayName = "Telugu",
            nativeName = "తెలుగు",
            localeTag = "te-IN",
            ttsLocale = "te-IN"
        ),
        SupportedLanguage(
            id = "kn-IN",
            displayName = "Kannada",
            nativeName = "ಕನ್ನಡ",
            localeTag = "kn-IN",
            ttsLocale = "kn-IN"
        ),
        SupportedLanguage(
            id = "ml-IN",
            displayName = "Malayalam",
            nativeName = "മലയാളം",
            localeTag = "ml-IN",
            ttsLocale = "ml-IN"
        ),
        SupportedLanguage(
            id = "bn-IN",
            displayName = "Bengali",
            nativeName = "বাংলা",
            localeTag = "bn-IN",
            ttsLocale = "bn-IN"
        ),
        SupportedLanguage(
            id = "mr-IN",
            displayName = "Marathi",
            nativeName = "मराठी",
            localeTag = "mr-IN",
            ttsLocale = "mr-IN"
        ),
        SupportedLanguage(
            id = "gu-IN",
            displayName = "Gujarati",
            nativeName = "ગુજરાતી",
            localeTag = "gu-IN",
            ttsLocale = "gu-IN"
        ),
        SupportedLanguage(
            id = "pa-IN",
            displayName = "Punjabi",
            nativeName = "ਪੰਜਾਬੀ",
            localeTag = "pa-IN",
            ttsLocale = "pa-IN"
        ),
        SupportedLanguage(
            id = "ur-IN",
            displayName = "Urdu",
            nativeName = "اردو",
            localeTag = "ur-IN",
            ttsLocale = "ur-IN"
        )
    )

    fun getLanguageByTag(tag: String): SupportedLanguage {
        return languages.find { it.localeTag.equals(tag, ignoreCase = true) || it.id.equals(tag, ignoreCase = true) }
            ?: languages.first()
    }
}
