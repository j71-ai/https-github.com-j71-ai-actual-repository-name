
import streamlit as st
import textwrap
from datetime import date
from google import genai
import json
from pathlib import Path
import re

# ==========================================
# HERMATE AI CONFIGURATION

# -------- HERMATE AI PERSISTENT MEMORY --------

MEMORY_FILE = Path("hermate_memory.json")

def load_memory():
    if MEMORY_FILE.exists():
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            return []
    return []
    
def save_memory(chat_history):
    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(chat_history, file, indent=4, ensure_ascii=False)     
        # -------- HERMATE PERSONAL KNOWLEDGE MEMORY --------

PROFILE_FILE = Path("hermate_profile.json")

def load_profile():
    if PROFILE_FILE.exists():
        try:
            with open(PROFILE_FILE, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            return {}
    return {}

def save_profile(profile):
    with open(PROFILE_FILE, "w", encoding="utf-8") as file:
        json.dump(profile, file, indent=4, ensure_ascii=False)


st.set_page_config(
    page_title="HerMate AI",
    page_icon="❤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# DESIGN SYSTEM
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --pink: #e94b87;
    --burgundy: #351323;
    --muted: #856b78;
    --background: #fff6f9;
}

.stApp {
    background: var(--background);
    color: var(--burgundy);
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#351323,#57203e);
}

[data-testid="stSidebar"] * {
    color: white !important;
}

[data-testid="stSidebar"] hr {
    border-color: #74435b;
}

h1, h2, h3, h4, p, label {
    color: var(--burgundy);
}

.hero {
    background: linear-gradient(120deg,#42152d,#8d2857,#d64b83);
    padding: 34px;
    border-radius: 24px;
    margin-bottom: 25px;
    box-shadow: 0 12px 35px rgba(105,30,65,.17);
}

.hero h1 {
    color: white !important;
    font-size: 38px;
    margin: 0;
}

.hero p {
    color: #ffe3ed !important;
    font-size: 16px;
}

.hero .welcome {
    color: white !important;
    font-size: 21px;
    font-weight: 700;
}

.eyebrow {
    color: #ffc3d9 !important;
    font-size: 12px;
    letter-spacing: 2px;
    font-weight: 700;
}

.feature {
    background: white;
    border: 1px solid #f2dce6;
    border-radius: 20px;
    padding: 23px;
    min-height: 165px;
    margin-bottom: 16px;
    box-shadow: 0 5px 18px rgba(65,20,42,.045);
    transition: .2s ease;
}

.feature:hover {
    border-color: #e94b87;
    transform: translateY(-3px);
    box-shadow: 0 9px 22px rgba(105,30,65,.10);
}

.feature .emoji {
    font-size: 29px;
}

.feature h3 {
    color: #762346 !important;
    font-size: 18px;
    margin-top: 12px;
}

.feature p {
    color: #856b78 !important;
    font-size: 13px;
}

.stat-card {
    background: white;
    border: 1px solid #f2dce6;
    border-radius: 16px;
    padding: 17px;
    margin-bottom: 16px;
}

.stat-card p {
    color: #856b78 !important;
    font-size: 13px;
    margin-bottom: 5px;
}

.stat-card h2 {
    color: #762346 !important;
    margin: 0;
}

.section-heading {
    font-size: 23px;
    font-weight: 800;
    color: #42152d;
    margin: 25px 0 15px 0;
}

div.stButton > button {
    background: linear-gradient(100deg,#d63378,#ef6197);
    color: white !important;
    border: none;
    border-radius: 12px;
    font-weight: 700;
    min-height: 43px;
}

div.stButton > button:hover {
    background: #a9235c;
    color: white !important;
}

[data-testid="stAlert"] {
    background: #fce5ef;
    border: 1px solid #f2c6d9;
    color: #42152d !important;
}

[data-testid="stAlert"] * {
    color: #42152d !important;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #f2dce6;
    border-radius: 15px;
    padding: 14px;
}

[data-testid="stChatMessage"] {
    border: 1px solid #f2dce6;
    border-radius: 16px;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.markdown("# ❤️ HerMate AI")
st.sidebar.caption("YOUR PERSONAL HOSPITALITY COMPANION")
st.sidebar.divider()

pages = [
    "🏠 Home",
    "🤖 AI Assistant",
    "📄 PDF Study Assistant",
    "🍳 Recipe Assistant",
    "🏨 Hotel Management",
    "📚 Study & Viva",
    "📅 Daily Planner",
    "💰 Expense Tracker",
    "📸 Food Plating AI",
    "🗣️ English Coach",
    "❤️ Personal Journal"
]

page = st.sidebar.radio(
    "EXPLORE",
    pages,
    key="selected_page"
)
st.sidebar.divider()
st.sidebar.caption("Made with ❤️ for you")


# ==========================================
# HOME DASHBOARD
# ==========================================

if page == "🏠 Home":

    today = date.today() 

    # Correct Hero Banner
    st.html(f"""
    <div class="hero">
        <div class="eyebrow">
            YOUR PERSONAL DIGITAL COMPANION
        </div>

        <h1>HerMate AI ❤️</h1>

        <p>Your Personal Hotel Management Assistant</p>

        <div class="welcome">
            Hello! Ready to make today amazing? ✨
        </div>

        <p>{today.strftime("%A, %d %B %Y")}</p>
    </div>
    """)

    # Dashboard statistics

    st.markdown("### Your Overview")

    a, b, c, d = st.columns(4)

    stats = [
        ("📚", "Study", "Ready to learn"),
        ("🍳", "Cooking", "Explore recipes"),
        ("📅", "Planning", "Organize today"),
        ("❤️", "Wellbeing", "Take care of yourself")
    ]

    for col, item in zip([a, b, c, d], stats):
        with col:
            st.markdown(f"""
            <div class="stat-card">
                <p>{item[0]} {item[1]}</p>
                <h2 style="font-size:17px">{item[2]}</h2>
            </div>
            """, unsafe_allow_html=True)

    # Personal tools

    st.markdown(
        '<div class="section-heading">'
        '✨ Explore Your Personal Tools</div>',
        unsafe_allow_html=True
    )

    features = [
        ("🤖", "AI Assistant",
         "Your intelligent study and life companion."),

        ("🍳", "Recipe Assistant",
         "Recipes, ingredients and cooking guidance."),

        ("🏨", "Hotel Management",
         "Learn professional hospitality operations."),

        ("📚", "Study & Viva",
         "Notes, MCQs, quizzes and viva preparation."),

        ("📅", "Daily Planner",
         "Manage your tasks and daily schedule."),

        ("💰", "Expense Tracker",
         "Track spending and monthly budgets."),

        ("📸", "Food Plating AI",
         "Improve food presentation and garnishing."),

        ("🗣️", "English Coach",
         "Practice professional guest communication."),

        ("❤️", "Personal Journal",
         "Save memories, thoughts and reflections.")
    ]

    for start in range(0, len(features), 3):


        columns = st.columns(3)

        for col, item in zip(
            columns,
            features[start:start + 3]
        ):
            with col:
                st.markdown(f"""
                <div class="feature">
                    <div class="emoji">{item[0]}</div>
                    <h3>{item[1]}</h3>
                    <p>{item[2]}</p>
                </div>
                """, unsafe_allow_html=True)

    # Motivation

    st.markdown(
        '<div class="section-heading">'
        '🌷 A Little Motivation</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="feature" style="min-height:90px">
        <h3>Believe in your journey ❤️</h3>
        <p>
        Every new skill you learn is another step
        towards your dreams.
        </p>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# GEMINI AI ASSISTANT
# ==========================================

elif page == "🤖 AI Assistant":

    st.title("🤖 HerMate AI Assistant")
    st.caption("Your personal Hotel Management and Life Assistant ❤️")
    st.markdown("---")

    st.markdown("""
    <div class="feature" style="min-height:90px">
        <h3>Hello! Welcome to HerMate AI 🌷</h3>
        <p>Ask me about hotel management, cooking, studies,
        recipes, hospitality or everyday life.</p>
    </div>
    """, unsafe_allow_html=True)

    # Read the Gemini API key from Streamlit secrets.
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        st.error(
            "Gemini API key not found. Add GEMINI_API_KEY to "
            ".streamlit/secrets.toml and restart the app."
        )
        st.stop()

    client = genai.Client(api_key=api_key)

    # Load chat history once per Streamlit session.
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = load_memory()

    # Load the saved personal profile.
    if "user_profile" not in st.session_state:
        st.session_state.user_profile = load_profile()

    if st.button("🗑️ Clear Conversation"):
        st.session_state.chat_history = []
        save_memory(st.session_state.chat_history)
        st.rerun()

    # Display earlier messages.
    for message in st.session_state.chat_history:
        if message.get("role") in ("user", "assistant"):
            with st.chat_message(message["role"]):
                st.markdown(message.get("content", ""))

    prompt = st.chat_input("Ask HerMate AI anything...")

    if prompt:
        # Remember a name when the user says: "My name is Jay".
        name_match = re.search(
            r"\bmy name is\s+([^,.!?\n]+)",
            prompt,
            re.IGNORECASE,
        )
        if name_match:
            st.session_state.user_profile["name"] = name_match.group(1).strip()
            save_profile(st.session_state.user_profile)

        # Save the user's message before requesting an AI response.
        st.session_state.chat_history.append({
            "role": "user",
            "content": prompt,
        })
        save_memory(st.session_state.chat_history)

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("HerMate AI is thinking... ❤️"):
                try:
                    conversation = "\n".join(
                        f"{message['role']}: {message['content']}"
                        for message in st.session_state.chat_history
                    )

                    system_prompt = (
                        "You are HerMate AI, a friendly and knowledgeable "
                        "personal assistant specialized in Hotel Management, "
                        "hospitality education, cooking, and everyday planning.\n\n"
                        "Help with Front Office Management, Housekeeping, "
                        "Food and Beverage Service, Food Production, cooking, "
                        "hotel operations, viva examinations, English communication, "
                        "and everyday planning.\n\n"
                        "Explain topics in simple language and use practical hotel "
                        "examples. Be friendly, supportive, and accurate. "
                        "If the user's saved name is available, address them by it "
                        "naturally. Do not claim to remember information that is "
                        "not in the saved profile or conversation.\n\n"
                        "Saved user profile: "
                        + json.dumps(st.session_state.user_profile, ensure_ascii=False)
                        + "\n\nConversation history:\n"
                        + conversation
                    )

                    # Use a generally available Gemini Flash model.
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=system_prompt,
                    )

                    answer = response.text or (
                        "I couldn't generate an answer. Please try again."
                    )
                    st.markdown(answer)

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": answer,
                    })
                    save_memory(st.session_state.chat_history)

                except Exception as error:
                    st.error(f"Gemini connection error: {error}")


# ==========================================
# OTHER MODULES
# ==========================================

elif page == "📄 PDF Study Assistant":
    st.title("📄 HerMate PDF Study Assistant")
    st.write("Your personal PDF study companion ❤️")

    uploaded_file = st.file_uploader(
        "Upload your study PDF",
        type=["pdf"]
    )

    if uploaded_file is not None:
        from pypdf import PdfReader

        try:
            reader = PdfReader(uploaded_file)
            pdf_text = "\n".join(
                p.extract_text() or "" for p in reader.pages
            )

            if not pdf_text.strip():
                st.warning("No readable text found in this PDF.")
            else:
                st.success("PDF uploaded successfully!")
                st.write(f"Total pages: {len(reader.pages)}")

                api_key = st.secrets["GEMINI_API_KEY"]
                pdf_client = genai.Client(api_key=api_key)

                task = st.selectbox(
                    "What would you like to do?",
                    [
                        "Summarize PDF",
                        "Generate Exam Questions",
                        "Generate Viva Questions",
                        "Generate MCQs"
                    ]
                )

                if st.button("Generate Study Material"):
                    prompt = f"""
                    You are HerMate AI, a study assistant.
                    Use only information supported by this PDF.
                    Explain in simple words.

                    Task: {task}

                    PDF:
                    {pdf_text[:40000]}
                    """

                    with st.spinner("HerMate AI is studying your PDF..."):
                        response = pdf_client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=prompt
                        )

                    st.subheader("Your Study Material")
                    st.markdown(response.text)

        except Exception as error:
            st.error(f"PDF Assistant Error: {error}")
 
elif page == "🏨 Hotel Management":
    st.title("🏨 HerMate Hotel Management Assistant")
    st.write("Your personal hospitality learning companion ❤️")

    topic = st.selectbox(
        "Choose your department",
        [
            "Front Office",
            "Housekeeping",
            "Food and Beverage Service",
            "Food Production",
            "Hotel Accounting",
            "Hospitality Marketing",
            "Human Resource Management",
            "Hotel Operations"
        ]
    )

    activity = st.selectbox(
        "What do you want to learn?",
        [
            "Explain a Topic",
            "Exam Answer Preparation",
            "Practical Training",
            "Viva Questions",
            "Interview Preparation",
            "Case Study",
            "MCQ Quiz"
        ]
    )

    question = st.text_area(
        "Enter your topic or question",
        placeholder="Example: Explain the duties of the front office department."
    )

    marks = st.selectbox(
        "Answer length",
        ["Short Answer", "5 Marks", "10 Marks", "Detailed Explanation"]
    )

    if st.button("✨ Generate Hotel Management Help"):
        if question.strip():
            try:
                hotel_client = genai.Client(
                    api_key=st.secrets["GEMINI_API_KEY"]
                )

                prompt = f"""
                You are HerMate AI, a professional hotel management
                teacher and hospitality trainer.

                Department: {topic}
                Activity: {activity}
                Answer length: {marks}
                Student question: {question}

                Give an accurate, practical and well-organized answer.

                Use simple English.
                Include examples from real hotel operations.
                Use headings and bullet points where useful.

                For viva, provide questions and short answers.
                For practical training, provide steps and procedures.
                For MCQ quiz, provide questions with four options
                and show the correct answers with explanations.
                For exam answers, use suitable exam-style formatting.
                """

                with st.spinner("HerMate is preparing your lesson..."):
                    response = hotel_client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt
                    )

                st.subheader("📚 Your Hotel Management Lesson")
                st.markdown(response.text)

            except Exception as error:
                st.error(f"Hotel Management Error: {error}")
        else:
            st.warning("Please enter a topic or question first.")

elif page == "📚 Study & Viva":
    st.title("📚 HerMate Study & Viva Assistant")
    st.write("Your personal hotel-management study tutor ❤️")

    subject = st.selectbox(
        "Choose your subject",
        [
            "Front Office Operations",
            "Housekeeping Operations",
            "Food and Beverage Service",
            "Food Production",
            "Hospitality Management",
            "Hotel Accounting",
            "Hospitality Marketing",
            "Human Resource Management",
            "General Hotel Management"
        ]
    )

    activity = st.selectbox(
        "Choose your study activity",
        [
            "Explain a Topic",
            "Exam Answer",
            "Viva Preparation",
            "Practical Questions",
            "MCQ Practice",
            "Important Questions",
            "Assignment Help",
            "Revision Notes"
        ]
    )

    level = st.selectbox(
        "Choose answer level",
        [
            "Easy Language",
            "Diploma Level",
            "Degree Level",
            "Professional Hotel Level"
        ]
    )

    topic = st.text_area(
        "Enter your topic or question",
        placeholder="Example: Explain the importance of housekeeping."
    )

    if st.button("✨ Start Learning"):
        if topic.strip():
            try:
                study_client = genai.Client(
                    api_key=st.secrets["GEMINI_API_KEY"]
                )

                prompt = f"""
                You are HerMate AI, an experienced hotel-management
                professor and hospitality viva examiner.

                Subject: {subject}
                Activity: {activity}
                Level: {level}
                Topic: {topic}

                Instructions:
                - Use simple and understandable English.
                - Give accurate hotel-management information.
                - Organize answers with headings and bullet points.

                If Exam Answer:
                Give a structured answer with introduction,
                main points and conclusion.

                If Viva Preparation:
                Give 15 questions with clear, short answers.

                If MCQ Practice:
                Give 10 MCQs with four options, correct answers
                and short explanations.

                If Revision Notes:
                Give important definitions, key points and examples.

                If Practical Questions:
                Explain the procedure step by step.

                If Important Questions:
                Give 15 useful questions for exam preparation.
                Do not claim they are guaranteed exam questions.
                """

                with st.spinner("HerMate is preparing your study material..."):
                    response = study_client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt
                    )

                st.subheader("📖 Your Study Material")
                st.markdown(response.text)

            except Exception as error:
                st.error(f"Study Assistant Error: {error}")
        else:
            st.warning("Please enter a topic or question.")


elif page == "📅 Daily Planner":
    st.title("📅 HerMate Daily Planner")
    st.write("Plan your day and achieve your goals! ❤️")

    from datetime import date

    selected_date = st.date_input(
        "Choose your planning date",
        value=date.today()
    )

    st.subheader("✨ Today's Tasks")

    if "daily_tasks" not in st.session_state:
        st.session_state["daily_tasks"] = []

    task_name = st.text_input("Enter your task")
    task_time = st.time_input("Task time")

    category = st.selectbox(
        "Task category",
        [
            "College",
            "Study",
            "Hotel Practical",
            "Assignment",
            "Personal",
            "Health",
            "Other"
        ]
    )

    if st.button("➕ Add Task"):
        if task_name.strip():
            st.session_state["daily_tasks"].append({
                "date": str(selected_date),
                "task": task_name,
                "time": task_time.strftime("%I:%M %p"),
                "category": category,
                "done": False
            })
            st.success("Task added successfully!")
        else:
            st.warning("Please enter a task.")

    st.divider()
    st.subheader("📋 Your Schedule")

    todays_tasks = [
        task for task in st.session_state["daily_tasks"]
        if task["date"] == str(selected_date)
    ]

    if todays_tasks:
        for task in todays_tasks:
            col1, col2 = st.columns([4, 1])

            with col1:
                st.write(
                    f"**{task['time']}** | {task['task']}"
                )
                st.caption(task["category"])

            with col2:
                task["done"] = st.checkbox(
                    "Done",
                    value=task["done"],
                    key=f"task_{id(task)}"
                )

        completed = sum(task["done"] for task in todays_tasks)
        total = len(todays_tasks)

        st.progress(completed / total)
        st.write(f"Completed {completed} of {total} tasks.")

    else:
        st.info("No tasks planned for this date.")

    st.divider()
    st.subheader("🤖 AI Daily Advice")

    if st.button("✨ Give Me Today's Motivation"):
        try:
            planner_client = genai.Client(
                api_key=st.secrets["GEMINI_API_KEY"]
            )

            task_summary = "\n".join(
                f"- {task['time']}: {task['task']} ({task['category']})"
                for task in todays_tasks
            ) or "No tasks added yet."

            prompt = f"""
            You are HerMate AI, a friendly personal planner.

            Date: {selected_date}
            Today's tasks:
            {task_summary}

            Give:
            1. A short motivational message.
            2. Three useful productivity tips.
            3. A suggested priority order for the tasks.
            4. A friendly reminder to take breaks.
            """

            with st.spinner("Preparing your daily advice..."):
                response = planner_client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )

            st.markdown(response.text)

        except Exception as error:
            st.error(f"Planner Error: {error}")

elif page == "💰 Expense Tracker":
    st.title("💰 HerMate Expense Tracker")
    st.write("Manage your money smartly! ❤️")

    from datetime import date
    import pandas as pd

    if "expenses" not in st.session_state:
        st.session_state["expenses"] = []

    st.subheader("➕ Add New Expense")

    with st.form("expense_form"):
        expense_name = st.text_input(
            "Expense name",
            placeholder="Example: College lunch"
        )

        amount = st.number_input(
            "Amount (₹)",
            min_value=0.0,
            step=10.0
        )

        expense_category = st.selectbox(
            "Category",
            [
                "Food",
                "Travel",
                "College",
                "Shopping",
                "Entertainment",
                "Health",
                "Other"
            ]
        )

        expense_date = st.date_input(
            "Expense date",
            value=date.today()
        )

        submitted = st.form_submit_button("💾 Save Expense")

        if submitted:
            if expense_name.strip() and amount > 0:
                st.session_state["expenses"].append({
                    "Name": expense_name,
                    "Amount": amount,
                    "Category": expense_category,
                    "Date": str(expense_date)
                })
                st.success("Expense saved successfully!")
            else:
                st.warning("Enter an expense name and valid amount.")

    st.divider()
    st.subheader("📊 Expense Overview")

    expenses = st.session_state["expenses"]

    if expenses:
        df = pd.DataFrame(expenses)

        selected_month = st.selectbox(
            "Select month",
            list(range(1, 13)),
            index=date.today().month - 1,
            format_func=lambda m: date(2000, m, 1).strftime("%B")
        )

        selected_year = st.number_input(
            "Select year",
            min_value=2020,
            max_value=2100,
            value=date.today().year
        )

        df["Date"] = pd.to_datetime(df["Date"])

        monthly = df[
            (df["Date"].dt.month == selected_month) &
            (df["Date"].dt.year == selected_year)
        ]

        total = monthly["Amount"].sum()

        st.metric("Total Expenses", f"₹{total:,.2f}")

        st.subheader("Category Breakdown")

        if not monthly.empty:
            category_totals = monthly.groupby(
                "Category"
            )["Amount"].sum()

            st.bar_chart(category_totals)

            st.subheader("Expense History")
            st.dataframe(
                monthly.sort_values("Date", ascending=False),
                use_container_width=True,
                hide_index=True
            )

            csv = monthly.to_csv(index=False).encode("utf-8")

            st.download_button(
                "📥 Download Monthly Expenses",
                data=csv,
                file_name="hermate_expenses.csv",
                mime="text/csv"
            )
        else:
            st.info("No expenses recorded for this month.")

        st.divider()
        st.subheader("🗑️ Manage Expenses")

        expense_to_delete = st.selectbox(
            "Choose expense to delete",
            range(len(expenses)),
            format_func=lambda i: (
                f"{expenses[i]['Name']} - "
                f"₹{expenses[i]['Amount']}"
            )
        )

        if st.button("Delete Selected Expense"):
            expenses.pop(expense_to_delete)
            st.success("Expense deleted!")
            st.rerun()

    else:
        st.info("No expenses recorded yet. Add your first expense!")

elif page == "❤️ Personal Journal":
    st.title("❤️ HerMate Personal Journal")
    st.write("A little space just for your thoughts and feelings.")

    from datetime import date

    if "journal_entries" not in st.session_state:
        st.session_state["journal_entries"] = []

    st.subheader("📝 Write About Your Day")

    journal_date = st.date_input(
        "Today's date",
        value=date.today()
    )

    mood = st.select_slider(
        "How are you feeling today?",
        options=[
            "Very Sad",
            "Sad",
            "Okay",
            "Happy",
            "Very Happy"
        ],
        value="Happy"
    )

    title = st.text_input(
        "Journal title",
        placeholder="Example: A beautiful day"
    )

    journal_text = st.text_area(
        "Write your thoughts...",
        height=200,
        placeholder="Dear journal, today I..."
    )

    gratitude = st.text_area(
        "🙏 Three things I am grateful for",
        placeholder="1. My family\n2. My friends\n3. Today..."
    )

    if st.button("💗 Save My Journal Entry"):
        if journal_text.strip():
            st.session_state["journal_entries"].append({
                "date": str(journal_date),
                "title": title or "My Journal Entry",
                "mood": mood,
                "thoughts": journal_text,
                "gratitude": gratitude
            })

            st.success("Your journal entry has been saved!")
        else:
            st.warning("Please write something before saving.")

    st.divider()
    st.subheader("📖 My Journal History")

    entries = st.session_state["journal_entries"]

    if entries:
        for index, entry in enumerate(reversed(entries)):
            with st.expander(
                f"{entry['date']} — {entry['title']} 💗"
            ):
                st.write(f"**Mood:** {entry['mood']}")
                st.write("**My thoughts:**")
                st.write(entry["thoughts"])

                st.write("**Things I am grateful for:**")
                st.write(entry["gratitude"])

        st.caption(
            "Your journal entries are currently stored only "
            "in the active app session."
        )

    else:
        st.info("Your journal is waiting for its first entry.")

    st.divider()
    st.subheader("✨ Daily Reflection")

    reflection = st.text_input(
        "What is one thing you want to improve tomorrow?"
    )

    if st.button("Save Tomorrow's Goal"):
        if reflection.strip():
            st.session_state["tomorrow_goal"] = reflection
            st.success("Your goal has been saved!")
        else:
            st.warning("Please enter your goal.")

    if st.session_state.get("tomorrow_goal"):
        st.info(
            f"Tomorrow's goal: {st.session_state['tomorrow_goal']}"
        )

elif page == "📸 Food Plating AI":
    st.title("📸 HerMate Food Plating Studio")
    st.write("Turn every dish into a restaurant-style presentation! ❤️")

    uploaded_food = st.file_uploader(
        "Upload a photo of your dish",
        type=["jpg", "jpeg", "png"]
    )

    plating_style = st.selectbox(
        "Choose plating style",
        [
            "Fine Dining",
            "Modern Minimalist",
            "Traditional Indian",
            "Buffet Presentation",
            "Luxury Hotel Style"
        ]
    )

    occasion = st.selectbox(
        "Presentation purpose",
        [
            "Hotel Practical Exam",
            "Restaurant Service",
            "Food Photography",
            "Competition",
            "Special Occasion"
        ]
    )

    if uploaded_food is not None:
        from PIL import Image

        food_image = Image.open(uploaded_food).convert("RGB")
        st.image(food_image, caption="Your Dish", width=400)

        if st.button("✨ Analyse My Food Plating"):
            try:
                plating_client = genai.Client(
                    api_key=st.secrets["GEMINI_API_KEY"]
                )

                prompt = f"""
                You are a professional executive chef and food
                presentation expert.

                Analyse the uploaded food photograph.

                Desired plating style: {plating_style}
                Purpose: {occasion}

                Give:
                1. Identify the visible food.
                2. Evaluate the current presentation.
                3. Suggest an ideal plate shape and size.
                4. Explain food positioning and portion balance.
                5. Suggest suitable colours and garnishes.
                6. Explain sauce placement.
                7. Give five professional chef tips.
                8. Give a final plating plan step by step.

                Be practical and use ingredients that complement
                the dish. Do not claim to identify invisible details.
                """

                with st.spinner("Chef HerMate is analysing your dish..."):
                    response = plating_client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=[prompt, food_image]
                    )

                st.subheader("👨‍🍳 Professional Plating Analysis")
                st.markdown(response.text)

            except Exception as error:
                st.error(f"Food Plating AI Error: {error}")
    else:
        st.info("Upload a food photo to begin your plating analysis.")

elif page == "🍳 Recipe Assistant":
    st.title("🍳 HerMate Recipe Assistant")
    st.write("Your personal cooking companion ❤️")

    ingredients = st.text_area(
        "🥕 Available ingredients",
        placeholder="Example: Potato, onion, tomato, rice..."
    )

    cuisine = st.selectbox(
        "Choose cuisine",
        ["Indian", "Chinese", "Italian", "Continental", "Any cuisine"]
    )

    meal_type = st.selectbox(
        "Meal type",
        ["Breakfast", "Lunch", "Dinner", "Snacks", "Dessert"]
    )

    difficulty = st.selectbox(
        "Cooking difficulty",
        ["Easy", "Medium", "Advanced"]
    )

    if st.button("👩‍🍳 Create My Recipe"):
        if ingredients.strip():
            try:
                recipe_client = genai.Client(
                    api_key=st.secrets["GEMINI_API_KEY"]
                )

                prompt = f"""
                You are HerMate AI, a professional chef and cooking tutor.

                Available ingredients: {ingredients}
                Cuisine: {cuisine}
                Meal: {meal_type}
                Difficulty: {difficulty}

                Create a practical recipe.

                Include:
                1. Recipe name
                2. Preparation time and cooking time
                3. Number of servings
                4. Exact ingredient quantities
                5. Step-by-step cooking instructions
                6. Chef tips
                7. Approximate nutritional information

                Use simple language and realistic ingredients.
                Mention any extra ingredients required.
                """

                with st.spinner("HerMate is preparing your recipe..."):
                    response = recipe_client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt
                    )

                st.subheader("👩‍🍳 Your Recipe")
                st.markdown(response.text)

            except Exception as error:
                st.error(f"Recipe Assistant Error: {error}")
        else:
            st.warning("Please enter the ingredients first.")


elif page == "🗣️ English Coach":
    st.title("🗣️ HerMate English Coach")
    st.write("Your personal English tutor ❤️")

    mode = st.selectbox(
        "Choose your practice",
        [
            "Daily Conversation",
            "Grammar Correction",
            "Hotel Management Interview",
            "Vocabulary Building",
            "Speaking Practice"
        ]
    )

    user_text = st.text_area(
        "Write your sentence or answer:",
        placeholder="Example: Tell me about yourself."
    )

    if st.button("✨ Help Me Improve"):
        if user_text.strip():
            try:
                english_client = genai.Client(
                    api_key=st.secrets["GEMINI_API_KEY"]
                )

                prompt = f"""
                You are a friendly English teacher.

                Practice mode: {mode}
                Student's answer: {user_text}

                Provide:
                1. Corrected English.
                2. Explanation of mistakes.
                3. A natural version.
                4. Three useful vocabulary words.

                For hotel interviews, provide a professional
                sample answer in simple English.
                """

                with st.spinner("HerMate is helping you..."):
                    response = english_client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt
                    )

                st.subheader("Your English Improvement")
                st.markdown(response.text)

            except Exception as error:
                st.error(f"English Coach Error: {error}")
        else:
            st.warning("Please enter something first.")

else:

    st.title(page)

    st.markdown("""
    <div class="feature">
        <h3>Welcome to HerMate AI ❤️</h3>

        <p>
        This module is part of your personal
        hospitality assistant.
        </p>

        <p>
        We will develop its working features
        step by step.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.info(
        "This module is currently under development. ❤️"
    )
