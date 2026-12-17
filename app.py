import streamlit as st
import os
from dotenv import load_dotenv
from adaption import Adaption

load_dotenv()

# Create the data folder and tables on first run (the .db file is not in GitHub)
from database import create_database
create_database()

# Page configuration
st.set_page_config(
    page_title="AI Study Buddy",
    page_icon="📚",
    layout="wide"
)
# Custom application styling
st.markdown("""
<style>

/* Main application background */
.stApp {
    background-color: #F5F7FB;
}

/* Main content area */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Main headings */
h1, h2, h3 {
    color: #243B64;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background-color: #172B4D;
}

/* Sidebar text */
[data-testid="stSidebar"] * {
    color: white;
}

/* Sidebar radio buttons */
[data-testid="stSidebar"] [role="radiogroup"] label {
    background-color: transparent;
    padding: 8px;
    border-radius: 8px;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

/* Buttons */
.stButton > button {
    background-color: #3157A4;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 8px 18px;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #243F7A;
    color: white;
}

/* Dataframes */
[data-testid="stDataFrame"] {
    background-color: white;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)

# Professional application header
st.markdown("""
<div style="
    background: linear-gradient(120deg, #172B4D, #3157A4);
    padding: 28px;
    border-radius: 15px;
    margin-bottom: 25px;
">
    <h1 style="color: white; margin: 0;">
        📚 AI Study Buddy
    </h1>
    <p style="color: #E0E9FF; font-size: 18px; margin-bottom: 5px;">
        Your Personal AI Learning Assistant
    </p>
    <p style="color: #FFFFFF; margin: 0;">
        Learn smarter. Practice better. Achieve more.
    </p>
</div>
""", unsafe_allow_html=True)

# Professional Sidebar
st.sidebar.markdown("""
<div style="text-align: center; padding: 15px 5px;">
    <h1 style="color: white;">📚</h1>
    <h2 style="color: white;">Study Buddy</h2>
    <p style="color: #B8C9E8; font-size: 13px;">
        Your AI Learning Partner
    </p>
</div>
<hr style="border-color: #526789;">
""", unsafe_allow_html=True)

st.sidebar.markdown("### MENU")

menu = st.sidebar.radio(
    "Navigate",
    [
        "Dashboard",
        "My Notes",
        "AI Notes Assistant",
        "Quiz Generator",
        "Quiz History",
        "Flashcards",
        "Study Planner"
    ],
    label_visibility="collapsed"
)

st.sidebar.markdown("---")
st.sidebar.caption("Learn smarter. Achieve more. 🚀")


# Dashboard
if menu == "Dashboard":
    import sqlite3
    import pandas as pd

    st.header("📊 Student Dashboard")
    st.write("Welcome to your learning space!")

    # Connect to database
    connection = sqlite3.connect("data/study_buddy.db")

    # Get dashboard statistics
    total_quizzes = pd.read_sql_query(
        "SELECT COUNT(*) AS total FROM quiz_results",
        connection
    )["total"][0]

    average_score = pd.read_sql_query(
        "SELECT AVG(percentage) AS average FROM quiz_results",
        connection
    )["average"][0]

    best_score = pd.read_sql_query(
        "SELECT MAX(percentage) AS best FROM quiz_results",
        connection
    )["best"][0]

    total_notes = pd.read_sql_query(
        "SELECT COUNT(*) AS total FROM notes",
        connection
    )["total"][0]

    # Get recent quiz attempts
    recent_quizzes = pd.read_sql_query("""
        SELECT
            topic AS 'Quiz Topic',
            total_questions AS 'Total Questions',
            correct_answers AS 'Correct Answers',
            percentage AS 'Score (%)',
            completed_at AS 'Completed At'
        FROM quiz_results
        ORDER BY id DESC
        LIMIT 3
    """, connection)

    # Get quiz performance data
    quiz_performance = pd.read_sql_query("""
        SELECT completed_at, percentage
        FROM quiz_results
        ORDER BY id ASC
    """, connection)

    # Get study task status
    task_status = pd.read_sql_query("""
        SELECT status, COUNT(*) AS total
        FROM study_tasks
        GROUP BY status
    """, connection)

    # Get subject-wise tasks
    subject_tasks = pd.read_sql_query("""
        SELECT subject, COUNT(*) AS total
        FROM study_tasks
        GROUP BY subject
    """, connection)

    connection.close()

    # Handle empty quiz history
    average_score = average_score if average_score is not None else 0
    best_score = best_score if best_score is not None else 0

    # Display statistics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Quizzes", total_quizzes)
    col2.metric("Average Score", f"{average_score:.1f}%")
    col3.metric("Best Score", f"{best_score:.1f}%")
    col4.metric("Notes Uploaded", total_notes)

    st.divider()

    # Dashboard analytics
    st.subheader("📊 Learning Analytics")

    # First row: Quiz performance and task progress
    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.subheader("📈 Quiz Performance")

            if quiz_performance.empty:
                st.info("Complete quizzes to see your performance.")
            else:
                quiz_performance["Quiz Attempt"] = range(
                    1, len(quiz_performance) + 1
                )

                st.line_chart(
                    quiz_performance,
                    x="Quiz Attempt",
                    y="percentage"
                )

    with col2:
        with st.container(border=True):
            st.subheader("📚 Study Task Progress")

            if task_status.empty:
                st.info("Add study tasks to see your progress.")
            else:
                st.bar_chart(
                    task_status,
                    x="status",
                    y="total"
                )

    # Second row: Subject-wise overview
    with st.container(border=True):
        st.subheader("📖 Subject-wise Study Overview")

        if subject_tasks.empty:
            st.info("Add study tasks to see subject-wise progress.")
        else:
            st.bar_chart(
                subject_tasks,
                x="subject",
                y="total"
            )

    st.divider()

    # Recent quiz attempts
    st.subheader("📝 Recent Quiz Attempts")

    if recent_quizzes.empty:
        st.info("No quiz attempts yet. Generate your first quiz!")
    else:
        st.dataframe(
            recent_quizzes,
            use_container_width=True,
            hide_index=True
        )

    st.info("Keep learning and improving your performance! 🚀")

elif menu == "My Notes":
    import sqlite3
    import fitz

    st.header("📚 My Notes")
    st.write("Upload and manage your study materials.")

    uploaded_file = st.file_uploader(
        "Upload your PDF notes",
        type=["pdf"]
    )

    if uploaded_file is not None:

        document = fitz.open(
            stream=uploaded_file.read(),
            filetype="pdf"
        )

        pdf_text = ""

        for page in document:
            pdf_text += page.get_text()

        st.success("PDF uploaded successfully!")

        st.subheader("Extracted Notes")
        st.text_area(
            "PDF Content",
            pdf_text,
            height=300
        )

        if st.button("Save Notes"):

            connection = sqlite3.connect(
                "data/study_buddy.db"
            )

            cursor = connection.cursor()

            cursor.execute(
                "INSERT INTO notes (filename, content) VALUES (?, ?)",
                (uploaded_file.name, pdf_text)
            )

            connection.commit()
            connection.close()

            st.success("Notes saved successfully!")

elif menu == "AI Notes Assistant":

    st.header("🤖 AI Notes Assistant")
    st.write("Understand difficult topics with Adaption AI.")

    study_text = st.text_area(
        "Enter your study material or topic",
        height=200,
        placeholder="Paste your notes or enter a topic..."
    )

    if st.button("Generate Explanation"):

        if study_text.strip():

            try:
                client = Adaption()

                with st.spinner("Adaption AI is generating your explanation..."):

                    response = client.responses.create(
                        model="qwen3.5-397b",
                        instructions=(
                            "You are an academic study assistant. "
                            "Explain topics in simple English. "
                            "Keep important technical terms. "
                            "Use headings and examples. "
                            "Make answers suitable for college exams."
                        ),
                        input=(
                            "Explain the following study material:\n"
                            + study_text
                        )
                    )

                st.success("Explanation generated successfully!")
                st.markdown(response.output_text)

            except Exception as e:
                st.error(f"Something went wrong: {e}")

        else:
            st.warning("Please enter some study material first.")
elif menu == "Quiz Generator":
    import json
    import re
    import sqlite3

    st.header("📝 Interactive Quiz Generator")
    st.write("Generate and attempt quizzes using AI.")

    topic = st.text_input(
        "Enter your topic",
        placeholder="Example: Operating System"
    )

    number_of_questions = st.selectbox(
        "Number of questions",
        [5, 10, 15]
    )

    if st.button("Generate Quiz"):

        if topic.strip():

            client = Adaption()

            prompt = f"""
            Generate {number_of_questions} MCQs on {topic}.

            Return ONLY valid JSON in this format:
            {{
                "questions": [
                    {{
                        "question": "Question text",
                        "options": {{
                            "A": "Option 1",
                            "B": "Option 2",
                            "C": "Option 3",
                            "D": "Option 4"
                        }},
                        "answer": "A",
                        "explanation": "Explanation"
                    }}
                ]
            }}

            Make sure answer contains only A, B, C, or D.
            """

            with st.spinner("Generating your quiz..."):

                try:
                    response = client.responses.create(
                        model="qwen3.5-397b",
                        instructions="Generate the requested multiple-choice quiz and return only valid JSON.",
                        input=prompt
                    ).output_text

                    match = re.search(
                        r'\{.*\}',
                        response,
                        re.DOTALL
                    )

                    if not match:
                        raise ValueError("Invalid AI response format.")

                    quiz_data = json.loads(match.group())

                    questions = quiz_data["questions"]

                    if not questions:
                        raise ValueError("No questions were generated.")

                    st.session_state["quiz_data"] = quiz_data
                    st.session_state["quiz_topic"] = topic
                    st.session_state["quiz_submitted"] = False

                    st.session_state["quiz_version"] = (
                        st.session_state.get("quiz_version", 0) + 1
                    )

                except Exception as e:
                    st.error(f"Quiz generation failed: {e}")

        else:
            st.warning("Please enter a topic.")

    # Display generated quiz
    if "quiz_data" in st.session_state:

        questions = st.session_state["quiz_data"]["questions"]

        st.subheader("Your Quiz")

        with st.form("quiz_form"):

            answers = {}

            for i, q in enumerate(questions):

                st.write(f"**Q{i+1}. {q['question']}**")

                options = q["options"]

                selected = st.radio(
                    "Choose your answer:",
                    list(options.keys()),
                    format_func=lambda x: f"{x}. {options[x]}",
                    key=f"question_{st.session_state['quiz_version']}_{i}"
                )

                answers[i] = selected

            submitted = st.form_submit_button("Submit Quiz")

        # Calculate and save quiz score
        if submitted:

            score = 0

            for i, q in enumerate(questions):

                if answers[i] == q["answer"]:
                    score += 1

            percentage = (score / len(questions)) * 100

            try:
                connection = sqlite3.connect(
                    "data/study_buddy.db"
                )

                cursor = connection.cursor()

                cursor.execute("""
                    INSERT INTO quiz_results
                    (topic, total_questions, correct_answers, percentage)
                    VALUES (?, ?, ?, ?)
                """, (
                    st.session_state["quiz_topic"],
                    len(questions),
                    score,
                    percentage
                ))

                connection.commit()
                connection.close()

                st.session_state["quiz_score"] = score
                st.session_state["quiz_answers"] = answers
                st.session_state["quiz_submitted"] = True

                st.success("Quiz result saved successfully!")

            except Exception as e:
                st.error(f"Could not save quiz result: {e}")

        # Display quiz results
        if st.session_state.get("quiz_submitted", False):

            score = st.session_state["quiz_score"]

            st.divider()
            st.subheader("📊 Quiz Results")

            st.metric(
                "Your Score",
                f"{score}/{len(questions)}"
            )

            percentage = (score / len(questions)) * 100

            st.progress(percentage / 100)

            st.write(f"Percentage: {percentage:.1f}%")

            for i, q in enumerate(questions):

                correct = q["answer"]
                selected = st.session_state["quiz_answers"][i]

                if selected == correct:
                    st.success(f"Question {i+1}: Correct!")
                else:
                    st.error(
                        f"Question {i+1}: Incorrect. "
                        f"Correct answer: {correct}"
                    )

                st.write(f"Explanation: {q['explanation']}")
elif menu == "Quiz History":
    import sqlite3
    import pandas as pd

    st.header("📊 Quiz History")
    st.write("View your previously completed quizzes.")

    connection = sqlite3.connect("data/study_buddy.db")

    history = pd.read_sql_query("""
        SELECT
            topic AS 'Quiz Topic',
            total_questions AS 'Total Questions',
            correct_answers AS 'Correct Answers',
            percentage AS 'Percentage (%)',
            completed_at AS 'Completed At'
        FROM quiz_results
        ORDER BY id DESC
    """, connection)

    connection.close()

    if history.empty:
        st.info("No quiz history available. Attempt a quiz first.")

    else:
        total_quizzes = len(history)
        average_score = history["Percentage (%)"].mean()

        col1, col2 = st.columns(2)

        col1.metric("Total Quizzes", total_quizzes)

        col2.metric(
            "Average Score",
            f"{average_score:.1f}%"
        )

        st.divider()

        st.subheader("Your Previous Attempts")

        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )
elif menu == "Flashcards":
    import json
    import re
    import sqlite3

    st.header("🧠 Smart Flashcards")
    st.write("Generate flashcards with Adaption AI and revise important concepts.")

    topic = st.text_input(
        "Enter a topic",
        placeholder="Example: Operating System"
    )

    number_of_cards = st.selectbox(
        "Number of flashcards",
        [5, 10, 15]
    )

    if st.button("Generate Flashcards"):

        if topic.strip():

            client = Adaption()

            prompt = f"""
            Generate {number_of_cards} flashcards on {topic}.

            Return ONLY valid JSON in this format:
            {{
                "flashcards": [
                    {{
                        "question": "What is an operating system?",
                        "answer": "An operating system manages computer hardware and software."
                    }}
                ]
            }}

            Keep answers simple and educational.
            """

            with st.spinner("Adaption AI is creating flashcards..."):

                try:
                    response = client.responses.create(
                        model="qwen3.5-397b",
                        instructions="Generate educational flashcards and return only valid JSON.",
                        input=prompt
                    ).output_text

                    match = re.search(
                        r'\{.*\}',
                        response,
                        re.DOTALL
                    )

                    if not match:
                        raise ValueError("Invalid AI response format.")

                    flashcard_data = json.loads(match.group())

                    cards = flashcard_data["flashcards"]

                    if not cards:
                        raise ValueError("No flashcards generated.")

                    st.session_state["flashcards"] = cards
                    st.session_state["flashcard_topic"] = topic
                    st.session_state["flashcard_index"] = 0
                    st.session_state["show_answer"]=None

                    st.success("Flashcards generated successfully!")

                    # Save flashcards to database
                    import sqlite3
                    connection = sqlite3.connect("data/study_buddy.db")

                    cursor = connection.cursor()

                    for card in cards:
                       cursor.execute("""
                        INSERT INTO flashcards (topic, question, answer)
                        VALUES (?, ?, ?)
                     """, (
                    topic,
                    card["question"],
                    card["answer"]
                    ))

                    connection.commit()
                    connection.close()


                    st.success("Flashcards saved permanently!")

                except Exception as e:
                    st.error(f"Flashcard generation failed: {e}")

        else:
            st.warning("Please enter a topic.")

    # Display flashcards
    if "flashcards" in st.session_state:

        cards = st.session_state["flashcards"]
        index = st.session_state["flashcard_index"]

        st.divider()

        st.subheader(
            f"Flashcard {index + 1} of {len(cards)}"
        )

        card = cards[index]

        st.info(f"❓ {card['question']}")

        if st.button("Show Answer", key=f"show_{index}"):
            st.session_state["show_answer"] = index

        if st.session_state.get("show_answer") == index:
            st.success(f"💡 {card['answer']}")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("⬅ Previous", disabled=(index == 0)):
                st.session_state["flashcard_index"] -= 1
                st.session_state.pop("show_answer", None)
                st.rerun()

        with col2:
            if st.button("Next ➡", disabled=(index == len(cards) - 1)):
                st.session_state["flashcard_index"] += 1
                st.session_state.pop("show_answer", None)
                st.rerun()
                # View previously saved flashcards
    st.divider()
    st.subheader("📚 My Saved Flashcards")

    connection = sqlite3.connect("data/study_buddy.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT DISTINCT topic
        FROM flashcards
        ORDER BY topic
    """)

    saved_topics = [row[0] for row in cursor.fetchall()]

    connection.close()

    if saved_topics:

        selected_topic = st.selectbox(
            "Choose a saved topic",
            saved_topics
        )

        connection = sqlite3.connect("data/study_buddy.db")
        cursor = connection.cursor()

        cursor.execute("""
            SELECT question, answer, created_at
            FROM flashcards
            WHERE topic = ?
            ORDER BY id DESC
        """, (selected_topic,))

        saved_cards = cursor.fetchall()
        connection.close()

        st.write(f"Topic: **{selected_topic}**")
        st.write(f"Total saved cards: **{len(saved_cards)}**")

        if st.button("▶ Start Revision"):

            st.session_state["saved_revision_cards"] = [
                {
                    "question": row[0],
                    "answer": row[1]
                }
                for row in saved_cards
            ]

            st.session_state["saved_revision_index"] = 0
            st.session_state["saved_show_answer"] = False

        # Interactive revision mode
        if "saved_revision_cards" in st.session_state:

            revision_cards = st.session_state["saved_revision_cards"]
            index = st.session_state["saved_revision_index"]

            st.divider()
            st.subheader("🧠 Revision Mode")

            st.write(
                f"Card {index + 1} of {len(revision_cards)}"
            )

            current_card = revision_cards[index]

            st.info(f"❓ {current_card['question']}")

            if st.button("Show Answer", key="saved_show_answer_btn"):
                st.session_state["saved_show_answer"] = True

            if st.session_state["saved_show_answer"]:
                st.success(f"💡 {current_card['answer']}")

            col1, col2 = st.columns(2)

            with col1:
                if st.button("⬅ Previous", disabled=(index == 0)):
                    st.session_state["saved_revision_index"] -= 1
                    st.session_state["saved_show_answer"] = False
                    st.rerun()

            with col2:
                if st.button(
                    "Next ➡",
                    disabled=(index == len(revision_cards) - 1)
                ):
                    st.session_state["saved_revision_index"] += 1
                    st.session_state["saved_show_answer"] = False
                    st.rerun()

    else:
        st.info("No saved flashcards yet. Generate your first set!")

elif menu == "Study Planner":
    import sqlite3
    import pandas as pd

    st.header("📅 Study Planner")
    st.write("Organize your study schedule and track your progress.")

    # Add a new study task
    st.subheader("➕ Add Study Task")

    with st.form("study_task_form"):

        subject = st.text_input(
            "Subject",
            placeholder="Example: Operating System"
        )

        topic = st.text_input(
            "Topic",
            placeholder="Example: File Management"
        )

        due_date = st.date_input("Study Deadline")

        add_task = st.form_submit_button("Add Task")

    if add_task:

        if subject.strip() and topic.strip():

            connection = sqlite3.connect("data/study_buddy.db")
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO study_tasks
                (subject, topic, due_date)
                VALUES (?, ?, ?)
            """, (subject, topic, str(due_date)))

            connection.commit()
            connection.close()

            st.success("Study task added successfully!")
            st.rerun()

        else:
            st.warning("Please enter both subject and topic.")

    st.divider()

    
  # Display study tasks
    st.subheader("📚 Your Study Tasks")

    connection = sqlite3.connect("data/study_buddy.db")

    tasks = pd.read_sql_query("""
        SELECT * FROM study_tasks
        ORDER BY due_date ASC
    """, connection)

    connection.close()

    if tasks.empty:

        st.info("No study tasks yet. Add your first task!")

    else:

        for _, task in tasks.iterrows():

            task_id = int(task["id"])

            st.write(f"**{task['subject']} - {task['topic']}**")
            st.write(f"📅 Deadline: {task['due_date']}")

           # Display task status
            from datetime import date

            if task["status"] == "Completed":

                st.success("✅ Completed")

            elif pd.to_datetime(task["due_date"]).date() < date.today():

                st.error("⚠️ Overdue!")

            else:

                st.warning("⏳ Pending")
            # Edit Task
            with st.expander("✏️ Edit Task"):

                with st.form(key=f"edit_form_{task_id}"):

                    edit_subject = st.text_input(
                        "Subject",
                        value=task["subject"]
                    )

                    edit_topic = st.text_input(
                        "Topic",
                        value=task["topic"]
                    )

                    edit_due_date = st.date_input(
                        "Study Deadline",
                        value=pd.to_datetime(
                            task["due_date"]
                        ).date()
                    )

                    update_task = st.form_submit_button(
                        "Save Changes"
                    )

                if update_task:

                    if edit_subject.strip() and edit_topic.strip():

                        connection = sqlite3.connect(
                            "data/study_buddy.db"
                        )

                        cursor = connection.cursor()

                        cursor.execute("""
                            UPDATE study_tasks
                            SET subject = ?, topic = ?, due_date = ?
                            WHERE id = ?
                        """, (
                            edit_subject,
                            edit_topic,
                            str(edit_due_date),
                            task_id
                        ))

                        connection.commit()
                        connection.close()

                        st.success("Task updated successfully!")
                        st.rerun()

                    else:
                        st.warning("Please enter both subject and topic.")

            # Mark Done
            if task["status"] == "Pending":

                if st.button(
                    "Mark Done",
                    key=f"complete_{task_id}"
                ):

                    connection = sqlite3.connect(
                        "data/study_buddy.db"
                    )

                    cursor = connection.cursor()

                    cursor.execute("""
                        UPDATE study_tasks
                        SET status = 'Completed'
                        WHERE id = ?
                    """, (task_id,))

                    connection.commit()
                    connection.close()

                    st.rerun()

            # Delete Task
            if st.button(
                "🗑️ Delete Task",
                key=f"delete_{task_id}"
            ):

                connection = sqlite3.connect(
                    "data/study_buddy.db"
                )

                cursor = connection.cursor()

                cursor.execute("""
                    DELETE FROM study_tasks
                    WHERE id = ?
                """, (task_id,))

                connection.commit()
                connection.close()

                st.success("Task deleted successfully!")
                st.rerun()

            st.divider()
    # Display progress
    total_tasks = len(tasks)
    completed_tasks = len(
        tasks[tasks["status"] == "Completed"]
    )

    pending_tasks = total_tasks - completed_tasks

    st.subheader("📊 Study Progress")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Tasks", total_tasks)
    col2.metric("Completed", completed_tasks)
    col3.metric("Pending", pending_tasks)