# 🤖 AI Assistant Chatbot — Python

A powerful terminal-based AI chatbot powered by Google Gemini.

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set your Gemini API Key
Get a FREE key at: https://aistudio.google.com/app/apikey

**Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY = "your_key_here"
```

**Windows (CMD):**
```cmd
set GEMINI_API_KEY=your_key_here
```

### 3. Run the chatbot
```bash
python chatbot.py
```

---

## 💬 Special Commands

| Say...                      | What happens                          |
|-----------------------------|---------------------------------------|
| `Teach me Python`           | Structured lesson + exercise          |
| `Interview me for [role]`   | Mock interview with evaluation        |
| `Build a todo app`          | Step-by-step project guide            |
| `Fix [paste code here]`     | Debug and improve your code           |
| `help`                      | Show all commands                     |
| `history`                   | View conversation log                 |
| `clear`                     | Clear chat history                    |
| `exit` / `quit`             | Exit chatbot                          |

---

## ⚡ Offline Mode
If no API key is set, the bot runs in **offline mode** with built-in responses for common topics.

---

## 🗂️ Project Structure
```
Ai_Chat_Bot/
├── chatbot.py        ← Main chatbot script
├── requirements.txt  ← Python dependencies
├── .env.example      ← API key template
└── README.md         ← This file
```
