
import streamlit as st
import google.generativeai as genai
from pypdf import PdfReader
from docx import Document
import io
import os

st.set_page_config(page_title="AI Study Assistant", page_icon="📚", layout="wide")

st.title("📚 AI Study Assistant")
st.write("Upload your documents and use AI to understand and study them.")

# API configuration
try:
    API_KEY = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    API_KEY = os.getenv("GEMINI_API_KEY", "")

if not API_KEY:
    st.error("Please configure GEMINI_API_KEY in Streamlit Secrets.")
    st.stop()

genai.configure(api_key=API_KEY)
model = genai.GenerativeModel("gemini-3.5-flash-lite")

# Extract document text
def extract_text(file):
    name = file.name.lower()
    data = file.getvalue()

    if name.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(data))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    elif name.endswith(".docx"):
        doc = Document(io.BytesIO(data))
        return "\n".join(p.text for p in doc.paragraphs)

    elif name.endswith((".txt", ".md")):
        return data.decode("utf-8", errors="ignore")

    return ""

# Sidebar
st.sidebar.header("📂 Upload Sources")

uploaded_files = st.sidebar.file_uploader(
    "Upload PDF, DOCX, TXT or MD",
    type=["pdf", "docx", "txt", "md"],
    accept_multiple_files=True
)

sources = {}

if uploaded_files:
    for file in uploaded_files:
        try:
            text = extract_text(file)
            if text.strip():
                sources[file.name] = text
        except Exception as e:
            st.sidebar.error(f"{file.name}: {e}")

if sources:
    st.sidebar.success(f"{len(sources)} source(s) loaded")

    selected_source = st.sidebar.selectbox(
        "Select a source",
        list(sources.keys())
    )

    st.sidebar.caption(f"Selected: {selected_source}")

    context = "\n\n".join(
        f"SOURCE: {name}\n{content[:15000]}"
        for name, content in sources.items()
    )
else:
    context = ""

# AI response function
def generate_answer(task):
    prompt = f"""
    You are an intelligent study assistant.

    Use the following uploaded documents as your main source.
    Cite the filename when using information.
    If information is unavailable, say so instead of inventing it.

    DOCUMENTS:
    {context[:25000]}

    TASK:
    {task}
    """

    response = model.generate_content(prompt)
    return response.text

# Main tabs
chat_tab, study_tab, notes_tab = st.tabs(
    ["💬 AI Chat", "🧠 Study Tools", "📝 Notes"]
)

with chat_tab:
    st.header("Chat with your documents")

    question = st.chat_input("Ask a question about your documents...")

    if question:
        if not context:
            st.warning("Please upload a document first.")
        else:
            with st.spinner("AI is thinking..."):
                try:
                    answer = generate_answer(question)
                    st.markdown("### Answer")
                    st.markdown(answer)
                except Exception as e:
                    st.error(f"Error: {e}")

with study_tab:
    st.header("Study Material Generator")

    if not context:
        st.info("Upload documents to use these tools.")
    else:
        if st.button("Generate Summary"):
            with st.spinner("Creating summary..."):
                try:
                    st.markdown(generate_answer(
                        "Create a clear summary with headings and important points."
                    ))
                except Exception as e:
                    st.error(str(e))

        if st.button("Create Study Guide"):
            with st.spinner("Creating study guide..."):
                try:
                    st.markdown(generate_answer(
                        "Create a student-friendly study guide with definitions and examples."
                    ))
                except Exception as e:
                    st.error(str(e))

        if st.button("Generate Flashcards"):
            with st.spinner("Creating flashcards..."):
                try:
                    st.markdown(generate_answer(
                        "Create 10 question-and-answer flashcards."
                    ))
                except Exception as e:
                    st.error(str(e))

        if st.button("Generate Quiz"):
            with st.spinner("Creating quiz..."):
                try:
                    st.markdown(generate_answer(
                        "Create a 10-question multiple-choice quiz with an answer key."
                    ))
                except Exception as e:
                    st.error(str(e))

        if st.button("Create Mind Map"):
            with st.spinner("Creating mind map outline..."):
                try:
                    st.code(generate_answer(
                        "Create a Mermaid mindmap diagram. Return valid Mermaid code only."
                    ), language="mermaid")
                except Exception as e:
                    st.error(str(e))

with notes_tab:
    st.header("My Study Notes")
    notes = st.text_area("Write your notes here", height=250)

    st.download_button(
        "Download Notes",
        data=notes,
        file_name="study_notes.txt"
    )

st.divider()
st.caption("AI Study Assistant | Verify important information against your original documents.")
