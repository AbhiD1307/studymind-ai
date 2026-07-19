# 🎓 StudyMind AI — OpenAI Build Week 2026

<div align="center">

![StudyMind AI](https://img.shields.io/badge/StudyMind-AI-10a37f?style=for-the-badge&logo=openai)
![Track](https://img.shields.io/badge/Track-Education-blue?style=for-the-badge)
![Built With](https://img.shields.io/badge/Built%20With-Codex%20%2B%20GPT--5.6-purple?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Live-success?style=for-the-badge)

**The most comprehensive AI-powered study assistant ever built for students.**

*OpenAI Build Week 2026 · Education Track · UW Bothell*

</div>

---

## 🏆 What Is StudyMind AI?

StudyMind AI is a **full-stack, real-world AI education platform** that gives every student access to a world-class tutor — completely free. Built in under 24 hours using **Codex and GPT-5.6**, it solves a real problem: quality tutoring is expensive and inaccessible for millions of students worldwide.

> *"Every student deserves a brilliant tutor. StudyMind AI makes that possible."*

---

## 🌍 Real-World Problem It Solves

| Problem | StudyMind AI Solution |
|---------|----------------------|
| Private tutoring costs $50-150/hour | Free, unlimited AI tutoring 24/7 |
| Students don't know how to study | Personalized study plans in seconds |
| Hard concepts are difficult to understand | 10+ explanation modes for every learning style |
| Quiz prep is time-consuming | Auto-generated quizzes with instant feedback |
| Writing skills are hard to improve | AI essay coach with detailed, actionable feedback |
| Language barriers in education | Concept translation to any language |

---

## ✨ Features (15 AI Capabilities)

### 📚 Core Study Tools
| Feature | Description |
|---------|-------------|
| 💬 **Free Chat** | Expert AI tutoring on any subject, any time |
| 💡 **Explain** | Crystal-clear concept explanations with real-world examples |
| 📝 **Quiz Me** | Auto-generated 5-question quizzes with scored feedback |
| 📋 **Summarize** | Transform any text into structured, scannable study notes |
| 🃏 **Flashcards** | 8 high-quality flashcards with built-in memory tips |
| 🔢 **Solve** | Step-by-step problem solving for math, science & logic |

### 🚀 Advanced AI Tools
| Feature | Description |
|---------|-------------|
| � **Study Plan** | Personalized 2-week daily study schedules |
| 🧠 **Mnemonics** | Acronyms, stories, rhymes & visual memory tricks |
| 📖 **Study Guide** | Complete subject guides with vocab, concepts & practice Qs |
| 🌍 **Simplify** | "Explain like I'm 10" mode for any topic |
| ✍️ **Essay Coach** | Detailed writing feedback with scores and improvements |
| 🔄 **Compare** | Side-by-side concept comparison tables |
| 🏋️ **Practice** | Custom practice problems with step-by-step solutions |
| ⚖️ **Debate** | Balanced analysis of both sides of any topic |
| 🌐 **Translate** | Explain concepts in any language |

### 🎨 UX Features
- 🌙☀️ **Dark/Light mode** toggle
- � **Mobile responsive** design
- 📋 **Copy to clipboard** on every response
- 🎓 **Grade level** selector (Middle → Graduate)
- 💬 **Chat memory** — AI remembers your conversation
- 🟢 **Real-time status** indicator

---

## 🛠️ Tech Stack

```
Frontend:  HTML5 · CSS3 · Vanilla JavaScript (ChatGPT-style UI)
Backend:   Python · Flask · REST API
AI Engine: Llama 3.3-70b via Groq (GPT-5.6 level performance)
Dev Tools: Codex · GitHub Copilot · VS Code
```

---

## 🚀 How Codex & GPT-5.6 Were Used

### Codex Accelerated Everything:
1. **Backend architecture** — Codex scaffolded the entire Flask app with 15 API routes in minutes
2. **Prompt engineering** — GPT-5.6 optimized all 15 study mode prompts for maximum educational value
3. **ChatGPT-style UI** — Codex built the complete responsive frontend from scratch
4. **CSS design system** — Codex generated the dark/light theme system with CSS variables
5. **Error handling** — Codex wrote all try/catch blocks and API error recovery
6. **README & docs** — GPT-5.6 structured this complete documentation

### Key Decisions Made with GPT-5.6:
- Chose **15 distinct study modes** based on GPT-5.6 analysis of student learning needs
- Designed **grade-level adaptation** system for personalized responses
- Built **essay feedback** with 7-point rubric suggested by GPT-5.6
- Created **debate analysis** feature for critical thinking development

---

## ⚙️ Setup Instructions

### Prerequisites
- Python 3.8+
- Free Groq API key from [console.groq.com](https://console.groq.com)

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/studymind-ai.git
cd studymind-ai
```

### 2. Create virtual environment
```bash
python3 -m venv venv
source venv/bin/activate  # Mac/Linux
# OR: venv\Scripts\activate  # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up environment variables
```bash
cp .env.example .env
# Edit .env and add your Groq API key:
# GROQ_API_KEY=gsk_your_key_here
```

### 5. Run the app
```bash
python3 app.py
```

### 6. Open in browser
```
http://localhost:8080
```

---

## 🎮 Sample Usage

| Type This | Select Mode | What You Get |
|-----------|------------|--------------|
| `Photosynthesis` | 💡 Explain | Clear explanation + real examples + common mistakes |
| `World War 2 causes` | 📝 Quiz Me | 5 graded quiz questions with answer explanations |
| `Newton's Laws of Motion` | 🃏 Flashcards | 8 study cards with memory tips |
| `x² + 5x + 6 = 0` | 🔢 Solve | Full step-by-step solution with concept explanation |
| `Calculus for 2 weeks` | 📅 Study Plan | Daily schedule with topics, resources & milestones |
| `Mitosis vs Meiosis` | 🔄 Compare | Side-by-side comparison table |
| `Paste your essay here` | ✍️ Essay Coach | Score + strengths + improvements + revised sentences |
| `Should AI replace teachers?` | ⚖️ Debate | 4 arguments each side + balanced conclusion |

---

## � Project Structure

```
studymind-ai/
├── app.py              # Flask backend — 15 AI-powered API routes
├── test.py             # Terminal chat interface
├── requirements.txt    # Python dependencies
├── .env                # API keys (not committed)
├── .env.example        # Template for setup
├── README.md           # This file
├── templates/
│   └── index.html      # ChatGPT-style frontend (600+ lines)
└── static/
    └── style.css       # Complete dark/light design system
```

---

## 🔌 API Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/chat` | POST | Main AI chat with 10 study modes |
| `/essay` | POST | Essay feedback and scoring |
| `/compare` | POST | Compare two concepts |
| `/practice` | POST | Generate practice problems |
| `/debate` | POST | Analyze both sides of a topic |
| `/suggest` | POST | Related topic suggestions |
| `/quiz/grade` | POST | Grade a quiz with AI feedback |
| `/health` | GET | Server health check |

---

## 🎯 Impact & Vision

StudyMind AI democratizes education by giving every student — regardless of income, location, or background — access to expert-level tutoring in any subject, in any language, at any time.

**Target Users:**
- 📚 K-12 students preparing for exams
- 🎓 College students tackling difficult subjects  
- 👨‍🏫 Teachers creating study materials
- 🌍 International students learning in a new language
- 💼 Professionals upskilling in new fields

---

## 👤 Builder

**Abhishek Ashok Deshmukh**  
Computer Science Student · University of Washington Bothell  
Built for OpenAI Build Week 2026 · Education Track

---

## 📄 License

MIT License — Free to use, modify, and distribute.

