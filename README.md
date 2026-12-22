# 🏥 Clinic ChatBot: an AI front desk for a diagnostic lab

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white) ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white) ![Groq](https://img.shields.io/badge/Groq-F55036?style=for-the-badge&logo=lightning&logoColor=white)

Patients ring a lab with the same questions all day: *"How much is this test?"*, *"Do I need to fast?"*, *"Can you collect the sample from home?"* This chatbot answers them instantly, using **only the lab's own information**, so it does not make up prices or timings.

Built for **Vijay Diagnostics**, a diagnostic lab chain in Hyderabad.

---

## ✨ What it can do

| | Feature | Example question |
|---|---|---|
| 💰 | Test prices | *What's the cost of a Lipid Profile test?* |
| ⏰ | Preparation and fasting | *Do I need to fast for a Thyroid test?* |
| 📦 | Health packages | *What's in the Comprehensive Health Checkup?* |
| 🏠 | Home sample collection | *How does home sample collection work?* |
| 📍 | Branches and timings | *Which branches are open on Sunday?* |
| 📄 | Reports, payment, insurance | *When will I get my report?* |

## 🛡️ Why you can trust the answers

- **Grounded:** the model is told to answer only from the retrieved text.
- **Honest when unsure:** off-topic questions get a polite "I don't have that information", without calling the model at all.
- **No medical advice:** it never interprets test results.
- **Shows its sources:** every reply returns the text it was based on.
- **Remembers the chat:** follow-ups like *"does it need fasting?"* work.

---

## 🧠 How it works

This is **RAG** (retrieval-augmented generation): find the right information first, then let the AI write the answer.

```mermaid
flowchart LR
    A[👤 Patient question] --> B[Turn question into numbers]
    B --> C[(🗄️ Search the lab's knowledge base)]
    C --> D{Relevant text found?}
    D -- Yes --> E[🤖 Llama 3.3 writes the answer]
    D -- No --> F[🙏 Polite fallback reply]
    E --> G[💬 Answer + sources]
    F --> G
```

## 🛠️ Tech stack

| Part | Tool |
|---|---|
| Chat screen | Streamlit |
| Server | FastAPI |
| Database and search | PostgreSQL + pgvector |
| Text-to-numbers (embeddings) | FastEmbed, `all-MiniLM-L6-v2` (runs locally, free) |
| Language model | Llama 3.3 70B on Groq |

---

## 🚀 Getting started

**You need:** Python 3.11, Docker and a free [Groq API key](https://console.groq.com/keys).

### 1️⃣ Start the database and server
```bash
cd backend
docker compose up -d
docker exec -it vijay_postgres psql -U vijay_user -d vijay_diagnostics -c "CREATE EXTENSION IF NOT EXISTS vector;"

python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # add your GROQ_API_KEY

python -m app.rag.ingest          # load the knowledge base
uvicorn app.main:app --reload
```

### 2️⃣ Start the chat screen (new terminal)
```bash
cd frontend
pip install -r requirements.txt
streamlit run app.py
```
It connects to `http://127.0.0.1:8000`. Set `API_BASE_URL` to use another server.

---

## 📡 API

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Is the server running? |
| `POST` | `/chat` | Send `message` (and `session_id` for follow-ups) |
| `GET` | `/chat/{session_id}/history` | Past messages |

Interactive docs: `http://127.0.0.1:8000/docs`

## 📂 Project structure
```
backend/
  app/
    data/knowledge_base.md   ← the lab's information
    rag/                     ← splitting, embeddings, search, answering
    routers/chat.py          ← chat endpoints
  test_chat.py               ← end-to-end checks
frontend/app.py              ← chat screen
```

## 🧪 Testing
With the server running: `python test_chat.py`. It checks prices, follow-ups, off-topic handling, history and error cases.

## ✏️ Change what the bot knows
Edit `knowledge_base.md`, then run `python -m app.rag.ingest` again. No model training needed, so the same design works for another clinic.

---

## 👨‍💻 Author

**Annarapu Virupaksh (Vicky)**
Generative AI · Agentic AI · Computer Vision
GitHub: [@vickysaii](https://github.com/vickysaii)

⭐ If this project helped you, give it a [star](https://github.com/vickysaii/Clinical-ChatBot).
