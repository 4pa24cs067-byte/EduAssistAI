import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = "openai/gpt-oss-120b"


def answer_question(question, passages, language="English"):
    """Writes an answer using only the retrieved passages from the student's notes."""
    context = ""
    for p in passages:
        context += f"[Page {p['page']}]\n{p['text']}\n\n"

    prompt = (
        "You are EduAssist AI, a helpful study assistant. "
        "Answer the student's question using ONLY the notes below. "
        "If the notes do not contain the answer, say so clearly. "
        f"Write the answer in {language}. "
        "Mention the page numbers you used, like (Page 2).\n\n"
        f"NOTES:\n{context}\n"
        f"QUESTION: {question}"
    )
    reply = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    return reply.choices[0].message.content

def generate_study_material(kind, passages_text, language="English"):
    """Creates a summary, short notes, or MCQs from the student's notes."""
    instructions = {
        "Summary": "Write a clear summary in one or two short paragraphs.",
        "Short notes": "Write short revision notes as 8 to 10 bullet points, with a bold heading for each topic.",
        "MCQs": (
            "Create 5 multiple-choice questions. For each question give four options "
            "(A, B, C, D), then write 'Answer: X' and a one-line explanation."
        ),
    }
    prompt = (
        "You are EduAssist AI, a study assistant. Use ONLY the notes below. "
        f"{instructions[kind]} Write in {language}.\n\n"
        f"NOTES:\n{passages_text}"
    )
    reply = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    return reply.choices[0].message.content

import json


def extract_questions(paper_text):
    """Reads a question paper and returns every sub-question with its own marks."""
    prompt = (
        "Below is the text of a university question paper. "
        "List EVERY sub-question separately, so 'Q5 a' and 'Q5 b' are two different items. "
        "Never merge parts a, b or c into one item. "
        "Give each item its own marks. If marks are shown only for the whole question, "
        "divide them equally between its parts. If no marks are shown, use 10. "
        "Remove tags like 'L2', 'CO3' or 'COS' from the question text. "
        "Return ONLY a JSON list, with no other text. "
        'Each item must look like {"no": "5a", "question": "...", "marks": 10}. '
        "Keep the question text exactly as written.\n\n"
        f"PAPER:\n{paper_text}"
    )
    last_text = ""
    for attempt in range(3):
        reply = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=6000,
        )
        last_text = (reply.choices[0].message.content or "").strip()
        text = last_text.replace("```json", "").replace("```", "").strip()
        start, end = text.find("["), text.rfind("]")
        if start != -1 and end != -1:
            try:
                return json.loads(text[start:end + 1])
            except json.JSONDecodeError:
                pass
    raise ValueError("Could not read questions. The model replied: " + last_text[:300])

def solve_question(question, marks, passages):
    """Writes an exam answer from the student's notes. Longer answers for more marks."""
    if marks <= 2:
        style = "Write 2 to 3 lines."
    elif marks <= 5:
        style = "Write one short paragraph with the key points, about 120 words."
    else:
        style = ("Write a detailed answer of about 250 words with a short introduction, "
                 "key points with headings or bullets, and a one-line conclusion.")
    context = ""
    for p in passages:
        context += f"[{p.get('file', 'notes')}, Page {p['page']}]\n{p['text']}\n\n"
    prompt = (
        "You are EduAssist AI. Answer this exam question using ONLY the notes below. "
        "If the notes do not cover it, say 'Not covered in the uploaded notes.' "
        f"{style}\n\nNOTES:\n{context}\nQUESTION ({marks} marks): {question}"
    )
    reply = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1500,
    )
    return (reply.choices[0].message.content or "").strip()