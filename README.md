<div align="center">

<h1>⚡ SenseiTask</h1>
<p><strong>AI-Powered Windows Process Manager</strong></p>

<p>
  <img src="https://img.shields.io/badge/Platform-Windows-0078D4?style=for-the-badge&logo=windows" alt="Windows">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/AI-Google%20Gemini-4285F4?style=for-the-badge&logo=google&logoColor=white" alt="Gemini AI">
  <img src="https://img.shields.io/badge/UI-PySide6-41CD52?style=for-the-badge&logo=qt&logoColor=white" alt="PySide6">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="MIT License">
</p>

<p><em>Know what's running on your PC — and kill what shouldn't be.</em></p>

</div>

---

## 🧠 What Is SenseiTask?

SenseiTask is a sleek, AI-powered Windows process manager that goes far beyond the default Task Manager. It uses **Google Gemini AI** to analyze every running process on your machine, explain what it does in plain English, and classify it as **safe**, **optional**, or **bloatware** — so you always know exactly what's eating your resources.

> Built with a premium dark UI, real-time AI analysis, and one-click process termination — SenseiTask is the process manager you always wanted.

---

## ✨ Features

### 🔍 AI-Powered Process Analysis
- Scans all running processes and sends them to **Google Gemini AI** for analysis
- Each process gets a **plain-English description** (no jargon — designed for non-technical users)
- Processes are color-coded by safety category:
  - 🟢 **GREEN** — Essential / Safe (system and known-good processes)
  - 🟡 **YELLOW** — Optional / Background (not critical, but not harmful)
  - 🔴 **RED** — Bloat / Unnecessary (suspected junk or resource hogs)

### ⚡ Smart Caching Engine
- AI analysis results are stored in a local **SQLite database** (`process_cache.db`)
- Repeat scans are near-instant — only new/unknown processes are re-analyzed
- Cache persists across sessions, saving API calls and reducing latency

### 🛡️ Multi-Layer Process Protection
- **Hard Whitelist** — A hardcoded list of critical Windows system processes (e.g., `lsass.exe`, `explorer.exe`, `svchost.exe`) that can **never** be killed, protecting you from accidental system damage
- **User Whitelist** — Your own list of trusted processes to hide from the scan view

### 🗂️ Whitelist Manager
- GUI dialog to add/remove processes from your personal whitelist
- Whitelisted processes are marked GREEN and won't clutter the main view
- Changes take effect immediately, triggering an automatic re-scan

### 💥 Quick Stop (Batch Kill)
- Build a **persistent kill list** of bloatware and background junk you always want gone
- The Quick Stop Manager shows **live running status** for each listed process (● RUNNING / ○ Inactive)
- One click on **"KILL ALL RUNNING TARGETS NOW"** terminates every listed process simultaneously
- Survives app restarts — your kill list is saved to `batch_kill_list.json`

### 🔑 API Key Management
- Set, verify, and update your Gemini API key directly in the app
- Key is validated live against the Gemini API before being saved
- Stored locally in `config.json` — also supports the `GEMINI_API_KEY` environment variable as a fallback

### 🎨 Premium Dark UI
- Built with **PySide6** (Qt6) for smooth, hardware-accelerated rendering
- Deep purple / midnight blue dark theme with glowing accent colors
- Scrollable process card list, sorted by risk level (RED first)
- No lag, no stuttering — even with hundreds of processes loaded

### 🔒 Admin Privilege Auto-Escalation
- SenseiTask automatically detects if it lacks admin rights
- Triggers a **UAC prompt** to re-launch itself with Administrator privileges
- Required for killing protected processes

---

## 📸 UI Overview

| State | Description |
|-------|-------------|
| **Ready Screen** | Clean launch screen prompting you to start your first scan |
| **Scanning** | Loading state while Gemini AI analyzes processes in parallel |
| **Results View** | Scrollable list of process cards sorted by risk (RED → YELLOW → GREEN) |
| **Process Card** | Shows process name, AI safety badge, plain-English description, and action buttons |
| **Whitelist Dialog** | Manage your personal trusted process list |
| **Quick Stop Dialog** | Manage batch kill targets with live running status indicator |
| **API Key Dialog** | Securely set and verify your Gemini API key |

---

## 🚀 Getting Started

### Prerequisites

- **Windows 10 / 11** (64-bit)
- **Python 3.10 or higher**
- A **Google Gemini API Key** (free tier works) — [Get one here](https://aistudio.google.com/app/apikey)

### Installation

**1. Clone the repository**
```bash
git clone https://github.com/aneekirfan/SenseiTask.git
cd SenseiTask
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Run the app**
```bash
python main.py
```
> SenseiTask will automatically request **Administrator privileges** via a UAC prompt. This is required to terminate processes.

---

## 🔑 API Key Setup

SenseiTask uses the **Google Gemini API** (model: `gemini-3.1-flash-lite-preview`) to analyze processes. You need a free API key to enable AI features.

### Step 1 — Get a Free Key
1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click **"Create API Key"** and copy it

### Step 2 — Add It to SenseiTask
**Option A — In-App (Recommended)**
1. Launch SenseiTask
2. Click **"Set API Key"** in the sidebar
3. Paste your key and click **"Verify & Save"**
4. The app will test the key against the live API and save it to `config.json`

**Option B — Environment Variable**
```powershell
$env:GEMINI_API_KEY = "your-api-key-here"
python main.py
```

**Option C — Edit `config.json` Directly**
```json
{
  "api_key": "your-api-key-here"
}
```

> ⚠️ **Without an API key**, processes will show a yellow warning badge and the description will prompt you to set a key. The app still runs — AI analysis is simply disabled.

---

## 📖 Usage Guide

### Running a Scan
1. Launch the app (accept the UAC admin prompt)
2. Click **"Start Initial Scan"** on the welcome screen, or **"Scan Core"** in the sidebar
3. Wait for Gemini to analyze all unknown processes (cached results appear instantly)
4. Browse your processes sorted by risk level — RED processes are shown first

### Managing a Process
Each process card has three action buttons:

| Button | Action |
|--------|--------|
| **Whitelist** | Hides the process from view (marks it as trusted) |
| **Purge** | Immediately kills all instances of the process |
| **Quick Stop** | Adds the process to your persistent batch kill list |

### Using the Whitelist Manager
- Open via **"Whitelist Manager"** in the sidebar
- Manually type a process name (e.g., `discord.exe`) and click **"Add"**
- Select an entry and click **"Remove Selected"** to remove it
- Changes trigger an automatic re-scan

### Using Quick Stop
- Open via **"Quick Stop Manager"** in the sidebar
- Shows all saved targets with live status (● RUNNING or ○ Inactive)
- Click **"KILL ALL RUNNING TARGETS NOW"** to terminate every running target at once
- Targets persist across sessions

---

## 📁 Project Structure

```
SenseiTask/
├── main.py               # Entry point — handles admin escalation & app launch
├── ui.py                 # PySide6 UI — all windows, dialogs, and process cards
├── core.py               # Process logic — scanning, killing, whitelist management
├── ai_engine.py          # Gemini AI integration — analysis, caching, API key handling
├── hard_whitelist.py     # Hardcoded list of protected Windows system processes
├── config.json           # Stores your Gemini API key (auto-created)
├── user_whitelist.json   # Your custom trusted process list (auto-created)
├── batch_kill_list.json  # Your Quick Stop target list (auto-created)
├── process_cache.db      # SQLite cache of AI analysis results (auto-created)
└── requirements.txt      # Python dependencies
```

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `PySide6` | Qt6-based UI framework for the main window and dialogs |
| `psutil` | Cross-platform process enumeration and termination |
| `google-genai` | Official Google Generative AI SDK for Gemini |
| `pillow` | Image processing utilities |
| `pywin32` | Windows API access for admin privilege checks |

Install all at once:
```bash
pip install -r requirements.txt
```

---

## ⚙️ Configuration Files

| File | Description | Auto-created |
|------|-------------|:------------:|
| `config.json` | Stores your Gemini API key | ✅ |
| `user_whitelist.json` | Your trusted processes list | ✅ |
| `batch_kill_list.json` | Your Quick Stop targets | ✅ |
| `process_cache.db` | SQLite AI results cache | ✅ |

All configuration files are stored in the application directory and are created automatically on first run.

---

## 🛡️ Safety & Protected Processes

SenseiTask has a **hard whitelist** of Windows kernel and system processes that can **never** be killed, regardless of user action. This prevents catastrophic system damage:

`explorer.exe` · `lsass.exe` · `smss.exe` · `csrss.exe` · `wininit.exe` · `services.exe` · `svchost.exe` · `dwm.exe` · `ntoskrnl.exe` · and more.

Attempting to purge any of these will result in a **System Protection** error dialog.

---

## 🤝 Contributing

Contributions are welcome! Feel free to open issues or pull requests.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<div align="center">
<p>Made with ❤️ — <strong>SenseiTask</strong> — Know your processes. Own your machine.</p>
</div>
