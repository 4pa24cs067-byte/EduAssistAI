import hashlib
from voice import transcribe
from tts import listen_button
import streamlit as st
from pdf_utils import extract_text_from_pdf
from chunker import split_into_chunks
from retriever import SimpleRetriever
from llm import answer_question, generate_study_material, extract_questions, solve_question

st.set_page_config(page_title="EduAssist AI", page_icon="🎓")

st.title("🎓 EduAssist AI")
st.caption("Generative AI Student Academic Assistant")
st.caption("Answers are generated from your uploaded notes. Please verify them using the cited pages.")
# Sidebar: upload and settings
st.sidebar.header("1. Upload your notes")
uploaded = st.sidebar.file_uploader("Choose a PDF", type="pdf")
top_k = st.sidebar.slider("Passages to retrieve", 1, 5, 3)
language = st.sidebar.selectbox(
    "Answer language",
    ["English", "Malayalam", "Kannada", "Hindi", "Tamil", "Telugu","Arabic"],
)
LANG_CODES = {
    "English": "en-IN", "Malayalam": "ml-IN", "Kannada": "kn-IN",
    "Hindi": "hi-IN", "Tamil": "ta-IN", "Telugu": "te-IN", "Arabic": "ar-SA",
}
# Process the PDF once and remember the result
if uploaded is not None:
    if st.session_state.get("file_name") != uploaded.name:
        with st.spinner("Reading PDF and building the search index..."):
            pages = extract_text_from_pdf(uploaded)
            chunks = split_into_chunks(pages)
            st.session_state["retriever"] = SimpleRetriever(chunks)
            st.session_state["file_name"] = uploaded.name
            st.session_state["stats"] = (len(pages), len(chunks))
            st.session_state["messages"] = []

if "retriever" not in st.session_state:
    st.info("Upload a text-based PDF in the sidebar to begin.")
    st.stop()

n_pages, n_chunks = st.session_state["stats"]
st.sidebar.success(f"{st.session_state['file_name']}\n\n{n_pages} pages, {n_chunks} chunks")

# Show earlier chat messages
for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat box
question = st.chat_input("Ask a question about your notes")
if question:
    st.session_state["messages"].append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    results = st.session_state["retriever"].search(question, top_k=top_k)
    if results:
        with st.spinner("Writing the answer..."):
            answer = answer_question(question, results, language)
        answer += "\n\n---\n**Sources:** " + ", ".join(f"Page {r['page']}" for r in results)
    else:
        answer = "I couldn't find anything relevant. Try different words."

    st.session_state["messages"].append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.markdown(answer)
        
# Study tools in the sidebar
st.sidebar.header("2. Study tools")
topic = st.sidebar.text_input("Topic (optional)", placeholder="e.g. A* search")
kind = st.sidebar.radio("Create", ["Summary", "Short notes", "MCQs"])
if st.sidebar.button("Generate"):
    retriever = st.session_state["retriever"]
    if topic.strip():
        picked = retriever.search(topic, top_k=5)
    else:
        picked = retriever.chunks[:8]
    text = "\n\n".join(p["text"] for p in picked)[:6000]
    with st.spinner(f"Creating {kind.lower()}..."):
        material = generate_study_material(kind, text, language)
    st.subheader(f"{kind}" + (f": {topic}" if topic.strip() else ""))
    st.markdown(material)
    listen_button(material, key="material", lang=LANG_CODES.get(language, "en-IN"))

    
# Question paper solver
st.sidebar.header("3. Question paper solver")
paper = st.sidebar.file_uploader("Upload a question paper (PDF)", type="pdf", key="paper")
if paper is not None and st.sidebar.button("Solve paper"):
    with st.spinner("Reading the question paper..."):
        paper_pages = extract_text_from_pdf(paper)
        paper_text = "\n".join(p["text"] for p in paper_pages)[:20000]
        questions = extract_questions(paper_text)
    
    st.header("Question paper solutions")
    if not questions:
            st.error("No questions were found. This paper may be a scanned PDF. Please upload a text-based PDF.")
    for q in questions:
        marks = int(q.get("marks", 5))
        found = st.session_state["retriever"].search(q["question"], top_k=4)
        with st.expander(f"Q{q['no']} ({marks} marks): {q['question'][:110]}"):
            if found:
                q_text = q["question"] if language == "English" else (
                    f"{q['question']}\n\n(Write the full answer in {language}.)"
                )
                answer = solve_question(q_text, marks, found)
                st.markdown(answer)
                listen_button(
                    answer,
                    key=f"qp{q['no']}",
                    lang=LANG_CODES.get(language, "en-IN"),
                )
                st.caption("Sources: " + ", ".join(f"Page {r['page']}" for r in found))
            else:
                st.write("Not covered in the uploaded notes.")

                # Voice assistant

st.divider()
st.header("4. Voice assistant")
audio = st.audio_input("Click the mic, ask a question in English, then stop")

if audio is not None:
    audio_id = hashlib.md5(audio.getvalue()).hexdigest()
    if st.session_state.get("last_audio") != audio_id:
        st.session_state["last_audio"] = audio_id
        with st.spinner("Listening..."):
            spoken = transcribe(audio)
        st.session_state["voice_q"] = spoken
        if "retriever" in st.session_state and spoken:
            found = st.session_state["retriever"].search(spoken, top_k=4)
            if found:
                q_text = spoken if language == "English" else (
                    f"{spoken}\n\n(Write the full answer in {language}.)"
                )
                st.session_state["voice_a"] = solve_question(q_text, 5, found)
            else:
                st.session_state["voice_a"] = "Not covered in the uploaded notes."
            st.session_state["voice_lang"] = language
        else:
            st.session_state["voice_a"] = "Please upload your notes first."
            st.session_state["voice_lang"] = "English"

if st.session_state.get("voice_q"):
    st.write(f"**You asked:** {st.session_state['voice_q']}")
    st.markdown(st.session_state["voice_a"])
    listen_button(
        st.session_state["voice_a"],
        key="voice",
        lang=LANG_CODES.get(st.session_state.get("voice_lang", "English"), "en-IN"),
    )