from faqs_loader import extract_faqs
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from dotenv import load_dotenv

import os
import requests

from vector_db import search_knowledge

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

conversation_history = []


class ChatRequest(BaseModel):
    message: str


@app.get("/")
def home():

    return {
        "message": "AI Chatbot Running"
    }


@app.post("/chat")
async def chat(req: ChatRequest):

    global conversation_history

    conversation_history.append({
        "role": "user",
        "content": req.message
    })

    recent_messages = conversation_history[-6:]

    combined_query = " ".join([
        msg["content"]
        for msg in recent_messages
        if msg["role"] == "user"
    ])

    context = search_knowledge(combined_query)

    print("\n======================")
    print("QUESTION")
    print("======================")
    print(req.message)

    print("\n======================")
    print("SEMANTIC CONTEXT")
    print("======================")
    print(context[:2000])

    messages = [
        {
            "role": "system",
            "content": f"""
You are a helpful AI assistant.

Answer ONLY using the knowledge base.

If answer is not available,
say:
"I could not find that information."

KNOWLEDGE BASE:
{context}
"""
        }
    ]

    messages.extend(recent_messages)

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": messages,
        "temperature": 0.3,
        "max_tokens": 500
    }

    response = requests.post(
        GROQ_URL,
        headers=headers,
        json=payload
    )

    result = response.json()

    print("\n======================")
    print("GROQ RESPONSE")
    print("======================")
    print(result)

    answer = result["choices"][0]["message"]["content"]

    conversation_history.append({
        "role": "assistant",
        "content": answer
    })

    return {
        "reply": answer
    }


@app.get("/faqs")
def get_faqs():

    faqs = extract_faqs()

    return {
        "total": len(faqs),
        "faqs": faqs
    }