# Clinic ChatBot

A chatbot for a diagnostic lab (Vijay Diagnostics). It answers questions about test prices, preparation, home sample collection, report times, health packages and branches.

It uses **RAG** (retrieval-augmented generation): it first finds the relevant text in the lab's own document, then asks a language model to answer using only that text.

## How it works
1. `knowledge_base.md` is split into sections and turned into number vectors that capture meaning.
2. These are stored in PostgreSQL with the `pgvector` add-on.
3. For each question, the closest sections are found. Weak matches are dropped.
4. Groq (Llama 3.3 70B) writes the answer. If nothing relevant is found, the bot says so without calling the model.
5. Chats are saved, so follow-up questions work.

The bot is told not to give medical advice or invent prices.

## Tech
FastAPI, PostgreSQL + pgvector, FastEmbed (`all-MiniLM-L6-v2`), Groq, Streamlit

## Run it
You need Python 3.11, Docker and a free [Groq API key](https://console.groq.com/keys).

**Backend**
```bash
cd backend
docker compose up -d                 # starts the database
python -m venv venv
source venv/bin/activate             # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                 # then add your GROQ_API_KEY
```
The database needs the vector add-on switched on once:
```bash
docker exec -it vijay_postgres psql -U vijay_user -d vijay_diagnostics -c "CREATE EXTENSION IF NOT EXISTS vector;"
```
Then load the knowledge base and start the server:
```bash
python -m app.rag.ingest
uvicorn app.main:app --reload
```
**Frontend** (in a second terminal)
```bash
cd frontend
pip install -r requirements.txt
streamlit run app.py
```
It connects to `http://127.0.0.1:8000`. To use another backend, set `API_BASE_URL`.

## API
| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Check the server is running |
| POST | `/chat` | Send `message` and optional `session_id` |
| GET | `/chat/{session_id}/history` | Past messages |

Full docs at `http://127.0.0.1:8000/docs`.

## Test
With the server running: `python test_chat.py`

## Updating the answers
Edit `backend/app/data/knowledge_base.md`, then run `python -m app.rag.ingest` again.


## Author

Annarapu Virupaksh ([@vickysaii](https://github.com/vickysaii))
