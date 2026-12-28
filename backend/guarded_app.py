from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from guardrails.security import guarded_agent

app = FastAPI(title="AssistIQ guarded demo")
app.add_middleware(CORSMiddleware,
    allow_origins=["http://localhost:5173","http://127.0.0.1:5173"],
    allow_methods=["GET","POST"],allow_headers=["Content-Type"])

class ChatRequest(BaseModel):
    message: str = Field(min_length=1,max_length=1000)

@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return JSONResponse(status_code=422,content={"detail":"Provide a message of 1 to 1000 characters."})

@app.get("/")
@app.get("/health")
def health():
    return {"status":"healthy","service":"AssistIQ","guardrails":True}

@app.post("/chat")
async def chat(body:ChatRequest):
    try:
        return await guarded_agent(body.message)
    except Exception as exc:
        print("Agent error:",type(exc).__name__)
        raise HTTPException(status_code=502,detail="Helpdesk unavailable.") from None
