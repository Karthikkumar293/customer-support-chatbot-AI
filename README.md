


# 🤖 Customer Support Chatbot using AI & NLP

A smart **AI-powered customer support chatbot** that can handle real-time user queries using Natural Language Processing (NLP), intent classification, and fallback generation with OpenAI GPT.

---

## 🚀 Project Overview


It automates customer support by detecting **intents**, extracting **entities**, and providing appropriate responses 

---

## 🧠 Skills Gained
- Conversational Design  
- NLP (Intent & Entity Recognition)  
- Chatbot Deployment (Telegram & Streamlit)  
- Machine Learning Model Building  
- Integration with OpenAI GPT  

---

## 🧰 Tools & Technologies Used
| Category | Tools |
|-----------|--------|
| **Languages** | Python |
| **Libraries** | Scikit-learn, Pandas, Joblib, Streamlit, python-telegram-bot, OpenAI |
| **AI/NLP** | Rasa (optional), OpenAI GPT |
| **Visualization** | Streamlit App |
| **Version Control** | Git & GitHub |

---

## 🗃 Dataset Used

**Dataset:** [Bitext Gen AI Chatbot Customer Support Dataset](https://www.kaggle.com/datasets/bitext/bitext-gen-ai-chatbot-customer-support-dataset)

- Contains labeled customer support intents such as:  
  *Refund request, Order status, Billing query, Technical issue, Greeting, Goodbye, Human handoff, etc.*



---

## ⚙ Project Structure


customer-support-chatbot-AI/
│
├── data/
│   └── support_conversations.csv        # Dataset file
│
├── models/
│   └── intent_pipeline.joblib           # Trained intent classification model
│
├── data_prep.py                         # Cleans and preprocesses dataset
├── train_intent.py                      # Trains ML model for intent detection
├── entities.py                          # Extracts emails, phone numbers, order IDs
├── openai_fallback.py                   # Uses GPT for fallback responses
├── bot.py                               # Telegram Bot Integration
├── streamlit_app.py                     # Web Interface using Streamlit
├── README.md                            # Project documentation
└── requirements.txt                     # Dependencies list

`

---

## 🔧 Installation and Setup



###  Install Dependencies

bash
pip install -r requirements.txt


###  Prepare Dataset

Download the dataset from [Kaggle](https://www.kaggle.com/datasets/bitext/bitext-gen-ai-chatbot-customer-support-dataset)
Place the cleaned CSV file inside the `data/` folder.

###  Preprocess & Train the Model

bash
python data_prep.py
python train_intent.py


### Run Streamlit Web App

bash
streamlit run streamlit_app.py


###  (Optional) Run Telegram Bot

Set your token:

bash
export TELEGRAM_BOT_TOKEN="your-telegram-token"


Then run:

bash
python bot.py


---

## 🧩 Features

✅ Intent classification using Scikit-learn
✅ Entity extraction (Email, Phone, Order ID)
✅ Fallback responses via OpenAI GPT
✅ Telegram chatbot interface
✅ Streamlit web app interface
✅ Business-ready architecture

---

## 📊 Deliverables

* A **fully functional chatbot** (Telegram + Streamlit)
* **Intent classification model**
* **Business insights dashboard**
* **Smart fallback handling**

---

## 🏆 Author

**Karthik Kumar**




## 💬 Acknowledgements

* **Future Interns** Internship Program
* **Kaggle** for the dataset
* **OpenAI** for GPT fallback API
* **Streamlit** for easy UI building



