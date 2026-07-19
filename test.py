import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are an expert AI Study Assistant powered by GPT-5.6.
Built for OpenAI Build Week 2026 | UW Bothell | Education Track.
Help students with:
1. Explaining concepts simply
2. Generating quizzes
3. Summarizing study material
4. Creating flashcards
5. Solving problems step-by-step
Be encouraging, clear, and educational."""

def print_banner():
    print("\n" + "="*55)
    print("  🎓  AI STUDY ASSISTANT — OpenAI Build Week 2026")
    print("  Powered by GPT-5.6 + Codex | UW Bothell")
    print("="*55)
    print("  /explain /quiz /summary /flashcard /solve /help")
    print("="*55 + "\n")

def show_help():
    print("""
📚 Commands:
  /explain   <topic>   → Simple explanation
  /quiz      <topic>   → 5 multiple-choice questions
  /summary   <text>    → Bullet point summary
  /flashcard <topic>   → 5 flashcards (Q | A)
  /solve     <problem> → Step-by-step solution
  /clear               → Clear chat history
  /help                → Show this menu
  /quit                → Exit
💬 Or just type anything to chat freely!
""")

def process_command(user_input):
    cmd = user_input.strip().lower()
    if cmd.startswith("/explain "):
        return f"Explain this concept clearly for a student: {user_input[9:]}"
    elif cmd.startswith("/quiz "):
        return f"""Generate 5 multiple-choice questions about: {user_input[6:]}
Format:
Q1. [Question]
A) B) C) D)
✅ Answer: [letter + reason]"""
    elif cmd.startswith("/summary "):
        return f"Summarize into bullet points a student can study:\n{user_input[9:]}"
    elif cmd.startswith("/flashcard "):
        return f"""Create 5 flashcards for: {user_input[11:]}
Format:
🃏 Card 1
Q: [question]
A: [answer]"""
    elif cmd.startswith("/solve "):
        return f"Solve step-by-step with clear explanation: {user_input[7:]}"
    else:
        return user_input

def main():
    print_banner()
    chat_history = [{"role": "system", "content": SYSTEM_PROMPT}]
    print("🤖 Hi! I'm your AI Study Assistant 🎓")
    print("   Type /help for commands!\n")
    print("-" * 55)

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n👋 Goodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ["/quit", "/exit", "quit", "exit", "q"]:
            print("\n👋 Goodbye! Good luck with your studies!")
            break
        if user_input.lower() == "/help":
            show_help()
            continue
        if user_input.lower() == "/clear":
            chat_history = [{"role": "system", "content": SYSTEM_PROMPT}]
            print("✅ Chat history cleared!")
            continue

        prompt = process_command(user_input)
        chat_history.append({"role": "user", "content": prompt})
        print("\n🤖 Assistant:")
        print("-" * 55)

        try:
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=chat_history,
                temperature=0.7,
                max_tokens=1500,
                stream=True
            )
            full_reply = ""
            for chunk in response:
                delta = chunk.choices[0].delta.content
                if delta:
                    print(delta, end="", flush=True)
                    full_reply += delta
            print("\n" + "-" * 55)
            chat_history.append({"role": "assistant", "content": full_reply})

        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("👉 Add your real API key to .env file")
            chat_history.pop()

if __name__ == "__main__":
    main()
