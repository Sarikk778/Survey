# -*- coding: utf-8 -*-
"""
Social Media Psychology Survey - Streamlit Version
Run: streamlit run sardor_streamlit.py
"""

import streamlit as st
import json
import os
from datetime import datetime

# ------------------ DATA ------------------

VERSION_FLOAT = 1.1

FIXED_STATES = {
    "Low Impact":       (0,  15),
    "Moderate Impact":  (16, 30),
    "High Impact":      (31, 45),
    "Very High Impact": (46, 60),
}

QUESTIONS = [
    {"q": "How often do you compare your life to others on social media?",
     "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do you feel anxious when you cannot check social media?",
     "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do you spend more time on social media than planned?",
     "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do likes or comments affect your mood?",
     "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do you feel worse about yourself after scrolling on social media?",
     "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do you check social media right after waking up?",
     "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do you find it hard to stop using social media?",
     "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do you use social media to escape stress or problems?",
     "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do you feel pressure to show a perfect life online?",
     "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often does social media distract you from important tasks?",
     "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do you feel lonely after using social media?",
     "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do you think about social media when you are not using it?",
     "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do you feel left out when seeing other people's posts?",
     "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do you check your likes or views repeatedly?",
     "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do you use social media late at night instead of sleeping?",
     "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
]

# ------------------ HELPERS ------------------

def validate_name(name: str) -> bool:
    name = name.strip()
    if not name:
        return False
    for ch in name:
        if not (ch.isalpha() or ch in (" ", "-", "'")):
            return False
    return True

def validate_dob(dob: str) -> bool:
    try:
        datetime.strptime(dob, "%Y-%m-%d")
        return True
    except ValueError:
        return False

def validate_student_id(sid: str) -> bool:
    return sid.strip().isdigit()

def interpret_score(score: int) -> str:
    for state, (low, high) in FIXED_STATES.items():
        if low <= score <= high:
            return state
    return "Unknown"

def safe_filename(text: str) -> str:
    cleaned = "".join(ch for ch in text if ch.isalnum() or ch in (" ", "_", "-")).strip()
    return cleaned.replace(" ", "_")

def save_result(data: dict) -> str:
    folder = "survey_results"
    os.makedirs(folder, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"{safe_filename(data['full_name'])}_{safe_filename(data['student_id'])}_{timestamp}.json"
    file_path = os.path.join(folder, file_name)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    return file_name

# ------------------ SESSION STATE INIT ------------------

if "stage" not in st.session_state:
    st.session_state.stage = "info"
if "user_data" not in st.session_state:
    st.session_state.user_data = {}
if "answers" not in st.session_state:
    st.session_state.answers = [None] * len(QUESTIONS)

# ------------------ APP ------------------

st.set_page_config(page_title="Social Media Psychology Survey", page_icon="📱")
st.title("📱 Social Media Psychology Survey")

# ---- STAGE 1: User Info ----
if st.session_state.stage == "info":
    st.info("Please fill out your details and answer all questions honestly.")

    full_name  = st.text_input("Full Name (letters, spaces, hyphens, apostrophes only)")
    dob        = st.text_input("Date of Birth (YYYY-MM-DD)")
    student_id = st.text_input("Student ID (digits only)")

    if st.button("Start Survey"):
        errors = []
        if not validate_name(full_name):
            errors.append("Invalid full name. Use letters, spaces, hyphens, or apostrophes only.")
        if not validate_dob(dob):
            errors.append("Invalid date of birth. Use format YYYY-MM-DD.")
        if not validate_student_id(student_id):
            errors.append("Invalid student ID. Digits only.")

        if errors:
            for e in errors:
                st.error(e)
        else:
            st.session_state.user_data = {
                "full_name": full_name,
                "date_of_birth": dob,
                "student_id": student_id,
            }
            st.session_state.stage = "survey"
            st.rerun()

# ---- STAGE 2: Survey ----
elif st.session_state.stage == "survey":
    st.info("Choose one option for each question, then click Submit.")

    for idx, q in enumerate(QUESTIONS):
        opt_labels = [opt[0] for opt in q["opts"]]
        current = st.session_state.answers[idx]
        default_idx = opt_labels.index(current) if current in opt_labels else 0

        choice = st.radio(
            f"Q{idx+1}. {q['q']}",
            opt_labels,
            index=default_idx,
            key=f"q{idx}"
        )
        st.session_state.answers[idx] = choice

    if st.button("Submit Survey"):
        st.session_state.stage = "result"
        st.rerun()

# ---- STAGE 3: Result ----
elif st.session_state.stage == "result":
    answers = st.session_state.answers
    user    = st.session_state.user_data

    answer_details = []
    total_score = 0
    for idx, q in enumerate(QUESTIONS):
        choice = answers[idx]
        score = next(s for label, s in q["opts"] if label == choice)
        total_score += score
        answer_details.append({
            "question": q["q"],
            "selected_option": choice,
            "score": score
        })

    average_score = round(total_score / len(QUESTIONS), 2)
    status = interpret_score(total_score)

    st.success("Survey complete!")
    st.markdown(f"## Result: {status}")
    st.markdown(f"**Total Score:** {total_score}")
    st.markdown(f"**Average Score:** {average_score}")

    record = {
        "full_name":           user["full_name"],
        "date_of_birth":       user["date_of_birth"],
        "student_id":          user["student_id"],
        "total_score":         total_score,
        "average_score":       average_score,
        "psychological_state": status,
        "completed":           True,
        "completion_time":     datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "answers":             answer_details,
        "version":             VERSION_FLOAT
    }

    file_name = save_result(record)
    st.info(f"Result saved as {file_name}")
    st.download_button(
        "Download result JSON",
        json.dumps(record, indent=4),
        file_name=file_name,
        mime="application/json"
    )

    if st.button("Start Over"):
        st.session_state.stage = "info"
        st.session_state.user_data = {}
        st.session_state.answers = [None] * len(QUESTIONS)
        st.rerun()
