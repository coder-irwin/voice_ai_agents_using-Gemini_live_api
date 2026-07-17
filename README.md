# 🎙️ NovaVoice AI — Production-Grade Gemini Live API Voice Agent Platform

> Ultra-low latency, real-time conversational AI voice platform powered by Gemini Live API, FastAPI, WebSockets, and modular voice infrastructure.

---

# 🚀 Step 0 — Clone the Repository

First, clone the repository locally:

```bash
git clone https://github.com/coder-irwin/voice_ai_agents_using-Gemini_live_api.git
```

Move into the project directory:
```bash
cd voice_ai_agents_using-Gemini_live_api
```

📦 Step 1 — Create Virtual Environment

Windows
```bash
python -m venv venv

venv\Scripts\activate
```

macOS / Linux
```bash
python3 -m venv venv

source venv/bin/activate
```

---

NovaVoice is an ultra-low latency, bidirectional streaming voice assistant that integrates the **Gemini Live API** (`BidiGenerateContent` WebSocket protocol) with **Google Calendar** for automated schedule checking and meeting booking.

This repository contains the production-ready full-stack core, split into:
1. **Interactive Glassmorphic UI (Frontend):** Manages user media devices, WebRTC audio streams, continuous WebSocket piping, active barge-in (interruption), and a visual visualizer orb.
2. **Secure Python Gateway (Backend):** Protects long-term OAuth keys (`token.json`) and handles standard API calendar queries.

---

## 🗺️ Architectural Flow

Here is how NovaVoice orchestrates real-time communication between your web browser, Google's Gemini Bidirectional WebSocket service, a local API bridge, and the Google Calendar API:

```
🗣️ User (Voice/Mic) 
       │
       ▼ (16kHz PCM Mono)
🖥️ Web Browser UI (index.html on Port 8000) ───[WebSocket WSS]───► 🤖 Gemini Live API
       │                                                                │
       ▼ (Intercepts function call JSON)                                ▼ (Emits toolCall event)
🐍 Python API Server (api_server.py on Port 5000) ◄───────────────────────┘
       │
       ├──► 📅 Google Calendar (book/check via token.json)
       └──► 💾 data/meeting_history.json (Smart Meeting Summaries)
```

---

## 🗂️ Project Structure

```
voice_ai_agents_using-Gemini_live_api/
├── index.html                   # Interactive UI + main application logic
├── api_server.py                # Flask API bridge (calendar + meeting history)
├── calendar_tool.py             # Google Calendar integration
├── auth_server.py               # One-time OAuth token generator
├── requirements.txt
├── README.md
│
├── backend/
│   ├── __init__.py
│   └── meeting_history.py       # [NEW] Meeting storage & retrieval logic
│
├── data/
│   └── meeting_history.json     # [AUTO-CREATED] Local meeting store
│
└── frontend/
    ├── voicePreferences.js      # [NEW] Personality + speed state management
    ├── meetingHistory.js        # [NEW] Meeting history query helpers
    └── settings.js              # [NEW] Settings panel UI controller
```

---

## 🚀 Installation & Prerequisites

To run this application independently and hassle-free on any device (**Windows, macOS, or Linux**), follow the step-by-step setup below.

### Step 1: Install Dependencies
Open your terminal inside the project directory and run the command matching your operating system to install the required Python packages:

* **Windows:**
  ```powershell
  pip install -r requirements.txt
  ```
* **macOS / Linux:**
  ```bash
  pip3 install -r requirements.txt
  ```

> [!NOTE]
> The dependencies include `flask`, `flask-cors`, `google-api-python-client`, `google-auth-oauthlib`, and other standard helpers required to securely bridge the browser to the calendar APIs.

---

## 🔑 Google Cloud API Credentials Configuration

---

### Step 2: Configure your `.env` File
Create a file named `.env` in the root directory of your project and populate it with the following configuration variables:

```ini
GOOGLE_CLIENT_ID=your_google_oauth_client_id
GOOGLE_CLIENT_SECRET=your_google_oauth_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/callback
HOST_CALENDAR_ID=your_email@gmail.com
HOST_EMAIL=your_email@gmail.com
FRONTEND_URL=http://localhost:8000
SECRET_KEY=your_random_secret_key_for_sessions
```

---

### Step 3: Enable Google Calendar API
1. Go to the **Google Calendar API** page in the Google Cloud Console:
   👉 **[Google Calendar API Console](https://console.cloud.google.com/marketplace/product/google/calendar-json.googleapis.com)**
2. Select your Google Cloud Project.
3. Click the blue **Enable** button.
4. After enabling, click **Manage**, and select the **Credentials** tab from the left sidebar.

---

### Step 4: Create OAuth 2.0 Credentials
1. Click **`+ Create credentials`** at the top of the Credentials page, then select **`OAuth client ID`**.
2. For **Application type**, select **`Web application`**.
3. Name your application **`Calendar Integration`**.
4. Scroll down to configure the redirect paths:
   * **Authorized JavaScript origins:**
     ```text
     http://localhost:8000
     ```
   * **Authorized redirect URIs:**
     ```text
     http://localhost:8000/auth/callback
     ```
5. Click **Create** and copy your **Client ID** and **Client Secret** into your `.env` file.
6. **Enable User Access:** In the Cloud Console left sidebar, click **OAuth consent screen**. Scroll to the **Test users** section, click **Add Users**, and enter your login email address (the calendar account you want to give access to).

---

### Step 5: Generate OAuth Credentials (`token.json`)
The backend needs local calendar write authorization. We spin up a temporary authentication listener to retrieve the secure token.

Start the authentication server:

* **Windows:**
  ```powershell
  python auth_server.py
  ```
* **macOS / Linux:**
  ```bash
  python3 auth_server.py
  ```

1. Open **`http://localhost:8000`** in your browser.
2. Click **Authorize Google Calendar** and sign in using your designated Google account.
3. Once the dashboard shows success, close the page and press `Ctrl+C` in your terminal to shut down the server. 
4. A secure **`token.json`** file will now be populated in your project root!

---

## 🎙️ Running the Live Assistant

To initiate the fully autonomous real-time voice experience, start both the secure Python calendar controller and serve the UI:

### 1. Launch the Secure Calendar API Bridge (Terminal Window 1)
* **Windows:**
  ```powershell
  python api_server.py
  ```
* **macOS / Linux:**
  ```bash
  python3 api_server.py
  ```
*(Starts the bridge listening securely on port `5000`)*

### 2. Serve the UI Dashboard (Terminal Window 2)
* **Windows:**
  ```powershell
  python -m http.server 8000
  ```
* **macOS / Linux:**
  ```bash
  python3 -m http.server 8000
  ```
*(Serves your interactive interface on port `8000`)*

### 3. Connect & Converse!
1. Navigate to: **`http://localhost:8000`** in Google Chrome. *(Always access using `localhost` so the browser allows microphone media stream access over HTTP).*
2. Paste your **Gemini API Key** into the prompt and click connect.
3. Click the **🎙️** button and speak naturally:
   > *"Hi, check if my calendar is free tomorrow, and if I have time in the afternoon, please book a meeting with Rahul!"*
4. View the scrolling console logs and interactive tool cards in real-time as Gemini checks slots, determines availability, and pushes the booking to your Google Calendar!

---

## ✨ New Features

### 📋 Feature 1 — Smart Meeting Summaries

After every successful calendar booking, NovaVoice automatically:

1. **Speaks a structured confirmation** — the assistant narrates the meeting title, date, time, duration, and attendee name naturally via the existing TTS pipeline.
2. **Shows a visual summary card** in the transcript panel with formatted meeting details.
3. **Persists the meeting** to a local JSON store at `data/meeting_history.json`.

**Voice Queries Supported:**

| What you say | What NovaVoice does |
|---|---|
| *"What meetings do I have today?"* | Returns today's meetings |
| *"What meetings do I have tomorrow?"* | Returns tomorrow's meetings |
| *"What meetings do I have this week?"* | Returns the full week's schedule |
| *"Tell me my schedule"* | Returns all upcoming meetings |

**Example response:**
> *"You have three meetings this week. Tomorrow: AI Internship at 10 AM. Wednesday: Team Sync at 2 PM. Friday: Project Review at 5 PM."*

**Storage schema** (`data/meeting_history.json`):
```json
{
  "id": "uuid4",
  "title": "Project Discussion",
  "date": "2026-07-18",
  "start_time": "14:00",
  "end_time": "14:30",
  "duration": 30,
  "attendees": ["Rahul"],
  "location": "",
  "description": "",
  "created_at": "2026-07-17T16:30:00"
}
```

**Backend modules:**
- `backend/meeting_history.py` — `save_meeting()`, `get_meetings_today()`, `get_meetings_tomorrow()`, `get_meetings_this_week()`, `search_meetings()`
- `api_server.py` — `POST /api/save_meeting`, `GET /api/get_meetings?range=today|tomorrow|week|all`

---

### 🎭 Feature 2 — Multiple Voice Personalities

Choose how NovaVoice communicates with you. Access via the **⚙️ Settings** button (top-right corner).

| Personality | Behavior |
|---|---|
| 😊 **Friendly** | Warm, conversational, encouraging |
| 💼 **Professional** | Concise, formal, efficient *(default)* |
| ⚡ **Energetic** | Enthusiastic, upbeat, motivating |
| 🌿 **Calm** | Measured, soothing, reassuring |

**How it works:**
- The selected personality injects a behavior preamble into the Gemini system instruction at session start via `buildSystemPrompt()` in `frontend/voicePreferences.js`.
- Selection is persisted in **browser `localStorage`** under the key `voicePersonality`.
- Reloading the page restores the saved personality automatically.

**To use:** Open Settings → Voice Personality → select an option → start a new session.

---

### 🎚️ Feature 3 — Voice Speed Control

Adjust how fast the AI speaks. Access via the **⚙️ Settings** dropdown.

| Speed | Multiplier |
|---|---|
| 0.75× | Slower, easier to follow |
| 1× | Normal *(default)* |
| 1.25× | Slightly faster |
| 1.5× | Fast, for power users |

**How it works:**
- Uses the Web Audio API `AudioBufferSourceNode.playbackRate` property — applied to every audio chunk from Gemini.
- Has zero effect on microphone streaming or input latency — only AI playback is affected.
- Speed preference is persisted in **browser `localStorage`** under the key `voiceSpeed`.
- Reloading the page restores the saved speed automatically.

> [!NOTE]
> The Web Audio API's `playbackRate` causes a slight pitch shift at extreme values (0.75× sounds slightly lower, 1.5× slightly higher). This is a browser-level limitation inherent to standard `AudioBufferSourceNode`.

---

## 🔧 Preference Storage Reference

| Preference | `localStorage` Key | Values | Default |
|---|---|---|---|
| Voice Personality | `voicePersonality` | `friendly`, `professional`, `energetic`, `calm` | `professional` |
| Voice Speed | `voiceSpeed` | `0.75`, `1`, `1.25`, `1.5` | `1` |

Both preferences are read at page load and applied automatically. The personality takes effect on the next WebSocket session (after clicking **Connect**). Speed takes effect immediately for all new audio chunks.
