
import streamlit as st
import streamlit.components.v1 as components
import json
from google import genai
from google.genai import types

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="DocuEase AI",
    page_icon="📄",
    layout="wide"
)

st.markdown("""
<style>
.main {
    background-color: #f7f8fc;
}
.block-container {
    padding-top: 2rem;
    max-width: 1100px;
}
.hero {
    background: linear-gradient(120deg,#263b80,#7565c9);
    padding: 30px;
    border-radius: 18px;
    color: white;
    margin-bottom: 25px;
}
.hero h1 {
    color: white;
    font-size: 38px;
}
.hero p {
    color: #eeeeff;
    font-size: 17px;
}
div[data-testid="stMetric"] {
    background: white;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}
section[data-testid="stSidebar"] {
    background: #f0f1fa;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <h1>📄 DocuEase AI</h1>
    <p>Understand every document. Never miss what matters.</p>
    <p>AI-powered multilingual document assistant.</p>
</div>
""", unsafe_allow_html=True)

st.info(
    "Upload an official document and understand "
    "its important information in your own language."
)

# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.title("⚙️ Settings")

    api_key = st.text_input(
        "Gemini API Key",
        type="password",
        help="Your API key is used for document analysis."
    )

    language = st.selectbox(
        "Choose your language",
        [
            "English",
            "Tamil",
            "Hindi",
            "French",
            "Spanish",
            "German",
            "Malayalam",
            "Telugu",
            "Kannada",
            "Japanese",
            "Korean",
            "Arabic"
        ]
    )

    st.divider()

    st.markdown("### About DocuEase")
    st.write(
        "Helping students and local communities "
        "understand complicated official documents."
    )

    st.caption("Your uploaded document is kept in the current app session.")

# ---------------- DOCUMENT UPLOAD ----------------

st.subheader("📤 Upload Your Document")

uploaded_file = st.file_uploader(
    "Upload a PDF or document photograph",
    type=["pdf", "png", "jpg", "jpeg", "webp"]
)

if uploaded_file:
    file_bytes = uploaded_file.getvalue()

    if len(file_bytes) > 20 * 1024 * 1024:
        st.error("File size must be below 20 MB.")
        st.stop()

    if uploaded_file.name.lower().endswith(".pdf"):
        mime_type = "application/pdf"
    elif uploaded_file.name.lower().endswith(".png"):
        mime_type = "image/png"
    elif uploaded_file.name.lower().endswith(".webp"):
        mime_type = "image/webp"
    else:
        mime_type = "image/jpeg"

    st.success("Document uploaded successfully!")

    if mime_type.startswith("image/"):
        st.image(file_bytes, caption="Uploaded document", width="stretch")

    if mime_type == "application/pdf":
        st.caption("PDF uploaded. Gemini will read its pages.")

    consent = st.checkbox(
        "I agree to send this document to Gemini AI for analysis."
    )

    # ---------------- AI ANALYSIS ----------------

    if st.button(
        "✨ Analyze My Document",
        type="primary",
        use_container_width=True
    ):

        if not api_key:
            st.error("Please enter your Gemini API key.")
            st.stop()

        if not consent:
            st.warning("Please provide consent before analysis.")
            st.stop()

        client = genai.Client(api_key=api_key)

        document_part = types.Part.from_bytes(
            data=file_bytes,
            mime_type=mime_type
        )

        prompt = f"""
You are DocuEase AI, a responsible document assistant.

Read the complete uploaded document.

Explain it in {language}.

Return ONLY valid JSON with these fields:

{{
 "document_type": "Type of document",
 "summary": "Simple explanation",
 "key_facts": [
  {{
   "category": "Deadline, Amount, Obligation or Consequence",
   "detail": "Explanation",
   "quote": "Exact original sentence",
   "page": "Page number or unknown"
  }}
 ],
 "checklist": [
  "Action the reader must complete"
 ],
 "risk_warnings": [
  {{
   "term": "Potentially risky term",
   "reason": "Why it needs attention",
   "quote": "Exact original sentence",
   "page": "Page number or unknown"
  }}
 ],
 "professional_help": "When the reader should ask a professional"
}}

IMPORTANT RULES:

1. Use only information found in the document.
2. Never invent deadlines, amounts or obligations.
3. Quote exact sentences from the original document.
4. Give page numbers only when identifiable.
5. If information is missing, say:
   "The document doesn't say."
6. Explain complicated language in simple words.
7. Identify unusual or one-sided conditions carefully.
8. Do not claim that a term is illegal without evidence.
9. If the document is unclear, mention it.
10. Translate explanations into {language}, but keep original
    quotations in their original language.
"""

        with st.spinner("🤖 AI is reading your document..."):

            try:
                response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=[document_part, prompt],
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json"
                    )
                )

                result = json.loads(response.text)

                st.session_state.analysis = result
                st.session_state.document_part = document_part
                st.session_state.language = language
                st.session_state.api_key = api_key
                st.session_state.chat_history = []

                st.success("Document analysis completed!")

            except json.JSONDecodeError:
                st.error("AI returned an invalid response. Please try again.")

            except Exception as e:
                st.error("Analysis failed. Check your API key and internet.")
                st.code(str(e))

# ---------------- DISPLAY RESULTS ----------------

if "analysis" in st.session_state:

    data = st.session_state.analysis

    st.divider()
    st.header("📊 Document Analysis")

    st.subheader("📁 Document Type")
    st.write(data.get("document_type", "Not identified"))

    st.subheader("📝 Simple Summary")
    st.write(data.get("summary", "The document doesn't say."))

    facts = data.get("key_facts", [])

    deadlines = sum(
        1 for f in facts
        if "deadline" in f.get("category", "").lower()
    )

    amounts = sum(
        1 for f in facts
        if "amount" in f.get("category", "").lower()
    )

    obligations = sum(
        1 for f in facts
        if "obligation" in f.get("category", "").lower()
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Deadlines", deadlines)
    col2.metric("Amounts", amounts)
    col3.metric("Obligations", obligations)

    # KEY FACTS

    st.divider()
    st.subheader("📌 Important Information")

    if facts:
        for i, fact in enumerate(facts):
            with st.expander(
                f"{fact.get('category', 'Important detail')} - {i+1}"
            ):
                st.write(fact.get("detail", ""))
                st.markdown("**Original document quotation:**")
                st.info(fact.get("quote", "No quotation available"))
                st.caption("Page: " + str(fact.get("page", "Unknown")))
    else:
        st.write("The document doesn't say.")

    # CHECKLIST

    st.divider()
    st.subheader("✅ Your Next Steps")

    checklist = data.get("checklist", [])

    if checklist:
        for i, task in enumerate(checklist):
            st.checkbox(task, key=f"task_{i}")
    else:
        st.write("No specific next steps identified.")

    # RISK WARNINGS

    st.divider()
    st.subheader("⚠️ Important Warnings")

    warnings = data.get("risk_warnings", [])

    if warnings:
        for warning in warnings:
            with st.expander(
                "⚠️ " + warning.get("term", "Review this term")
            ):
                st.write(warning.get("reason", ""))
                st.markdown("**Document quotation:**")
                st.info(warning.get("quote", "No quotation available"))
                st.caption("Page: " + str(warning.get("page", "Unknown")))
    else:
        st.success("No specific unusual terms were identified by the AI. This does not guarantee that the document is risk-free.")

    # PROFESSIONAL HELP

    st.divider()
    st.subheader("👩‍⚖️ When to Ask for Help")
    st.write(data.get("professional_help", ""))

    # ---------------- DOCUMENT CHATBOT ----------------

    st.divider()
    st.header("💬 Ask Your Document")

    st.write(
        "Ask questions about the uploaded document. "
        "Answers must be supported by its contents."
    )

    for message in st.session_state.get("chat_history", []):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input("Ask something about your document...")

    if question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.write(question)

        chat_prompt = f"""
        Answer the user's question using ONLY the uploaded document.

        User question: {question}

        Language: {st.session_state.language}

        RULES:
        - Quote the exact sentence supporting your answer.
        - Mention the page number if identifiable.
        - Never invent information.
        - If the document does not contain the answer, say:
          "The document doesn't say."
        - Do not provide unsupported legal, medical or financial advice.
        """

        with st.chat_message("assistant"):

            with st.spinner("Finding the answer..."):

                try:
                    client = genai.Client(
                        api_key=st.session_state.api_key
                    )

                    answer = client.models.generate_content(
                        model="gemini-3.8-flash",
                        contents=[
                            st.session_state.document_part,
                            chat_prompt
                        ]
                    )

                    st.markdown(answer.text)

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": answer.text
                    })

                except Exception as e:
                    st.error("Unable to answer. Please try again.")
                    st.code(str(e))

    # ---------------- DOWNLOAD REPORT ----------------

    st.divider()
    st.subheader("📥 Download Your Report")

    report = json.dumps(
        data,
        indent=4,
        ensure_ascii=False
    )

    st.download_button(
        "Download Analysis (JSON)",
        data=report,
        file_name="DocuEase_Report.json",
        mime="application/json",
        use_container_width=True
    )

    st.caption(
        "Clear your session when finished to remove "
        "the document and analysis from this app session."
    )

    if st.button("🗑️ Clear Document and Analysis"):
        for key in [
            "analysis",
            "document_part",
            "language",
            "api_key",
            "chat_history"
        ]:
            st.session_state.pop(key, None)

        st.rerun()

# ---------------- FOOTER ----------------

st.divider()

st.markdown("""
<div style="text-align:center; padding:15px;">
    <h3>DocuEase AI</h3>
    <p>Making important documents easier for everyone.</p>
    <p style="font-size:12px;color:gray;">
    This application provides general information only.
    It is not legal, financial or medical advice.
    Consult a qualified professional for important decisions.
    </p>
    <p style="font-size:12px;color:gray;">
    Built for Edvinci AI Hackathon 2026 | AI for Local Communities
    </p>
</div>
""", unsafe_allow_html=True)
