# EduAssist AI: Generative AI Student Academic Assistant

EduAssist AI lets students upload PDF study notes, ask questions about them,
and get AI-written answers with page references (RAG). It also creates
summaries, short notes and MCQs, and solves previous year question papers
from the student's own notes. Answers can be written in many languages,
including English, Malayalam, Kannada, Hindi, Tamil, Telugu and Arabic.

## Features
- Upload PDF notes and extract their text
- Ask questions and get answers with page sources (RAG)
- Summary, short notes and MCQs, on a topic or the whole document
- Question paper solver: answers each question according to its marks
- Multiple answer languages

## How it works
PDF upload -> text extraction (PyPDF) -> chunking -> TF-IDF vector index ->
cosine-similarity retrieval -> Groq LLM writes the answer from the retrieved notes.

Question paper solver: the student uploads a question paper PDF. The app
extracts each question and its marks, retrieves matching passages from the
notes, and writes a marks-based answer with page references. If the notes do
not cover a question, the app says so instead of inventing an answer.

## Setup
1. Install Python 3.12 or newer.
2. Create and activate a virtual environment:
   python -m venv venv
   .\venv\Scripts\Activate.ps1
3. Install libraries:
   python -m pip install -r requirements.txt
4. Create a file named `.env` containing:
   GROQ_API_KEY=your_key_here
5. Run the app:
   python -m streamlit run app.py

## Files
- app.py: the Streamlit web page
- pdf_utils.py: reads text from PDFs
- chunker.py: splits text into overlapping chunks
- retriever.py: TF-IDF vector search
- llm.py: Groq answers, summaries, short notes, MCQs and question paper solving

## Limitations
- Works only with text-based PDFs (no OCR yet)
- Search uses word matching (TF-IDF), not neural embeddings
- Questions should be asked in English; answers can be in other languages
- The index is rebuilt each time the app restarts
- Diagrams and numerical problems may not be solved correctly
- Answers depend on the uploaded notes, so students should verify them

## Future work
Semantic embeddings, multiple note PDFs, saved index, OCR for scanned PDFs,
repeated-topic analysis across several years of papers, translate-first
questions in regional languages.