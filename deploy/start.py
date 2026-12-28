import os
import sys
from pathlib import Path
from dotenv import set_key

# The stdio MCP child loads database settings from backend/.env.
# Keep the Groq key and postgres admin password out of that file.
env = Path("/app/.env")
env.unlink(missing_ok=True)
env.touch(mode=0o600)
for key in ("DB_HOST","DB_PORT","DB_NAME","DB_USER","DB_PASSWORD"):
    set_key(str(env), key, os.environ[key])

from database.db import get_connection
with get_connection() as conn:
    row = conn.execute("SELECT remaining_leaves FROM leave_balances WHERE employee_id='E102'").fetchone()
    if not row:
        raise RuntimeError("Missing demo employee E102. Check database/init.sql.")
    conn.execute("SELECT ticket_id FROM public.assistiq_demo_tickets LIMIT 1")
os.execv(sys.executable,[sys.executable,"-m","uvicorn","ticket_app:app","--host","0.0.0.0","--port","8000"])
