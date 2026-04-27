import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
import os

from prompt_templates import (
    build_tutor_prompt,
    build_simpler_prompt,
    build_quiz_prompt
)

load_dotenv()

st.set_page_config(
    page_title="AI Tutor",
    page_icon="📘",
    layout="wide"
)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ---------- Session State ----------
if "avatar_state" not in st.session_state:
    st.session_state.avatar_state = "idle"

if "answer" not in st.session_state:
    st.session_state.answer = ""

if "pending_question" not in st.session_state:
    st.session_state.pending_question = ""

if "pending_level" not in st.session_state:
    st.session_state.pending_level = "Beginner"

if "last_topic" not in st.session_state:
    st.session_state.last_topic = ""

if "simpler_answer" not in st.session_state:
    st.session_state.simpler_answer = ""

if "quiz_answer" not in st.session_state:
    st.session_state.quiz_answer = ""


# ---------- Avatar Function ----------
def get_avatar_path(state):
    paths = {
        "idle": "assets/idle.png",
        "thinking": "assets/thinking.png",
        "happy": "assets/happy.png",
        "confused": "assets/confused.png",
    }
    return paths.get(state, "assets/idle.png")


# ---------- Page ----------
st.title("📘 AI Tutor")
st.caption("Your personal AI teacher with an interactive avatar.")

left, right = st.columns([1, 2])


# ---------- Left: Avatar ----------
with left:
    st.subheader("AI Tutor Avatar")

    avatar_path = get_avatar_path(st.session_state.avatar_state)

    if os.path.exists(avatar_path):
        st.image(avatar_path, width=280)
    else:
        st.warning(f"Avatar image not found: {avatar_path}")

    if st.session_state.avatar_state == "idle":
        st.info("Ready to teach.")
    elif st.session_state.avatar_state == "thinking":
        st.info("Thinking...")
    elif st.session_state.avatar_state == "happy":
        st.success("Explanation ready!")
    elif st.session_state.avatar_state == "confused":
        st.error("Something went wrong.")


# ---------- Right: Input ----------
with right:
    st.subheader("Ask your question")

    question = st.text_area(
        "Enter your question:",
        placeholder="For example: What is machine learning?"
    )

    level = st.selectbox(
        "Choose difficulty level:",
        ["Beginner", "Intermediate", "Advanced"]
    )

    col1, col2 = st.columns(2)

    with col1:
        start_clicked = st.button("Start Learning")

    with col2:
        reset_clicked = st.button("Reset")

    if reset_clicked:
        st.session_state.avatar_state = "idle"
        st.session_state.answer = ""
        st.session_state.pending_question = ""
        st.session_state.pending_level = "Beginner"
        st.session_state.last_topic = ""
        st.session_state.simpler_answer = ""
        st.session_state.quiz_answer = ""
        st.rerun()

    if start_clicked:
        if question.strip():
            st.session_state.avatar_state = "thinking"
            st.session_state.pending_question = question
            st.session_state.pending_level = level
            st.session_state.last_topic = question
            st.session_state.answer = ""
            st.session_state.simpler_answer = ""
            st.session_state.quiz_answer = ""
            st.rerun()
        else:
            st.warning("Please enter a question first.")


# ---------- AI Main Request ----------
if st.session_state.avatar_state == "thinking" and st.session_state.pending_question:
    prompt = build_tutor_prompt(
        st.session_state.pending_question,
        st.session_state.pending_level
    )

    try:
        with st.spinner("AI is teaching..."):
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert AI tutor. Explain clearly and teach step by step."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

        st.session_state.answer = response.choices[0].message.content
        st.session_state.avatar_state = "happy"
        st.rerun()

    except Exception as e:
        st.session_state.answer = f"Technical error: {e}"
        st.session_state.avatar_state = "confused"
        st.rerun()


# ---------- Answer Display ----------
if st.session_state.answer:
    st.markdown("---")

    if st.session_state.avatar_state == "confused":
        st.error("AI service unavailable or API quota exceeded.")
        st.caption(st.session_state.answer)

    else:
        st.subheader("📖 Explanation")
        st.write(st.session_state.answer)

        st.markdown("---")
        st.subheader("🎯 Continue Learning")

        col3, col4 = st.columns(2)

        with col3:
            if st.button("Explain More Simply"):
                simpler_prompt = build_simpler_prompt(st.session_state.last_topic)

                try:
                    with st.spinner("Simplifying..."):
                        response = client.chat.completions.create(
                            model="gpt-4o-mini",
                            messages=[
                                {
                                    "role": "system",
                                    "content": "You are a patient beginner-friendly teacher."
                                },
                                {
                                    "role": "user",
                                    "content": simpler_prompt
                                }
                            ]
                        )

                    st.session_state.simpler_answer = response.choices[0].message.content

                except Exception as e:
                    st.session_state.simpler_answer = f"Unable to simplify explanation: {e}"

        with col4:
            if st.button("Quiz Me"):
                quiz_prompt = build_quiz_prompt(st.session_state.last_topic)

                try:
                    with st.spinner("Creating quiz..."):
                        response = client.chat.completions.create(
                            model="gpt-4o-mini",
                            messages=[
                                {
                                    "role": "system",
                                    "content": "You are an educational quiz generator."
                                },
                                {
                                    "role": "user",
                                    "content": quiz_prompt
                                }
                            ]
                        )

                    st.session_state.quiz_answer = response.choices[0].message.content

                except Exception as e:
                    st.session_state.quiz_answer = f"Unable to generate quiz: {e}"


# ---------- Extra Results ----------
if st.session_state.simpler_answer:
    st.markdown("---")
    st.subheader("🧠 Simpler Explanation")
    st.write(st.session_state.simpler_answer)

if st.session_state.quiz_answer:
    st.markdown("---")
    st.subheader("📝 Quiz")
    st.write(st.session_state.quiz_answer)