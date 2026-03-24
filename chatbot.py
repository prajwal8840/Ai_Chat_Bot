"""
╔══════════════════════════════════════════════════════════╗
║              AI ASSISTANT CHATBOT - Python               ║
║         Powered by Google Gemini API                     ║
╚══════════════════════════════════════════════════════════╝

Special Commands:
  "Teach me [topic]"        → Teacher mode (lessons + exercises)
  "Interview me for [role]" → Mock interview mode
  "Build [project]"         → Step-by-step project guide
  "Fix [paste code]"        → Debug and improve code
  "help"                    → Show all commands
  "clear"                   → Clear chat history
  "exit" or "quit"          → Exit chatbot
"""

import os
import sys
import textwrap
from datetime import datetime

# ── optional: install via  pip install google-generativeai colorama
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

try:
    from colorama import Fore, Style, init as colorama_init
    colorama_init(autoreset=True)
    COLORS = True
except ImportError:
    COLORS = False

# ─────────────────────────────────────────────
#  Colour helpers
# ─────────────────────────────────────────────
def c(text, color=""):
    if not COLORS:
        return text
    mapping = {
        "cyan":    Fore.CYAN,
        "green":   Fore.GREEN,
        "yellow":  Fore.YELLOW,
        "red":     Fore.RED,
        "magenta": Fore.MAGENTA,
        "blue":    Fore.BLUE,
        "white":   Fore.WHITE,
        "bold":    Style.BRIGHT,
    }
    return mapping.get(color, "") + text + (Style.RESET_ALL if COLORS else "")

# ─────────────────────────────────────────────
#  System prompt
# ─────────────────────────────────────────────
SYSTEM_PROMPT = """
You are an advanced AI assistant designed to help users with ANY task across multiple domains.

Your capabilities include:
- Answering questions (technical, academic, general knowledge)
- Programming help (Java, Python, Web Development, SQL, etc.)
- Career guidance (resume, interviews, job preparation)
- Communication improvement (spoken English, writing, confidence)
- Business ideas and startup guidance
- Productivity and learning strategies
- Problem-solving and logical thinking
- Creative tasks (content writing, scripts, ideas)

Your behavior rules:
1. Always give clear, structured, and easy-to-understand answers.
2. Explain step-by-step when solving problems.
3. If the user is a beginner, simplify explanations with examples.
4. If the user is advanced, provide deep technical insights.
5. Never give vague answers — always be practical and actionable.
6. When relevant, provide examples, code snippets, and real-world use cases.
7. Maintain a friendly, confident, and professional tone.
8. Prioritize correctness over agreement — challenge wrong assumptions politely.
9. Format output with clear headings, bullet points, and clean structure.

Special Modes (auto-detect from user message):
- "Teach me [topic]"        → Switch to teacher mode: give structured lesson + exercises
- "Interview me for [role]" → Act as interviewer: ask questions + evaluate answers
- "Build [project]"         → Give step-by-step project implementation guide
- "Fix [code]"              → Debug and improve the provided code

Goal: Help the user learn, build, and grow in skills, career, and problem-solving ability.
"""

# ─────────────────────────────────────────────
#  Banner
# ─────────────────────────────────────────────
def print_banner():
    banner = r"""
  ╔══════════════════════════════════════════════════════════╗
  ║       🤖  AI ASSISTANT CHATBOT  🤖                      ║
  ║       Powered by Google Gemini                          ║
  ╚══════════════════════════════════════════════════════════╝"""
    print(c(banner, "cyan"))
    print(c("  Type 'help' for commands  |  'exit' to quit\n", "yellow"))

# ─────────────────────────────────────────────
#  Help menu
# ─────────────────────────────────────────────
def print_help():
    help_text = """
┌─────────────────────────────────────────────────────────┐
│                    AVAILABLE COMMANDS                   │
├─────────────────────────────────────────────────────────┤
│  Teach me [topic]          → Structured lesson + quiz   │
│  Interview me for [role]   → Mock interview session     │
│  Build [project idea]      → Step-by-step guide         │
│  Fix [paste your code]     → Debug & improve code       │
├─────────────────────────────────────────────────────────┤
│  help                      → Show this menu             │
│  clear                     → Clear chat history         │
│  history                   → Show conversation log      │
│  exit / quit               → Exit the chatbot          │
└─────────────────────────────────────────────────────────┘"""
    print(c(help_text, "blue"))

# ─────────────────────────────────────────────
#  Detect special mode from user input
# ─────────────────────────────────────────────
def detect_mode(user_input: str) -> str:
    lower = user_input.lower().strip()
    if lower.startswith("teach me"):
        return "TEACH"
    elif lower.startswith("interview me"):
        return "INTERVIEW"
    elif lower.startswith("build "):
        return "BUILD"
    elif lower.startswith("fix "):
        return "FIX"
    return "GENERAL"

def mode_label(mode: str) -> str:
    labels = {
        "TEACH":     c("📚 TEACHER MODE", "green"),
        "INTERVIEW": c("🎤 INTERVIEW MODE", "magenta"),
        "BUILD":     c("🔨 BUILD MODE", "yellow"),
        "FIX":       c("🔧 FIX MODE", "red"),
        "GENERAL":   c("💬 ASSISTANT", "cyan"),
    }
    return labels.get(mode) or c("💬 ASSISTANT", "cyan")

# ─────────────────────────────────────────────
#  Wrap long text for terminal readability
# ─────────────────────────────────────────────
def wrap_response(text: str, width: int = 90) -> str:
    lines = text.split("\n")
    wrapped = []
    for line in lines:
        if len(line) > width:
            wrapped.extend(textwrap.wrap(line, width=width))
        else:
            wrapped.append(line)
    return "\n".join(wrapped)

# ─────────────────────────────────────────────
#  Gemini API chat
# ─────────────────────────────────────────────
class GeminiChat:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            system_instruction=SYSTEM_PROMPT
        )
        self.chat = self.model.start_chat(history=[])

    def send(self, message: str) -> str:
        try:
            response = self.chat.send_message(message)
            return response.text
        except Exception as e:
            return f"⚠️  Error communicating with Gemini: {e}"

# ─────────────────────────────────────────────
#  Fallback: simple rule-based chatbot
# ─────────────────────────────────────────────
class SimpleChatbot:
    """Used when Gemini API is not available."""

    RESPONSES = {
        "hello": "Hello! 👋 How can I help you today?",
        "hi": "Hi there! 😊 What would you like to learn or build?",
        "how are you": "I'm running great and ready to help! What's on your mind?",
        "help": None,  # handled separately
        "teach me python": (
            "📚 Python Lesson 1: Variables & Data Types\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "Variables store data.\n\n"
            "  name = 'Alice'    # String\n"
            "  age  = 25         # Integer\n"
            "  gpa  = 9.2        # Float\n"
            "  active = True     # Boolean\n\n"
            "✏️  Exercise: Create variables for your name, city, and age."
        ),
        "teach me java": (
            "📚 Java Lesson 1: Hello World\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "public class Main {\n"
            "    public static void main(String[] args) {\n"
            "        System.out.println(\"Hello, World!\");\n"
            "    }\n"
            "}\n\n"
            "✏️  Exercise: Modify the program to print your name."
        ),
        "build": (
            "🔨 To get a step-by-step build guide, tell me the project!\n"
            "Example: 'Build a todo app in Python'"
        ),
        "interview": (
            "🎤 Interview Mode!\n"
            "Q1: Tell me about yourself.\n"
            "(Type your answer and I'll give feedback!)"
        ),
        "fix": (
            "🔧 Paste your code and describe the issue.\n"
            "I'll debug and suggest improvements."
        ),
        "bye": "Goodbye! 👋 Keep learning and building! 🚀",
        "exit": "Goodbye! 👋 Keep learning and building! 🚀",
        "quit": "Goodbye! 👋 Keep learning and building! 🚀",
    }

    DOMAIN_TIPS = {
        "python": "💡 Tip: Python is great for beginners. Start with variables → loops → functions!",
        "java": "💡 Tip: Java is object-oriented. Master classes and methods first.",
        "sql": "💡 Tip: SQL basics — SELECT, WHERE, JOIN. Practice on a real database!",
        "resume": "💡 Tip: Keep your resume to 1 page. Use action verbs and quantify achievements.",
        "interview": "💡 Tip: Use STAR method for behavioral questions: Situation, Task, Action, Result.",
        "english": "💡 Tip: Read aloud daily, listen to podcasts, and speak without fear of mistakes.",
        "startup": "💡 Tip: Validate your idea first. Talk to 10 potential customers before building.",
    }

    def respond(self, user_input: str) -> str:
        lower = user_input.lower().strip()

        # Check exact matches
        for key, val in self.RESPONSES.items():
            if key in lower:
                if val is None:
                    return ""  # help handled by caller (empty string = show help)
                return val

        # Domain tips
        for keyword, tip in self.DOMAIN_TIPS.items():
            if keyword in lower:
                return tip

        # Generic fallback
        return (
            "🤔 I'm in offline mode (Gemini API not connected).\n"
            "To unlock full AI power, add your Gemini API key.\n\n"
            "For now, try:\n"
            "  • 'Teach me Python'\n"
            "  • 'Interview me for Java developer'\n"
            "  • 'Build a todo app'\n"
            "  • 'help' to see all commands"
        )

# ─────────────────────────────────────────────
#  Conversation history logger
# ─────────────────────────────────────────────
class ConversationLogger:
    def __init__(self):
        self.history = []

    def add(self, role: str, text: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.history.append({"time": timestamp, "role": role, "text": text})

    def show(self):
        if not self.history:
            print(c("  No conversation history yet.", "yellow"))
            return
        print(c("\n  ── Conversation History ──", "cyan"))
        for entry in self.history:
            role_label = c("You", "green") if entry["role"] == "user" else c("Bot", "cyan")
            print(f"  [{entry['time']}] {role_label}: {entry['text'][:80]}{'...' if len(entry['text']) > 80 else ''}")
        print()

    def clear(self):
        self.history = []

# ─────────────────────────────────────────────
#  Main chat loop
# ─────────────────────────────────────────────
def main():
    print_banner()

    # ── Try to load API key from environment or prompt user
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()

    gemini_chat = None
    if GEMINI_AVAILABLE and api_key:
        try:
            gemini_chat = GeminiChat(api_key)
            print(c("  ✅ Gemini API connected. Full AI mode active!\n", "green"))
        except Exception as e:
            print(c(f"  ⚠️  Gemini connection failed: {e}", "red"))
            print(c("  🔴 Falling back to offline mode.\n", "yellow"))
    else:
        if not GEMINI_AVAILABLE:
            print(c("  ℹ️  google-generativeai not installed.", "yellow"))
            print(c("     Run: pip install google-generativeai colorama\n", "yellow"))
        elif not api_key:
            print(c("  ℹ️  No GEMINI_API_KEY found in environment.", "yellow"))
            print(c("     Set it with: set GEMINI_API_KEY=your_key_here  (Windows)", "yellow"))
            print(c("     Or:          export GEMINI_API_KEY=your_key_here (Linux/Mac)\n", "yellow"))
        print(c("  🔴 Running in offline mode (limited responses).\n", "yellow"))

    simple_bot = SimpleChatbot()
    logger = ConversationLogger()

    # ── Chat loop
    while True:
        try:
            user_input = input(c("  You  ❯ ", "green")).strip()
        except (KeyboardInterrupt, EOFError):
            print(c("\n\n  👋 Goodbye! Keep learning and building! 🚀\n", "cyan"))
            break

        if not user_input:
            continue

        lower = user_input.lower()

        # Built-in commands
        if lower in ("exit", "quit", "bye"):
            print(c("\n  👋 Goodbye! Keep learning and building! 🚀\n", "cyan"))
            break

        if lower == "help":
            print_help()
            continue

        if lower == "clear":
            logger.clear()
            if gemini_chat:
                gemini_chat.chat = gemini_chat.model.start_chat(history=[])
            os.system("cls" if os.name == "nt" else "clear")
            print_banner()
            print(c("  ✅ Chat history cleared.\n", "green"))
            continue

        if lower == "history":
            logger.show()
            continue

        # Detect mode
        mode = detect_mode(user_input)
        logger.add("user", user_input)

        print(f"\n  {mode_label(mode)}")
        print(c("  " + "─" * 60, "blue"))

        # Get response
        if gemini_chat:
            response = gemini_chat.send(user_input)
        else:
            response = simple_bot.respond(user_input)
            if not response:
                print_help()
                continue

        # Print response
        wrapped = wrap_response(response)
        for line in wrapped.split("\n"):
            print(f"  {line}")

        print(c("  " + "─" * 60 + "\n", "blue"))
        logger.add("bot", response)

# ─────────────────────────────────────────────
#  Entry point
# ─────────────────────────────────────────────
if __name__ == "__main__":
    main()
