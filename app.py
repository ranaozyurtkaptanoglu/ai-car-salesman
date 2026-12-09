# Streamlit Cloud'un sqlite3 surumu eski oldugu icin (yalnizca bulutta calisir)
try:
    __import__("pysqlite3")
    import sys
    sys.modules["sqlite3"] = sys.modules.pop("pysqlite3")
except ImportError:
    pass

import os
import streamlit as st
import chromadb
from openai import OpenAI
from gtts import gTTS
from io import BytesIO
from dotenv import load_dotenv
from dotenv import load_dotenv
load_dotenv() # .env dosyasindaki anahtari oku
load_dotenv() # .env dosyasindaki anahtari oku

# PAGE CONFIG
st.set_page_config(
    page_title="AI Car Salesman",
    page_icon="🚗",
    layout="wide"
)

# API SETUP
API_KEY = os.getenv("OPENROUTER_API_KEY")

if not API_KEY:
    st.error("OPENROUTER_API_KEY not found. Check your .env file.")
    st.stop()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=API_KEY
)

# CHROMADB SETUP
try:
    db = chromadb.PersistentClient(path="./cars_db")
    col = db.get_collection("car_data")
except Exception as e:
    st.error(f"ChromaDB Error: {e}")
    st.stop()


def chat_with_cars(query):

    # 1. RETRIEVE
    results = col.query(
        query_texts=[query],
        n_results=3
    )

    context = "\n".join(results["documents"][0])

    # 2. PROMPT
    prompt = f"""
You are a professional Car Salesman.

Use ONLY the information in the context.
Do not invent car specifications or prices.

Be concise and helpful.
Format your answer using:
- Headings
- Bold text
- Bullet points

Context:
{context}

Customer Question:
{query}
"""

    # 3. GENERATE
    response = client.chat.completions.create(
        model="nvidia/nemotron-3-ultra-550b-a55b:free",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    answer = response.choices[0].message.content

    # 4. TEXT TO SPEECH
    audio = None

    try:
        clean_text = answer.replace("#", "").replace("*", "")

        audio_buffer = BytesIO()

        tts = gTTS(clean_text, lang="en")
        tts.write_to_fp(audio_buffer)

        audio = audio_buffer.getvalue()

    except Exception as e:
        st.warning(f"Audio generation failed: {e}")

    return answer, audio


# USER INTERFACE
st.title("🚗 AI Car Salesman")
st.caption("Your intelligent car shopping assistant")

st.divider()

# SIDEBAR
with st.sidebar:
    st.header("Car Database")
    st.success("ChromaDB Connected")

    st.write(f"Available cars: {col.count()}")

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# SESSION STATE
if "messages" not in st.session_state:
    st.session_state.messages = []

# DISPLAY CHAT HISTORY
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("audio"):
            st.audio(
                message["audio"],
                format="audio/mp3"
            )

# CHAT INPUT
query = st.chat_input("Ask me about cars...")

if query:

    # USER MESSAGE
    st.session_state.messages.append({
        "role": "user",
        "content": query
    })

    with st.chat_message("user"):
        st.markdown(query)

    # AI RESPONSE
    with st.chat_message("assistant"):

        with st.spinner("Searching cars and thinking..."):

            try:
                answer, audio = chat_with_cars(query)

                st.markdown(answer)

                if audio:
                    st.audio(audio, format="audio/mp3")

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "audio": audio
                })

            except Exception as e:
                st.error(f"Error: {e}")
                
