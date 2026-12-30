# 🤖 AI Assistant Live - Android Application

A high-performance native Android application built with **Kotlin**, **Jetpack Compose (Material3)**, **CameraX**, and **Gemini Live Multimodal API**, designed to work seamlessly alongside the AI Assistant web application.

---

## 🌟 Key Features

### 1. 🎙️ Gemini Live Multimodal Experience
- **Fluid Glowing Live Orb Visualizer**: Canvas-rendered audio-reactive particle waves that respond in real-time to speech amplitude and AI states (*Listening, Thinking, Speaking*).
- **Camera ON / OFF Switch**: Instant camera toggle powered by CameraX. Stream live visual context to Gemini for multimodal image and scene reasoning. Includes lens switching (front/back) and torch controls.
- **Mic ON / OFF Switch**: Instant microphone mute/unmute toggle with continuous conversational turn-taking.
- **Visual Analysis Button**: Tap to analyze what the camera currently sees in real-time.

### 2. 🇮🇳 Indian Regional Languages & English Speech Recognition
- **Full Regional Language Support**:
  - 🇮🇳 **Tamil** (`ta-IN` / தமிழ்)
  - 🇮🇳 **Hindi** (`hi-IN` / हिन्दी)
  - 🇮🇳 **Telugu** (`te-IN` / తెలుగు)
  - 🇮🇳 **Kannada** (`kn-IN` / ಕನ್ನಡ)
  - 🇮🇳 **Malayalam** (`ml-IN` / മലയാളം)
  - 🇮🇳 **Bengali** (`bn-IN` / বাংলা)
  - 🇮🇳 **Marathi** (`mr-IN` / मराठी)
  - 🇮🇳 **Gujarati** (`gu-IN` / ગુજરાતી)
  - 🇮🇳 **Punjabi** (`pa-IN` / ਪੰਜਾਬੀ)
  - 🇮🇳 **Urdu** (`ur-IN` / اردو)
  - 🇮🇳 **English (India)** (`en-IN`) & **English (US)** (`en-US`)
- **Backend Transliteration Bridge**: Integrates with Django `/api/transliterate/` to convert Romanized/mixed transcripts (Tanglish, Hinglish, Telugish, etc.) into clean native scripts.
- **Dual Surface Availability**: Available in both **Chat Mode** (voice input) and **Gemini Live Mode** (conversational voice interaction).

### 3. 💬 Core Chat Assistant
- Full compatibility with the web app backend (`/api/chat/`, `/api/chat-history/`, etc.).
- Multi-model selection: `gemini-3.5-flash`, `gemini-3.5-flash-lite`, `gemini-2.5-flash`, and `auto`.
- Dark neon glassmorphic cyberpunk theme matching the web application.
- Configurable backend server URL (`http://10.0.2.2:8000` for Android emulator or LAN IP for physical device).

---

## 🏗️ Project Architecture

```
android-app/
├── app/
│   ├── src/main/
│   │   ├── AndroidManifest.xml
│   │   ├── java/com/assistant/ai/
│   │   │   ├── MainActivity.kt               # Entry point & runtime permissions
│   │   │   ├── camera/
│   │   │   │   └── CameraManager.kt          # CameraX frame capture & lifecycle
│   │   │   ├── data/
│   │   │   │   └── Models.kt                 # Chat, Language & Live state models
│   │   │   ├── gemini/
│   │   │   │   └── GeminiLiveClient.kt       # Direct Gemini Live multimodal API
│   │   │   ├── network/
│   │   │   │   └── BackendClient.kt          # Django backend REST client
│   │   │   ├── speech/
│   │   │   │   ├── LanguageRegistry.kt       # Indian regional language registry
│   │   │   │   ├── SpeechManager.kt          # Android SpeechRecognizer engine
│   │   │   │   └── TtsManager.kt             # Multilingual Text-to-Speech engine
│   │   │   └── ui/
│   │   │       ├── MainViewModel.kt          # Central state & coroutine orchestrator
│   │   │       ├── components/
│   │   │       │   ├── CameraOverlay.kt      # Floating CameraX preview & HUD
│   │   │       │   └── LiveOrb.kt            # Glowing fluid audio visualizer
│   │   │       ├── screens/
│   │   │       │   ├── ChatScreen.kt         # Message list & voice input UI
│   │   │       │   └── GeminiLiveScreen.kt   # Multimodal Live UI with Camera/Mic toggles
│   │   │       └── theme/
│   │   │           ├── Color.kt
│   │   │           ├── Theme.kt
│   │   │           └── Type.kt
│   │   └── res/                              # Adaptive icons, styles, strings
│   └── build.gradle.kts
├── build.gradle.kts
├── settings.gradle.kts
└── gradle.properties
```

---

## 🚀 How to Run

### Option 1: Open in Android Studio
1. Open Android Studio.
2. Select **Open** and choose the `android-app` folder.
3. Click **Sync Project with Gradle Files**.
4. Select a connected device or emulator (e.g. `Pixel_XL_API_30`) and press **Run (Shift + F10)**.

### Option 2: Build with Command Line
```powershell
cd android-app
# Assemble Debug APK
gradle assembleDebug
```
The output APK will be located at `app/build/outputs/apk/debug/app-debug.apk`.
Install to connected device/emulator:
```powershell
adb install -r app/build/outputs/apk/debug/app-debug.apk
```
