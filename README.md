# 🎙️ NovaVoice AI — Production-Grade Gemini Live API Voice Agent Platform (Enhanced)

> This repository is an enhanced fork of the original NovaVoice AI project with additional features including multilingual (Hindi/Hinglish) support, meeting update and deletion, email notifications, and bug fixes.

> Ultra-low latency, real-time conversational AI voice platform powered by Gemini Live API, FastAPI, WebSockets, and modular voice infrastructure. 

# ✨ Enhancements Added in This Fork

This fork extends the original NovaVoice AI project with several new features and bug fixes to improve usability and functionality.

## ✅ Bug Fixes

### Fixed Meeting Title Issue
- Resolved an issue where every meeting created through the voice assistant was saved with the default title **"Nova Voice Demo"**, regardless of the title spoken by the user.
- Meetings are now created using the actual title provided during the conversation.

---

## 🚀 New Features

### 🌐 Multilingual Voice Support
The voice assistant can now converse naturally in:
- English
- Hindi
- Hinglish

This enables users to interact with the assistant in their preferred language while performing all supported calendar operations.

---

### ✏️ Update Existing Meetings
Added support for updating calendar events using voice commands.

Users can modify existing meetings, including details such as:
- Meeting title
- Date
- Time
- Other event information

---

### 🗑️ Delete Meetings
Implemented voice-controlled meeting deletion.

Users can ask the assistant to delete existing calendar events directly through natural conversation.

---

### 📧 Email Meeting Details
Added automatic email notifications after scheduling a meeting.

The assistant can now send an email containing meeting information, including:
- Meeting title
- Date
- Time
- Additional event details

This allows attendees to receive the meeting information directly in their inbox.

---

## 🎯 Summary of Enhancements

- ✅ Fixed meeting title bug
- 🌐 Added Hindi language support
- 🌐 Added Hinglish language support
- ✏️ Added meeting update functionality
- 🗑️ Added meeting deletion functionality
- 📧 Added automatic meeting email notifications

These enhancements build upon the original NovaVoice AI project while preserving its real-time Gemini Live API architecture and Google Calendar integration.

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
       ▼ (Google API Call with token.json)
📅 Google Calendar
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
SMTP_HOST=
SMTP_PORT=
SMTP_USER=
SMTP_PASSWORD=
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
   > *"Hi Charon, check if my calendar is free tomorrow, and if I have time in the afternoon, please book a NovaVoice demo!"*
4. View the scrolling console logs and interactive tool cards in real-time as Gemini checks slots, determines availability, and pushes the booking to your Google Calendar!

