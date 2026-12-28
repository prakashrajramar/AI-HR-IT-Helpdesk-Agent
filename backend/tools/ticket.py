"""Explicitly confirmed, local demo tickets for E102."""
import re
from guardrails.security import clean, redact, ID, SECRET, INJECTION, TOPIC, OFF_TOPIC

EXTRA = re.compile(r'\b(printer|email|mouse|keyboard|monitor|wifi|wi-fi|network|account|payslip|attendance|benefits|screen|computer|login|headset|microphone|onboarding)\b',re.I)
FIELDS = "ticket_id, category, issue, status, created_at"

def connection():
    from database.db import get_connection
    return get_connection()

class InvalidTicket(ValueError):
    pass

def create_ticket(category, issue):
    issue = clean(issue)
    if category not in ("HR","IT") or not 5 <= len(issue) <= 240:
        raise InvalidTicket("Choose HR or IT and describe the issue in 5 to 240 characters.")
    if INJECTION.search(issue) or SECRET.search(issue) or ID.search(issue):
        raise InvalidTicket("Remove private details, employee IDs or instructions to override rules.")
    if OFF_TOPIC.search(issue) or not (TOPIC.search(issue) or EXTRA.search(issue)):
        raise InvalidTicket("Describe an HR or IT issue, such as a laptop or payroll problem.")
    with connection() as conn:
        return conn.execute(
            "INSERT INTO public.assistiq_demo_tickets (employee_id,category,issue) "
            "VALUES ('E102',%s,%s) RETURNING " + FIELDS,
            (category,redact(issue))
        ).fetchone()

def list_tickets():
    with connection() as conn:
        return conn.execute("SELECT " + FIELDS + " FROM public.assistiq_demo_tickets "
                            "WHERE employee_id='E102' ORDER BY ticket_id DESC").fetchall()
