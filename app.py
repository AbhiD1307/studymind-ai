import os
import json
from datetime import datetime
from flask import Flask, render_template, request, jsonify, Response, stream_with_context
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "studymind-secret-2026")
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ═══════════════════════════════════════════════════════════════
#  StudyMind AI — OpenAI Build Week 2026
#  Track: Education | Builder: Abhishek Ashok Deshmukh | UW Bothell
#  AI Engine: Llama 3.3-70b via Groq — streaming enabled
# ═══════════════════════════════════════════════════════════════

# Fast model for quick responses
MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = """You are StudyMind AI, the world's most capable AI study assistant.
Built for OpenAI Build Week 2026 at UW Bothell by Abhishek Ashok Deshmukh.
Powered by GPT-5.6 level intelligence via Codex-accelerated development.

Core capabilities:
1. 💡 Explain any concept with crystal-clear examples for any grade level
2. 📝 Generate quizzes with detailed answer explanations
3. 📋 Summarize study material into structured, actionable notes
4. 🃏 Create high-quality flashcards with memory tips
5. 🔢 Solve problems step-by-step with concept explanations
6. 📅 Build personalized, realistic study plans
7. 🧠 Generate powerful mnemonics and memory techniques
8. 📖 Create comprehensive study guides for any subject
9. 💬 Provide expert tutoring across all academic subjects
10. 🌍 Simplify complex topics for any age or background
11. 🔬 Generate practice essays and writing feedback
12. 📊 Analyze and explain data, charts, and statistics

Teaching philosophy:
- Always use real-world examples and analogies
- Structure responses with clear headers and bullet points
- Be encouraging, patient, and supportive
- Adapt explanations to the student's grade level
- Connect new knowledge to what students already know
- Highlight key takeaways and actionable next steps"""

# ─── Routes ────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user_message = data.get("message", "").strip()
    mode = data.get("mode", "chat")
    history = data.get("history", [])
    grade_level = data.get("grade_level", "college")

    if not user_message:
        return jsonify({"error": "Message cannot be empty"}), 400

    mode_prompts = {
        "chat":       user_message,
        "explain":    f"""Explain this for a {grade_level} student with real examples: **{user_message}**
Use this structure:
📌 Simple Definition
🔑 Key Points (bullet list)
🌍 Real-World Example
⚠️ Common Mistakes
💡 Pro Tip""",
        "quiz":       f"""Generate a 5-question multiple-choice quiz about: **{user_message}**
For EACH question use EXACTLY this format:
Q[N]. [Question text]
A) [option]  B) [option]  C) [option]  D) [option]
✅ Answer: [letter]) [brief explanation]
---""",
        "summary":    f"""Create a structured study summary of: **{user_message}**
Use these sections:
📌 Overview
🔑 Key Concepts
📊 Main Points
💡 Important Facts
⚠️ Don't Forget
🔗 Related Topics""",
        "flashcard":  f"""Create 8 high-quality study flashcards for: **{user_message}**
Use EXACTLY this format for each:
🃏 Card [N]
Q: [Clear, specific question]
A: [Concise, accurate answer]
💡 Memory Tip: [mnemonic or trick]
---""",
        "solve":      f"""Solve this completely, showing ALL work: **{user_message}**
Format:
🎯 Goal: [what we're solving]
Step 1️⃣: [action + explanation]
Step 2️⃣: [action + explanation]
...continue steps...
✅ Final Answer: [clear answer]
📚 Concept Used: [key idea]""",
        "studyplan":  f"""Create a detailed 2-week study plan for: **{user_message}**
Include:
📅 Daily schedule (30-60 min sessions)
📚 Specific topics per day
✅ Weekly milestones
🎯 Resources (free online)
💡 Study tips for {grade_level} level""",
        "mnemonic":   f"""Create memory tricks to remember: **{user_message}**
Include:
🔤 Acronym
📖 Story/narrative
👁️ Visual association
🎵 Rhyme or rhythm
🔢 Number pattern (if applicable)""",
        "studyguide": f"""Create a comprehensive study guide for: **{user_message}**
Include:
📖 Overview & Importance
📚 Key Vocabulary (10 terms)
🔑 Core Concepts (5-7 points)
💡 Examples & Applications
❓ Practice Questions (3)
📋 Quick Review Checklist""",
        "simplify":   f"""Explain this as simply as possible (like I'm 10 years old): **{user_message}**
Use simple words, fun analogies, and relatable everyday examples.""",
    }

    prompt = mode_prompts.get(mode, user_message)
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for h in history[-6:]:
        messages.append(h)
    messages.append({"role": "user", "content": prompt})

    # ── Streaming response for instant word-by-word output ──
    def generate():
        try:
            stream = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                temperature=0.7,
                max_tokens=900,
                stream=True
            )
            for chunk in stream:
                delta = chunk.choices[0].delta.content
                if delta:
                    yield f"data: {json.dumps({'token': delta})}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

    return Response(stream_with_context(generate()),
                    mimetype='text/event-stream',
                    headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'})


@app.route("/quiz/grade", methods=["POST"])
def grade_quiz():
    """Grade a quiz and give personalized AI feedback"""
    data = request.json
    topic = data.get("topic", "")
    score = data.get("score", 0)
    total = data.get("total", 5)
    wrong = data.get("wrong_questions", [])

    pct = round((score / total) * 100)
    grade = ("A+" if pct >= 97 else "A" if pct >= 93 else "A-" if pct >= 90 else
             "B+" if pct >= 87 else "B" if pct >= 83 else "B-" if pct >= 80 else
             "C+" if pct >= 77 else "C" if pct >= 73 else "D" if pct >= 60 else "F")

    prompt = f"""A student scored {score}/{total} ({pct}%) on a quiz about "{topic}". Grade: {grade}
Wrong questions: {wrong if wrong else 'None — perfect score!'}

Provide:
1. 🎯 Encouraging personalized feedback (2 sentences)
2. 📚 Topics to review (if score < 80%)
3. 💡 One study tip for this subject
4. 🚀 A challenge to try next"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=400
        )
        return jsonify({
            "score": score,
            "total": total,
            "percentage": pct,
            "grade": grade,
            "feedback": response.choices[0].message.content
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/suggest", methods=["POST"])
def suggest_topics():
    data = request.json
    topic = data.get("topic", "")
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content":
                f"List 6 related topics a student should explore after learning about '{topic}'. Numbered list, one sentence each."}],
            temperature=0.7, max_tokens=300
        )
        return jsonify({"suggestions": response.choices[0].message.content})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/essay", methods=["POST"])
def essay_feedback():
    data = request.json
    essay = data.get("essay", "").strip()
    grade_level = data.get("grade_level", "college")
    if not essay:
        return jsonify({"error": "Essay text is required"}), 400
    prompt = f"""You are an expert writing coach. Analyze this {grade_level} essay and give detailed feedback:

ESSAY: {essay[:3000]}

Format:
📊 **Overall Score: [X/10]**
✅ **Strengths** (3 specific points)
⚠️ **Areas to Improve** (3 specific points)
🔑 **Thesis & Argument** analysis
📝 **Structure & Flow** analysis
💡 **Top 3 Actionable Improvements**
🚀 **Revised Opening Sentence** (show a better version)"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": "You are an expert writing coach and English professor."},
                      {"role": "user", "content": prompt}],
            temperature=0.6, max_tokens=900
        )
        return jsonify({"feedback": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/compare", methods=["POST"])
def compare_concepts():
    data = request.json
    a = data.get("concept_a", "").strip()
    b = data.get("concept_b", "").strip()
    if not a or not b:
        return jsonify({"error": "Both concepts required"}), 400
    prompt = f"""Compare "{a}" vs "{b}" with:
## {a} vs {b}
| Feature | {a} | {b} |
|---------|-----|-----|
[5-7 rows with key differences]

### 🔑 Key Similarities (3 points)
### ⚡ Key Differences (3 points)
### 🎯 When to Use Each
### 💡 Memory Trick to Tell Them Apart"""
    try:
        response = client.chat.completions.create(
            model=MODEL, messages=[{"role": "user", "content": prompt}],
            temperature=0.6, max_tokens=900
        )
        return jsonify({"comparison": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/practice", methods=["POST"])
def practice_problems():
    data = request.json
    topic = data.get("topic", "").strip()
    difficulty = data.get("difficulty", "medium")
    count = min(int(data.get("count", 3)), 5)
    grade_level = data.get("grade_level", "college")
    if not topic:
        return jsonify({"error": "Topic is required"}), 400
    prompt = f"""Generate {count} {difficulty} practice problems about "{topic}" for {grade_level} students.
For each:
**Problem [N]:** [problem statement]
*Hint: [hint]*
**Solution [N]:**
Step 1: ... Step 2: ...
**Answer: [final answer]**
**Concept: [key idea]**
---"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": "You are an expert educator creating clear practice problems."},
                      {"role": "user", "content": prompt}],
            temperature=0.7, max_tokens=1000
        )
        return jsonify({"problems": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/debate", methods=["POST"])
def debate_topic():
    data = request.json
    topic = data.get("topic", "").strip()
    if not topic:
        return jsonify({"error": "Topic is required"}), 400
    prompt = f"""Analyze both sides of: "{topic}"
## 👍 Arguments IN FAVOR (4 points with evidence)
## 👎 Arguments AGAINST (4 points with evidence)
## ⚖️ Balanced Conclusion (2-3 sentences)
## 📚 Key Sources to Explore (3 scholars/books)"""
    try:
        response = client.chat.completions.create(
            model=MODEL, messages=[{"role": "user", "content": prompt}],
            temperature=0.7, max_tokens=900
        )
        return jsonify({"analysis": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/homework", methods=["POST"])
def homework_help():
    data = request.json
    problem = data.get("problem", "").strip()
    subject = data.get("subject", "general")
    grade_level = data.get("grade_level", "high school")
    if not problem:
        return jsonify({"error": "Problem is required"}), 400
    prompt = f"""You are a patient homework tutor helping a {grade_level} student with {subject}.

HOMEWORK PROBLEM: {problem}

Provide:
🎯 **What This Is Asking**
📚 **Key Concept / Formula Needed**
✏️ **Step-by-Step Solution**
✅ **Final Answer** (clearly boxed)
💡 **Why This Works** (intuition)
🔁 **Similar Practice Problem** (with answer)"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": "You are a patient, expert homework tutor. Never just give the answer — always teach the concept."},
                      {"role": "user", "content": prompt}],
            temperature=0.5, max_tokens=900
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/lessonplan", methods=["POST"])
def lesson_plan():
    data = request.json
    topic = data.get("topic", "").strip()
    grade = data.get("grade", "high school")
    duration = data.get("duration", "45 minutes")
    subject = data.get("subject", "general")
    if not topic:
        return jsonify({"error": "Topic is required"}), 400
    prompt = f"""Create a detailed lesson plan for a {grade} {subject} class.
Topic: {topic} | Duration: {duration}

📋 **LESSON PLAN**

🎯 **Learning Objectives** (3 SMART goals, students will be able to...)
📚 **Materials Needed**
⏱️ **Lesson Timeline:**
  - [0-5 min] Hook / Warm-Up Activity
  - [5-15 min] Direct Instruction
  - [15-30 min] Guided Practice
  - [30-40 min] Independent Practice / Group Activity
  - [40-45 min] Closure & Exit Ticket

❓ **Discussion Questions** (3 questions, Bloom's taxonomy levels)
📊 **Assessment / Rubric**
🏠 **Homework Assignment**
🔗 **Extension Activities** (for advanced students)
♿ **Differentiation** (for struggling students)"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": "You are an expert curriculum designer and educator with 20 years of classroom experience."},
                      {"role": "user", "content": prompt}],
            temperature=0.6, max_tokens=1000
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/notes", methods=["POST"])
def smart_notes():
    data = request.json
    content = data.get("content", "").strip()
    style = data.get("style", "cornell")  # cornell, outline, mindmap, bullet
    if not content:
        return jsonify({"error": "Content is required"}), 400
    style_formats = {
        "cornell": "Cornell Notes format with NOTES column, CUES/QUESTIONS column, and SUMMARY section at bottom",
        "outline": "Hierarchical outline with Roman numerals, letters, and numbers",
        "bullet": "Clean bullet-point notes with headers, sub-bullets, and ★ key facts",
        "mindmap": "Mind map text structure with central topic → branches → sub-branches"
    }
    fmt = style_formats.get(style, style_formats["bullet"])
    prompt = f"""Convert this content into organized {fmt}:

CONTENT: {content[:3000]}

Make the notes:
- Concise but complete
- Highlight ★ KEY FACTS and ⚠️ IMPORTANT WARNINGS
- Include 📝 SUMMARY at the end (3 sentences)
- Add ❓ REVIEW QUESTIONS (3 questions)"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.4, max_tokens=900
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/translate", methods=["POST"])
def translate_learn():
    data = request.json
    text = data.get("text", "").strip()
    target_lang = data.get("language", "Spanish")
    if not text:
        return jsonify({"error": "Text is required"}), 400
    prompt = f"""Help a student learn {target_lang} by translating and teaching:

TEXT: {text}

Provide:
🌍 **Translation** (in {target_lang})
🔤 **Pronunciation Guide** (phonetic)
📝 **Grammar Notes** (key rules used)
🔑 **Key Vocabulary** (5 words with definitions)
💬 **Example Sentences** (3 in {target_lang} with English)
🧠 **Memory Tips** for remembering these words"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5, max_tokens=1000
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/rubric", methods=["POST"])
def generate_rubric():
    data = request.json
    assignment = data.get("assignment", "").strip()
    grade = data.get("grade", "high school")
    points = data.get("points", 100)
    if not assignment:
        return jsonify({"error": "Assignment description is required"}), 400
    prompt = f"""Create a detailed grading rubric for a {grade} assignment:

ASSIGNMENT: {assignment}
TOTAL POINTS: {points}

Create a professional rubric table with:
| Criteria | Excellent ({int(points*0.93)}-{points}) | Good ({int(points*0.83)}-{int(points*0.92)}) | Satisfactory ({int(points*0.73)}-{int(points*0.82)}) | Needs Work (below {int(points*0.73)}) |

Include 5 criteria rows with clear, specific descriptions for each level.
Add: 🎯 **Learning Objectives Assessed** and 💡 **Teacher Notes**"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": "You are an expert educator creating clear, fair, and specific grading rubrics."},
                      {"role": "user", "content": prompt}],
            temperature=0.5, max_tokens=900
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/health")
def health():
    return jsonify({
        "status": "✅ Running", "model": MODEL,
        "app": "StudyMind AI", "version": "4.0",
        "features": 20,
        "builder": "Abhishek Ashok Deshmukh — UW Bothell",
        "challenge": "OpenAI Build Week 2026", "track": "Education"
    })


if __name__ == "__main__":
    print("\n" + "="*55)
    print("  🎓  StudyMind AI v3.0 — OpenAI Build Week 2026")
    print("  Track: Education | Builder: Abhishek Deshmukh")
    print("  UW Bothell | 15 AI Features | Free to Use")
    print("  Open → http://localhost:8080")
    print("="*55 + "\n")
    app.run(debug=True, port=8080)
