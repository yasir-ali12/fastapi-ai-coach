import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi.middleware.cors import CORSMiddleware
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlmodel import Field as SQLField, Session, SQLModel, col, create_engine, select

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# 1. Database file setup (isi folder mein coach.db banegi)
sqlite_url = "sqlite:///coach.db"
engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})


# 2. Database Table ka structure (har row mein yeh 4 columns honge)
class CoachLog(SQLModel, table=True):
    id: int | None = SQLField(default=None, primary_key=True)
    question: str
    ai_reply: str
    created_at: str = SQLField(default_factory=lambda: datetime.now(timezone.utc).isoformat())


# 3. Server start hote hi database table khud bana dena
@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(engine)
    yield


app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AIRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=500)


@app.get("/")
def home():
    return {"status": "online", "message": "Yasir ka AI Backend + Database chal raha hai!"}


@app.post("/ai-coach")
def ask_ai_coach(req: AIRequest):
    if not GROQ_API_KEY:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY .env file mein nahi mili")

    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "openai/gpt-oss-20b",
        "messages": [
            {
                "role": "system",
                "content": "You are a concise, practical AI engineering mentor. Give a 3-step actionable answer.",
            },
            {"role": "user", "content": req.topic},
        ],
    }

    response = httpx.post(url, headers=headers, json=payload, timeout=30.0)
    if response.status_code != 200:
        raise HTTPException(status_code=502, detail=f"AI Provider Error: {response.text}")

    ai_reply = response.json()["choices"][0]["message"]["content"]

    # 4. Jawab ko Database mein save karna
    log_entry = CoachLog(question=req.topic, ai_reply=ai_reply)
    with Session(engine) as session:
        session.add(log_entry)
        session.commit()
        session.refresh(log_entry)

    return log_entry


@app.get("/history")
def get_history():
    with Session(engine) as session:
        logs = session.exec(select(CoachLog).order_by(col(CoachLog.id).desc())).all()
        return logs


@app.delete("/history/{log_id}")
def delete_history(log_id: int):
    with Session(engine) as session:
        log = session.get(CoachLog, log_id)
        if not log:
            raise HTTPException(status_code=404, detail="Record nahi mila")
        session.delete(log)
        session.commit()
        return {"deleted": True, "id": log_id}