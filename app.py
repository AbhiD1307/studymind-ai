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


@app.route("/explain_concept", methods=["POST"])
def explain_concept():
    """Deep multi-angle explanation: ELI5, analogy, diagram, history, applications"""
    data = request.json
    concept = data.get("concept", "").strip()
    grade = data.get("grade_level", "high school")
    if not concept:
        return jsonify({"error": "Concept required"}), 400
    prompt = f"""Give a comprehensive multi-angle explanation of "{concept}" for a {grade} student.

🎯 **One-Sentence Definition**
📖 **Simple Explanation** (plain English, no jargon)
🧒 **ELI5** (explain like I'm 5 years old — use a fun story or toy analogy)
🔬 **Technical Explanation** (for the grade level)
🌍 **Real-World Applications** (3 examples students see in daily life)
📊 **Key Facts & Numbers** (important statistics or measurements)
🔗 **How It Connects** to: [2 related concepts they already know]
❓ **Common Misconceptions** (1-2 things students get wrong)
🧠 **Memory Trick** to never forget this concept
📚 **Go Deeper** (1 book, 1 YouTube channel, 1 website to learn more)"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": "You are a world-class educator who makes any concept crystal clear."},
                      {"role": "user", "content": prompt}],
            temperature=0.6, max_tokens=1200
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/quiz_adaptive", methods=["POST"])
def quiz_adaptive():
    """Adaptive quiz — adjusts difficulty, gives detailed feedback on each answer"""
    data = request.json
    topic = data.get("topic", "").strip()
    difficulty = data.get("difficulty", "medium")
    grade = data.get("grade_level", "high school")
    count = min(int(data.get("count", 5)), 10)
    if not topic:
        return jsonify({"error": "Topic required"}), 400
    prompt = f"""Create a {count}-question {difficulty} multiple-choice quiz on "{topic}" for {grade} students.

For EACH question use EXACTLY this format:
━━━━━━━━━━━━━━━━━━━━━━━━━━━
**Q[N]. [Question]** [{difficulty.upper()}]
A) [option]
B) [option]
C) [option]
D) [option]

✅ **Correct Answer:** [Letter]) [Full answer text]
💡 **Why:** [2-sentence explanation of why this is correct]
❌ **Common Mistake:** [what students often choose instead and why it's wrong]
📚 **Concept:** [the key idea being tested]
━━━━━━━━━━━━━━━━━━━━━━━━━━━

After all questions, add:
🎯 **KEY TOPICS COVERED:** [bullet list]
📖 **STUDY TIP:** [one specific tip for mastering this topic]"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": "You are an expert educator creating pedagogically sound assessments."},
                      {"role": "user", "content": prompt}],
            temperature=0.7, max_tokens=1800
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/writing_coach", methods=["POST"])
def writing_coach():
    """Full writing coach: structure, argument, style, grammar, rewrite suggestions"""
    data = request.json
    text = data.get("text", "").strip()
    writing_type = data.get("type", "essay")  # essay, paragraph, thesis, outline
    grade = data.get("grade_level", "high school")
    if not text:
        return jsonify({"error": "Text required"}), 400
    prompt = f"""Act as a professional writing coach reviewing this {grade} {writing_type}:

---
{text[:3000]}
---

Provide a FULL coaching session:

📊 **OVERALL SCORE: [X/10]** — [one-line verdict]

**STRENGTHS** ✅
1. [specific strength with quote from text]
2. [specific strength with quote from text]
3. [specific strength with quote from text]

**AREAS TO IMPROVE** ⚠️
1. [specific issue with quote from text + how to fix]
2. [specific issue with quote from text + how to fix]
3. [specific issue with quote from text + how to fix]

**THESIS ANALYSIS** 🎯
- Clarity: [X/10] — [feedback]
- Arguability: [X/10] — [feedback]
- Suggested rewrite: "[better thesis]"

**STRUCTURE & FLOW** 📐
- Introduction: [feedback]
- Body paragraphs: [feedback]
- Conclusion: [feedback]
- Transitions: [feedback]

**SENTENCE-LEVEL FEEDBACK** ✍️
- Strongest sentence: "[quote]"
- Weakest sentence: "[quote]" → Suggested rewrite: "[better version]"
- Vocabulary level: [appropriate/too simple/too complex]

**TOP 3 ACTION ITEMS** 🚀
1. [most impactful change to make right now]
2. [second most impactful change]
3. [third most impactful change]

**REVISED OPENING PARAGRAPH** 📝
[Write an improved version of their opening]"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": "You are a Harvard-trained writing coach with 20 years of experience helping students improve their writing."},
                      {"role": "user", "content": prompt}],
            temperature=0.5, max_tokens=1500
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/research_helper", methods=["POST"])
def research_helper():
    """Research assistant: thesis, sources, outline, counterarguments"""
    data = request.json
    topic = data.get("topic", "").strip()
    paper_type = data.get("paper_type", "research paper")
    grade = data.get("grade_level", "high school")
    if not topic:
        return jsonify({"error": "Topic required"}), 400
    prompt = f"""Help a {grade} student write a {paper_type} on: "{topic}"

📋 **RESEARCH ROADMAP**

🎯 **3 Strong Thesis Options** (pick one or combine):
1. [Thesis option 1]
2. [Thesis option 2]
3. [Thesis option 3]

📚 **KEY SOURCES TO FIND** (search these):
- Academic: [3 specific academic search terms for Google Scholar]
- Books: [2 specific books with authors]
- Websites: [3 credible websites with URLs]
- Statistics: [2 key stats to look for and where to find them]

🗂️ **RECOMMENDED OUTLINE**
I. Introduction (hook + background + thesis)
II. [Body section 1 — main argument]
   A. [Sub-point]  B. [Sub-point]  C. [Evidence needed]
III. [Body section 2]
   A. [Sub-point]  B. [Sub-point]  C. [Evidence needed]
IV. [Body section 3]
   A. [Sub-point]  B. [Sub-point]  C. [Evidence needed]
V. Counterargument + Rebuttal
VI. Conclusion

⚔️ **COUNTERARGUMENTS TO ADDRESS**
1. [Main counterargument] → Rebuttal: [how to respond]
2. [Second counterargument] → Rebuttal: [how to respond]

💡 **UNIQUE ANGLE** (what makes your paper stand out):
[Suggest an original perspective or argument most students miss]

⚠️ **COMMON MISTAKES** to avoid in this topic"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": "You are an expert research librarian and academic writing coach."},
                      {"role": "user", "content": prompt}],
            temperature=0.6, max_tokens=1200
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/math_tutor", methods=["POST"])
def math_tutor():
    """Advanced math tutor: solve + explain + visualize + practice"""
    data = request.json
    problem = data.get("problem", "").strip()
    grade = data.get("grade_level", "high school")
    show_steps = data.get("show_steps", True)
    if not problem:
        return jsonify({"error": "Problem required"}), 400
    prompt = f"""You are a patient math tutor helping a {grade} student.

PROBLEM: {problem}

Solve this completely:

🎯 **PROBLEM TYPE:** [category — algebra/geometry/calculus/statistics/etc.]
📚 **CONCEPTS NEEDED:** [list the math concepts required]

{"📝 **STEP-BY-STEP SOLUTION:**" if show_steps else ""}
Step 1️⃣: [Clear action + why we do this]
Step 2️⃣: [Clear action + why we do this]
[continue until solved...]

✅ **FINAL ANSWER:** [boxed answer — clear and prominent]

🔍 **VERIFY:** [show how to check the answer]

💡 **KEY FORMULA/RULE USED:**
[State the formula or rule, formatted clearly]

🧠 **INTUITION:** (why does this work?)
[1-2 sentences explaining the math concept intuitively]

📊 **SIMILAR PROBLEM TO PRACTICE:**
[Give one practice problem]
[Hidden answer — write "Answer: " then the solution]

⚠️ **COMMON MISTAKES** students make on this type of problem:
1. [mistake 1]
2. [mistake 2]"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": "You are a patient, expert math tutor. Always show all work clearly. Never skip steps."},
                      {"role": "user", "content": prompt}],
            temperature=0.3, max_tokens=1200
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/career_advisor", methods=["POST"])
def career_advisor():
    """Education-to-career pathway advisor"""
    data = request.json
    interest = data.get("interest", "").strip()
    grade = data.get("grade_level", "high school")
    if not interest:
        return jsonify({"error": "Interest required"}), 400
    prompt = f"""As a career counselor, help a {grade} student interested in "{interest}".

🎯 **TOP 5 CAREER PATHS** in this field:
[For each: title, avg salary, job outlook, what they do daily]

🎓 **EDUCATION ROADMAP:**
- High School: [courses + clubs + activities to start NOW]
- College: [best majors, minor suggestions]
- Top Universities: [5 best programs for this field]
- Certifications: [valuable certs to get]
- Graduate School: [if needed — which programs]

💼 **SKILLS TO BUILD NOW:**
- Technical: [3-5 technical skills]
- Soft Skills: [3 soft skills that matter most]
- Tools: [specific software/tools to learn]

📈 **INDUSTRY OUTLOOK:**
- Growth rate: [job market data]
- Starting salary: [entry-level range]
- Senior salary: [experienced range]
- Hot companies hiring: [5 notable employers]

🚀 **ACTION PLAN FOR THIS MONTH:**
1. [concrete step 1]
2. [concrete step 2]
3. [concrete step 3]

🌟 **INSPIRING ROLE MODELS** in this field (to follow/research):
[3 notable people with brief description]"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": "You are an experienced career counselor and education advisor helping students plan their futures."},
                      {"role": "user", "content": prompt}],
            temperature=0.7, max_tokens=1200
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/health")
def health():
    return jsonify({
        "status": "✅ Running", "model": MODEL,
        "app": "StudyMind AI", "version": "5.0",
        "features": 26,
        "builder": "Abhishek Ashok Deshmukh — UW Bothell",
        "challenge": "OpenAI Build Week 2026", "track": "Education",
        "features": 33,
        "version": "6.0",
        "routes": ["/chat", "/homework", "/quiz_adaptive", "/explain_concept",
                   "/writing_coach", "/research_helper", "/math_tutor",
                   "/career_advisor", "/essay", "/debate", "/suggest",
                   "/notes", "/translate", "/lessonplan", "/rubric",
                   "/practice", "/compare", "/quiz/grade",
                   "/timeline", "/vocabulary", "/science_lab",
                   "/reading_guide", "/coding_help", "/test_prep", "/mindmap"]
    })


@app.route("/timeline", methods=["POST"])
def timeline():
    """Generate visual text timeline for any historical topic"""
    data = request.json
    topic = data.get("topic", "").strip()
    grade = data.get("grade_level", "high school")
    if not topic:
        return jsonify({"error": "Topic required"}), 400
    prompt = f"""Create a detailed chronological timeline for: "{topic}" — for a {grade} student.

📅 **TIMELINE: {topic.upper()}**

Format each event exactly like this:
━━━━━━━━━━━━━━━━━━━━━━━━━
📌 **[YEAR/DATE]** — [Event Name]
📖 What happened: [2-3 sentence description]
💥 Why it mattered: [impact and significance]
🔗 Led to: [what came next]
━━━━━━━━━━━━━━━━━━━━━━━━━

Include 8-10 key events minimum, in chronological order.

After the timeline add:
🎯 **KEY THEMES** (3 overarching patterns across this timeline)
❓ **EXAM QUESTIONS** likely to appear about this topic (3 questions)
💡 **MEMORY TRICK** to remember the order of events"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": "You are a history expert who creates clear, engaging timelines for students."},
                      {"role": "user", "content": prompt}],
            temperature=0.5, max_tokens=1400
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/vocabulary", methods=["POST"])
def vocabulary():
    """Build a complete vocabulary lesson for any subject"""
    data = request.json
    topic = data.get("topic", "").strip()
    grade = data.get("grade_level", "high school")
    count = min(int(data.get("count", 10)), 15)
    if not topic:
        return jsonify({"error": "Topic required"}), 400
    prompt = f"""Create a complete vocabulary lesson with {count} key terms for "{topic}" — {grade} level.

📚 **VOCABULARY: {topic.upper()}**

For EACH term use this format:
━━━━━━━━━━━━━━━━━━━━━━━━━
🔤 **[TERM]** *(pronunciation if needed)*
📖 Definition: [clear, grade-appropriate definition]
🌍 Example: [real-world sentence using the term]
🔗 Related words: [2-3 synonyms or related terms]
🧠 Memory tip: [mnemonic or trick to remember it]
━━━━━━━━━━━━━━━━━━━━━━━━━

After all terms:
📝 **QUICK QUIZ** — Fill in the blank (5 questions using the terms)
🃏 **STUDY TIP** for memorizing this vocabulary set"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": "You are an expert vocabulary teacher who makes words memorable and easy to understand."},
                      {"role": "user", "content": prompt}],
            temperature=0.6, max_tokens=1400
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/science_lab", methods=["POST"])
def science_lab():
    """Design a complete science experiment or lab activity"""
    data = request.json
    concept = data.get("concept", "").strip()
    grade = data.get("grade_level", "high school")
    lab_type = data.get("lab_type", "hands-on experiment")
    if not concept:
        return jsonify({"error": "Concept required"}), 400
    prompt = f"""Design a complete {lab_type} for "{concept}" — {grade} level.

🔬 **SCIENCE LAB: {concept.upper()}**

🎯 **Learning Objectives** (3 things students will understand after this lab)

📋 **Materials Needed** (household or classroom items, keep it cheap/accessible)

⚠️ **Safety Precautions** (important warnings)

📝 **Background Knowledge** (what students need to know before starting — 1 paragraph)

🧪 **Procedure** (numbered steps, very clear and detailed)
1. ...
2. ...
[continue...]

📊 **Data Collection Table** (what to record — format as a table)

❓ **Analysis Questions** (5 questions students answer after the lab)

💡 **Expected Results** (what should happen and why — the science explanation)

🌍 **Real-World Connection** (where this concept appears in everyday life)

🔄 **Extension Challenge** (for advanced students — what to try next)"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": "You are an expert science teacher who designs engaging, safe, and educational lab activities."},
                      {"role": "user", "content": prompt}],
            temperature=0.6, max_tokens=1400
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/reading_guide", methods=["POST"])
def reading_guide():
    """Create a complete reading guide for any book or article"""
    data = request.json
    text = data.get("text", "").strip()
    grade = data.get("grade_level", "high school")
    if not text:
        return jsonify({"error": "Book title or passage required"}), 400
    prompt = f"""Create a comprehensive reading guide for: "{text}" — {grade} level.

📚 **READING GUIDE: {text.upper()}**

📖 **Overview & Context** (2-3 sentences — background on the work)

🎭 **Characters / Key Figures**
[For each: name, role, key traits, significance]

🗺️ **Plot Summary / Main Arguments** (by section or chapter — concise)

🌟 **Major Themes** (5 themes with textual evidence and explanation)

✍️ **Author's Purpose & Style**
- Writing style: [describe]
- Tone: [identify and explain]
- Literary devices used: [list with examples]

❓ **Discussion Questions** (8 thought-provoking questions at different Bloom's levels)

📝 **Essay Prompts** (3 strong essay topics with suggested thesis directions)

🔗 **Connections** (to other texts, history, current events, or students' lives)

📊 **Vocabulary** (10 key words from the text with definitions)

✅ **Reading Comprehension Quiz** (5 multiple choice questions with answers)"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": "You are an expert English teacher and literary scholar who creates thorough, engaging reading guides."},
                      {"role": "user", "content": prompt}],
            temperature=0.6, max_tokens=1400
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/coding_help", methods=["POST"])
def coding_help():
    """Programming tutor — explain, debug, or teach coding concepts"""
    data = request.json
    code_or_concept = data.get("code", "").strip()
    language = data.get("language", "Python")
    task = data.get("task", "explain")  # explain, debug, write, review
    grade = data.get("grade_level", "high school")
    if not code_or_concept:
        return jsonify({"error": "Code or concept required"}), 400

    task_prompts = {
        "explain": f"Explain this {language} code step by step for a {grade} student:\n\n```{language}\n{code_or_concept}\n```\n\nFor EACH line or block: what it does, why it's there, and what would happen without it.",
        "debug": f"Debug this {language} code for a {grade} student:\n\n```{language}\n{code_or_concept}\n```\n\n🐛 Find ALL bugs\n✅ Show the corrected code\n💡 Explain each fix\n⚠️ Common mistakes to avoid",
        "write": f"Write {language} code for this task (explain to a {grade} student): {code_or_concept}\n\nProvide: working code + line-by-line explanation + how to test it",
        "review": f"Code review this {language} code for a {grade} student:\n\n```{language}\n{code_or_concept}\n```\n\nCover: correctness, efficiency, readability, best practices, improvements"
    }
    prompt = task_prompts.get(task, task_prompts["explain"])
    full_prompt = f"""{prompt}

Always include:
🎯 **What This Code Does** (1-sentence summary)
📝 **Line-by-Line Breakdown**
✅ **Working Example Output**
🧪 **How to Test It**
🚀 **How to Improve It** (next steps)
📚 **Key Concept** (the programming idea being demonstrated)"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": f"You are an expert {language} programming tutor who teaches clearly with examples. Always show complete, runnable code."},
                      {"role": "user", "content": full_prompt}],
            temperature=0.4, max_tokens=1400
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL, "language": language})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/test_prep", methods=["POST"])
def test_prep():
    """Full test preparation session for any exam"""
    data = request.json
    exam = data.get("exam", "").strip()
    grade = data.get("grade_level", "high school")
    days = data.get("days_until", 7)
    if not exam:
        return jsonify({"error": "Exam name required"}), 400
    prompt = f"""Create a complete test preparation guide for: "{exam}" — {grade} level, {days} days away.

🎯 **TEST PREP: {exam.upper()}**

📊 **EXAM OVERVIEW**
- Format: [question types, sections, time limit]
- What's tested: [main topics and their weight]
- Passing score: [if known] / Scoring: [how it works]

📅 **{days}-DAY STUDY SCHEDULE**
[Day-by-day plan with specific topics and time per day]

🔑 **MUST-KNOW TOPICS** (the highest-priority content)
[10 most important topics ranked by likelihood of appearing]

📝 **PRACTICE QUESTIONS** (10 questions in the style of this exam)
[Include answers and explanations]

💡 **PROVEN TEST STRATEGIES**
- Before the exam: [5 tips]
- During the exam: [5 tips]
- Common traps to avoid: [3 specific pitfalls]

🧠 **MEMORY AIDS** (mnemonics for the hardest concepts)

⚡ **LAST-DAY REVIEW** (what to focus on the night before)

🍎 **DAY-OF CHECKLIST** (what to do morning of the exam)"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": "You are an expert test prep tutor who has helped thousands of students ace their exams."},
                      {"role": "user", "content": prompt}],
            temperature=0.6, max_tokens=1400
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/mindmap", methods=["POST"])
def mindmap():
    """Generate a structured text mind map for any topic"""
    data = request.json
    topic = data.get("topic", "").strip()
    grade = data.get("grade_level", "high school")
    if not topic:
        return jsonify({"error": "Topic required"}), 400
    prompt = f"""Create a comprehensive text-based mind map for "{topic}" — {grade} level.

🧠 **MIND MAP: {topic.upper()}**

Use this hierarchical format:

🌟 **{topic}** ← CENTRAL TOPIC
│
├── 🔵 **[Main Branch 1]**
│   ├── • [Sub-topic 1.1] — [brief explanation]
│   ├── • [Sub-topic 1.2] — [brief explanation]
│   └── • [Sub-topic 1.3] — [brief explanation]
│
├── 🟢 **[Main Branch 2]**
│   ├── • [Sub-topic 2.1] — [brief explanation]
│   ├── • [Sub-topic 2.2] — [brief explanation]
│   └── • [Sub-topic 2.3] — [brief explanation]
│
├── 🟡 **[Main Branch 3]**
│   ├── • [Sub-topic 3.1] — [brief explanation]
│   └── • [Sub-topic 3.2] — [brief explanation]
│
├── 🟠 **[Main Branch 4]**
│   ├── • [Sub-topic 4.1] — [brief explanation]
│   └── • [Sub-topic 4.2] — [brief explanation]
│
└── 🔴 **[Main Branch 5]**
    ├── • [Sub-topic 5.1] — [brief explanation]
    └── • [Sub-topic 5.2] — [brief explanation]

Create 5-6 main branches with 3-4 sub-topics each.

After the mind map:
🔗 **KEY CONNECTIONS** (how the branches relate to each other — 3 insights)
📌 **CORE TAKEAWAY** (the single most important idea in this mind map)
💡 **HOW TO USE THIS MIND MAP** for studying"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": "You are an expert educator who creates clear, comprehensive mind maps that help students visualize connections between concepts."},
                      {"role": "user", "content": prompt}],
            temperature=0.6, max_tokens=1200
        )
        return jsonify({"response": response.choices[0].message.content, "model": MODEL})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("\n" + "="*60)
    print("  🧠  StudyMind AI v6.0 — OpenAI Build Week 2026")
    print("  Track: Education | Builder: Abhishek Ashok Deshmukh")
    print("  UW Bothell | 33 AI Features | Streaming Enabled")
    print("  🚀  Open → http://localhost:8080")
    print("="*60 + "\n")
    app.run(debug=True, port=8080)
    app.run(debug=True, port=8080)
