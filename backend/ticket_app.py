from typing import Literal
from fastapi import HTTPException, Request
from pydantic import BaseModel, Field, ConfigDict
from starlette.responses import JSONResponse
from guarded_app import app
from tools.ticket import InvalidTicket, create_ticket, list_tickets

class Ticket(BaseModel):
    model_config = ConfigDict(extra="forbid")
    category: Literal["HR","IT"]
    issue: str = Field(min_length=5,max_length=240)

@app.middleware("http")
async def ticket_validation(request: Request, call_next):
    response = await call_next(request)
    if request.url.path == "/tickets":
        if response.status_code == 422:
            return JSONResponse({"detail":"Choose HR or IT and enter 5 to 240 characters."},422)
        response.headers["Cache-Control"] = "no-store"
    return response

def run_tool(fn,*args):
    try:
        return fn(*args)
    except InvalidTicket as exc:
        raise HTTPException(400,str(exc)) from None
    except Exception:
        raise HTTPException(503,"Check the ticket database setup and refresh the list.") from None

@app.post("/tickets",status_code=201)
def submit_ticket(body:Ticket):
    return run_tool(create_ticket,body.category,body.issue)

@app.get("/tickets")
def my_tickets():
    return run_tool(list_tickets)
