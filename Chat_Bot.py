

import pandas as pd
import re
import json
from pathlib import Path

DATA_PATH = Path("data/support_conversations.csv")
OUT_PATH = Path("data/processed_intents.json")

def clean_text(t: str) -> str:
    t = t.lower().strip()
    t = re.sub(r"https?://\S+|www\.\S+", "", t)
    t = re.sub(r"[^a-z0-9\s\?\!\@\+\-\.\,']", " ", t)
    t = re.sub(r"\s+", " ", t)
    return t.strip()

def load_and_prepare():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"{DATA_PATH} missing. Place the dataset CSV here.")
    df = pd.read_csv(DATA_PATH)
    # expecting columns "text" and "intent"
    if "text" not in df.columns or "intent" not in df.columns:
        raise ValueError("CSV must have columns 'text' and 'intent'")
    df = df.dropna(subset=["text", "intent"])
    df["text"] = df["text"].astype(str).map(clean_text)
    df = df.drop_duplicates(subset=["text", "intent"])
    out = {}
    for intent, group in df.groupby("intent"):
        out[intent] = group["text"].tolist()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w", encoding="utf8") as f:
        json.dump(out, f, indent=2)
    print(f"Processed intents saved to {OUT_PATH}")

if _name_ == "_main_":
    load_and_prepare()

import json
from pathlib import Path
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

DATA_JSON = Path("data/processed_intents.json")
MODEL_PATH = Path("models/intent_pipeline.joblib")

def load_data():
    with DATA_JSON.open(encoding="utf8") as f:
        data = json.load(f)
    texts, labels = [], []
    for intent, examples in data.items():
        for ex in examples:
            texts.append(ex)
            labels.append(intent)
    return texts, labels

def train_and_save():
    texts, labels = load_data()
    if len(texts) < 10:
        raise ValueError("Not enough training data.")
    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels
    )
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1,2), min_df=1, max_df=0.95)),
        ("clf", LogisticRegression(max_iter=500))
    ])
    pipeline.fit(X_train, y_train)
    preds = pipeline.predict(X_test)
    print("=== Classification Report ===")
    print(classification_report(y_test, preds))
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)
    print(f"Saved model to {MODEL_PATH}")

if _name_ == "_main_":
    train_and_save()



import re

EMAIL_RE = re.compile(r"\b[\w\.-]+@[\w\.-]+\.\w{2,4}\b")
PHONE_RE = re.compile(r"\b(?:\+?\d{1,4}[-.\s]?)?(?:\d{6,12})\b")
ORDER_RE = re.compile(r"\border\s?id\s?(?:[:#\s\-]*)?(\d{3,})\b|\border\s(\d{3,})\b")

def extract_entities(text: str):
    text = text or ""
    entities = {}
    emails = EMAIL_RE.findall(text)
    phones = PHONE_RE.findall(text)
    order_matches = ORDER_RE.findall(text)
    if emails:
        entities["email"] = emails
    if phones:
        entities["phone"] = phones
    orders = []
    for m in order_matches:
        orders.extend([x for x in m if x])
    if orders:
        entities["order_id"] = orders
    return entities



import os
try:
    import openai
except ImportError:
    openai = None

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "<PUT_YOUR_KEY_HERE>")

def generate_response(user_message: str, context=None, max_tokens=120):
    if openai is None:
        return "OpenAI package not installed. Cannot fallback."
    if not (OPENAI_API_KEY and OPENAI_API_KEY != "<PUT_YOUR_KEY_HERE>"):
        return "No OpenAI API key configured."
    openai.api_key = OPENAI_API_KEY
    prompt = f"You are a friendly, concise customer support assistant.\nContext: {context}\nUser: {user_message}\nAssistant:"
    try:
        resp = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[{"role":"system","content":"You are a helpful assistant."},
                      {"role":"user","content":prompt}],
            max_tokens=max_tokens,
            temperature=0.2,
        )
        text = resp["choices"][0]["message"]["content"].strip()
        return text
    except Exception as e:
        return "Sorry — fallback failed."



import os
import logging
from pathlib import Path
import joblib
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from entities import extract_entities
from openai_fallback import generate_response

MODEL_PATH = Path("models/intent_pipeline.joblib")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "<PUT_BOT_TOKEN_HERE>")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(_name_)

intent_model = None
if MODEL_PATH.exists():
    intent_model = joblib.load(MODEL_PATH)
    logger.info("Loaded intent model.")
else:
    logger.warning("Intent model not found. Train first.")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hello! I'm SupportBot. How can I help?")

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Ask me about orders, refunds, technical issues, etc.")

async def human(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Okay, connecting you to human support (simulated).")

def route_intent(intent, text, entities):
    handlers = {
        "greeting": lambda t,e: "Hi! How can I assist you today?",
        "order_status": lambda t,e: (
            f"I found: {entities.get('order_id',entities.get('email',entities.get('phone','no contact found')))}. "
            "Please share your order ID if not already provided."
        ),
        "refund": lambda t,e: "I can help with refunds. Please share order ID & reason.",
        "technical_issue": lambda t,e: "Please describe the issue and any error message.",
        "faq_hours": lambda t,e: "We operate 9 AM to 7 PM, Mon-Sat.",
        "faq_shipping": lambda t,e: "Delivery is usually 3–7 business days.",
        "thanks": lambda t,e: "You're welcome! Anything else I can assist with?",
        "goodbye": lambda t,e: "Goodbye and take care!",
        "billing_query": lambda t,e: "Tell me the transaction or invoice details and I can help.",
        "human_handoff": lambda t,e: "Connecting to a human agent now (simulated).",
    }
    if intent in handlers:
        try:
            return handlers[intent](text, entities)
        except:
            return None
    return None

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text or ""
    lower = text.lower()
    entities = extract_entities(lower)
    reply = None
    if intent_model:
        try:
            pred = intent_model.predict([lower])[0]
            proba = max(intent_model.predict_proba([lower])[0])
            logger.info(f"Intent {pred} (p={proba:.2f})")
            if proba > 0.5:
                reply = route_intent(pred, lower, entities)
        except Exception as e:
            logger.exception("Prediction error")
    if not reply:
        # fallback
        reply = generate_response(text, context={"entities":entities})
    await update.message.reply_text(reply)

def main():
    token = TELEGRAM_TOKEN
    if not token or token == "<PUT_BOT_TOKEN_HERE>":
        logger.error("Set TELEGRAM_BOT_TOKEN variable.")
        return
    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("human", human))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    logger.info("Bot starting...")
    app.run_polling()

if _name_ == "_main_":
    main()



# File: streamlit_app.py
import streamlit as st
from pathlib import Path
import joblib
from entities import extract_entities
from openai_fallback import generate_response

MODEL_PATH = Path("models/intent_pipeline.joblib")

st.set_page_config(page_title="Support Chatbot", layout="centered")
st.title("Support Chatbot Demo")

if MODEL_PATH.exists():
    intent_model = joblib.load(MODEL_PATH)
    st.success("Intent model loaded.")
else:
    intent_model = None
    st.warning("No model found. Train with train_intent.py")

if "history" not in st.session_state:
    st.session_state.history = []

def send_message(msg: str):
    entities = extract_entities(msg.lower())
    reply = None
    if intent_model:
        try:
            pred = intent_model.predict([msg.lower()])[0]
            proba = max(intent_model.predict_proba([msg.lower()])[0])
            if proba > 0.5:
                # simple mapping
                reply = f"(Intent: {pred}, p={proba:.2f}) " + {
                    "greeting":"Hello! How can I help?",
                    "order_status":"Please share your order ID.",
                    "refund":"I'll help with refunds. Give me order ID & reason.",
                    "technical_issue":"Please describe the issue.",
                }.get(pred, "I can help with that.")
        except Exception as e:
            reply = None
    if not reply:
        reply = generate_response(msg)
    st.session_state.history.append(("You", msg))
    st.session_state.history.append(("Bot", reply))

with st.form("chat"):
    user_input = st.text_input("You:", "")
    submitted = st.form_submit_button("Send")
    if submitted and user_input:
        send_message(user_input)

st.markdown("### Conversation")
for who, txt in st.session_state.history[::-1]:
    if who == "You":
        st.markdown(f"*You:* {txt}")
    else:
        st.markdown(f"*Bot:* {txt}")