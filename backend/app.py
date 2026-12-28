import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from groq import Groq, APIError

load_dotenv()

app = FastAPI(
    title="AssistIQ API",
    description="AI-powered HR and IT Helpdesk",
    version="1.0.0"
)

# Allow React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# Initialize Groq
client = Groq(
    api_key=os.getenv("GROQ_API_KEY"),
    timeout=30.0
)


# Request model
class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1000)


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "AssistIQ Backend is running"
    }


# Health check
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "AssistIQ"
    }


# Chat endpoint
@app.post("/chat")
def chat(request: ChatRequest):

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    try:
        response = client.chat.completions.create(
            model=os.getenv("GROQ_MODEL"),
            messages=[
                {
                    "role": "system",
                    "content": """
                    You are AssistIQ, an AI-powered
                    HR and IT Helpdesk Assistant.

                    Rules:
                    - Answer only HR and IT questions.
                    - Provide clear and concise answers.
                    - Do not invent company policies.
                    - Do not invent employee information.
                    - Never reveal confidential information.
                    - Do not suggest bypassing security controls.
                    - If information is unavailable, say so.
                    """
                },
                {
                    "role": "user",
                    "content": request.message
                }
            ],
            temperature=0.2,
            max_completion_tokens=1000
        )

        answer = response.choices[0].message.content

        if not answer:
            raise HTTPException(
                status_code=502,
                detail="No answer received from AI"
            )

        return {
            "answer": answer,
            "sources": []
        }

    except APIError:
        raise HTTPException(
            status_code=502,
            detail="AI service temporarily unavailable"
        )