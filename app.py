
import streamlit as st
import joblib
from pathlib import Path
from datetime import datetime

# -----------------------------
# PAGE CONFIGURATION
# -----------------------------
st.set_page_config(
    page_title="SmartSpam | AI Email Security",
    page_icon="🛡️",
    layout="wide"
)

# -----------------------------
# LOAD MACHINE LEARNING MODEL
# -----------------------------
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "spam_classifier.pkl"

@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)

try:
    model = load_model()
except Exception as e:
    st.error(f"Model could not be loaded: {e}")
    st.stop()

# -----------------------------
# CUSTOM CSS
# -----------------------------
st.markdown("""
<style>
.stApp {
    background: #0b1020;
    color: #f8fafc;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1100px;
    padding-top: 2rem;
}

.hero {
    background: linear-gradient(135deg, #172554, #312e81);
    padding: 35px;
    border-radius: 20px;
    border: 1px solid #3730a3;
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 42px;
    margin-bottom: 8px;
}

.hero p {
    color: #cbd5e1;
    font-size: 16px;
}

.panel {
    background: #151d31;
    padding: 25px;
    border-radius: 16px;
    border: 1px solid #29354d;
}

.stTextArea textarea {
    background: #0f172a;
    color: white;
    border: 1px solid #475569;
    border-radius: 12px;
}

.stButton button {
    background: #6366f1;
    color: white;
    border: none;
    border-radius: 10px;
    height: 48px;
    font-weight: bold;
    width: 100%;
}

.stButton button:hover {
    background: #4f46e5;
    color: white;
}

.result {
    padding: 25px;
    border-radius: 15px;
    margin-top: 20px;
    text-align: center;
}

.spam {
    background: #3b1721;
    border: 1px solid #ef4444;
}

.ham {
    background: #123426;
    border: 1px solid #22c55e;
}

.footer {
    color: #94a3b8;
    text-align: center;
    padding: 25px;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# HEADER
# -----------------------------
st.markdown("""
<div class="hero">
    <h1>🛡️ SmartSpam</h1>
    <p>AI-powered message classification and spam detection.</p>
    <p>Protect your inbox with Machine Learning.</p>
</div>
""", unsafe_allow_html=True)

# -----------------------------
# MAIN INPUT
# -----------------------------
left, right = st.columns([1.5, 1])

with left:
    st.markdown("### 📩 Analyze your message")

    message = st.text_area(
        "Paste your email or message below",
        height=220,
        placeholder="Example: Congratulations! You have won a free prize. Click here now..."
    )

    check = st.button("🔍 Check Message")

    st.caption("Your message is processed locally by the trained model.")

with right:
    st.markdown("### ⚡ How it works")

    st.markdown("""
    <div class="panel">
        <h3>01. Input</h3>
        <p>Enter your email or message.</p>
        <h3>02. AI Analysis</h3>
        <p>TF-IDF converts text into numerical features.</p>
        <h3>03. Prediction</h3>
        <p>Naive Bayes classifies the message.</p>
        <h3>04. Result</h3>
        <p>See whether your message is Spam or Not Spam.</p>
    </div>
    """, unsafe_allow_html=True)

# -----------------------------
# SESSION HISTORY
# -----------------------------
if "history" not in st.session_state:
    st.session_state.history = []

# -----------------------------
# PREDICTION
# -----------------------------
if check:
    if not message.strip():
        st.warning("Please enter a message first.")

    else:
        prediction = model.predict([message])[0]
        probabilities = model.predict_proba([message])[0]
        class_names = model.classes_

        confidence = max(probabilities) * 100

        st.markdown("---")
        st.markdown("### 📊 Classification Result")

        if prediction == "spam":
            st.markdown("""
            <div class="result spam">
                <h1>🚨 SPAM DETECTED</h1>
                <p>This message was classified as spam.</p>
            </div>
            """, unsafe_allow_html=True)

        else:
            st.markdown("""
            <div class="result ham">
                <h1>✅ NOT SPAM</h1>
                <p>This message was classified as legitimate.</p>
            </div>
            """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Prediction confidence", f"{confidence:.2f}%")

        with col2:
            st.metric("Classification", prediction.upper())

        st.caption(
            "Confidence is the model's estimated class probability, "
            "not a guarantee that the classification is correct."
        )

        st.progress(float(confidence / 100))

        st.session_state.history.insert(0, {
            "time": datetime.now().strftime("%H:%M:%S"),
            "message": message[:60],
            "prediction": prediction.upper()
        })

# -----------------------------
# HISTORY
# -----------------------------
st.markdown("---")
st.markdown("### 🕘 Recent classifications")

if st.session_state.history:

    for item in st.session_state.history[:5]:
        icon = "🚨" if item["prediction"] == "SPAM" else "✅"

        st.write(
            f'{icon} **{item["prediction"]}** — '
            f'{item["message"]} ({item["time"]})'
        )

    if st.button("Clear history"):
        st.session_state.history = []
        st.rerun()

else:
    st.info("Your classification history will appear here.")

# -----------------------------
# FOOTER
# -----------------------------
st.markdown("""
<div class="footer">
    SMARTSPAM | Built with Python, Streamlit and Machine Learning
    <br>
    Educational project — always verify suspicious messages independently.
</div>
""", unsafe_allow_html=True)
