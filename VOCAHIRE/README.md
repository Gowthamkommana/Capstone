# 🎙️ VocaHire — AI Voice Interview Coach

VocaHire is a real-time, voice-based interview preparation tool powered by Claude (via OpenRouter) and Deepgram. It listens to your spoken answers, transcribes them, analyses hesitation in your voice, and gives you instant AI feedback — just like a real interview coach.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🧠 AI Questions | Introductory, resume-based, and general HR questions |
| 🎙️ Voice Recording | VAD-based recording — starts and stops automatically |
| 📝 Transcription | Deepgram API for fast, accurate speech-to-text |
| 📊 Hesitation Analysis | WebRTC VAD measures silence ratio in your answer |
| 💬 AI Feedback | Claude generates kind, actionable feedback per answer |
| 🔊 Text-to-Speech | Offline TTS (pyttsx3) reads questions and feedback aloud |
| 👤 User Accounts | Per-user resume storage and session logs |

---

## 🗂️ Project Structure

```
vocahire/
├── main.py                  # Entry point — run this
├── config.py                # All settings loaded from .env
├── requirements.txt
├── .env.example             # Copy to .env and fill in your keys
│
├── agents/                  # AI question & feedback agents
│   ├── interview_agent.py   # Session state manager
│   ├── general_qa_generator.py
│   ├── resume_qa_generator.py
│   ├── fallback_qa_generator.py
│   └── feedback_engine.py
│
├── audio/                   # Microphone, STT, TTS, tone analysis
│   ├── vad_listener.py      # Records audio with silence detection
│   ├── stt_transcriber.py   # Deepgram speech-to-text
│   ├── tone_analysis.py     # Hesitation score from audio
│   └── tts_speaker.py       # Reads text aloud
│
├── resume/
│   └── resume_parser.py     # Extracts skills/projects/education from PDF
│
├── core/
│   ├── auth.py              # Login / register (SHA-256 hashed passwords)
│   └── interview_runner.py  # Orchestrates a full interview session
│
├── users/                   # Per-user data (auto-created at runtime)
│   └── <username>/
│       ├── resume/
│       │   ├── Resume.pdf
│       │   └── parsed_resume.json
│       └── logs/
│           └── interview_<timestamp>.json
│
└── data/
    ├── recordings/          # Temporary .wav recordings
    └── logs/                # (kept for backward compatibility)
```

---

## ⚙️ Setup

### 1. Clone / unzip the project

```bash
cd vocahire
```

### 2. Create a virtual environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> **Note — PyAudio on Windows:** If `pip install pyaudio` fails, download the  
> matching `.whl` from https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio and  
> install it with `pip install <file>.whl`.

### 4. Configure API keys

```bash
cp .env.example .env
```

Edit `.env` and fill in your keys:

```
OPENROUTER_API_KEY=sk-or-v1-...
DEEPGRAM_API_KEY=...
```

- **OpenRouter**: https://openrouter.ai (free tier available)  
- **Deepgram**: https://deepgram.com (free $200 credit on sign-up)

---

## 🚀 Run

```bash
python main.py
```

You will be prompted to:
1. Log in or register
2. Upload your resume PDF
3. Speak your answers to the interview questions

---

## 🔒 Security Notes

- API keys are **never** stored in source files — only in `.env`
- User passwords are hashed with **SHA-256** before storage
- `.env` and user data directories are excluded from git via `.gitignore`

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `openai` | OpenRouter API client |
| `python-dotenv` | Load `.env` variables |
| `PyMuPDF` (`fitz`) | PDF text extraction |
| `webrtcvad` | Voice activity detection |
| `pyaudio` | Microphone input |
| `soundfile` | Save WAV recordings |
| `pyttsx3` | Offline text-to-speech |
| `requests` | Deepgram API calls |
| `numpy` | Audio array manipulation |
