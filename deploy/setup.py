"""Validate the Step 18 layout and create local Compose secrets once."""
from pathlib import Path
import secrets
import re
from dotenv import dotenv_values

root = Path(__file__).resolve().parents[1]
expected = """
backend/ticket_app.py backend/guarded_app.py backend/guardrails/security.py
backend/agents/agent.py backend/tools/ticket.py backend/mcp_server/client.py
backend/mcp_server/server.py backend/rag/ingest.py backend/rag/retriever.py
backend/rag/rag_chain.py backend/documents/hr_policy.txt backend/documents/it_policy.txt
backend/database/init.sql backend/database/db.py backend/database/tickets.sql
backend/test_guardrails.py backend/test_tickets.py frontend/package.json
frontend/package-lock.json frontend/src/App.jsx frontend/src/chat.mjs frontend/index.html
""".split()
missing = [p for p in expected if not (root/p).is_file() or not (root/p).stat().st_size]
if missing:
    raise SystemExit("Missing or empty files:\n" + "\n".join(missing))
sql = (root/"backend/database/init.sql").read_text(encoding="utf-8-sig")
if not all(s in sql.lower() for s in ("employees","leave_balances","support_tickets","e102","insert into")):
    raise SystemExit("Check init.sql for all three tables and both demo INSERT statements.")
if re.search(r"(?im)^\s*(create\s+(database|user|role)|\\c\b)",sql):
    raise SystemExit("Use only the table definitions and sample inserts in init.sql. Compose sets up the database and role.")
target = root/"deploy/.env"
if target.exists():
    config = dotenv_values(target)
    if not all(config.get(k) for k in ("ADMIN_PASSWORD","APP_PASSWORD","GROQ_API_KEY")):
        raise SystemExit("Check deploy/.env for blank values. Keep the original database passwords.")
    print("Layout OK. Existing deploy/.env preserved.")
else:
    cfg = dotenv_values(root/"backend/.env")
    api = cfg.get("GROQ_API_KEY") or ""
    model = cfg.get("GROQ_MODEL") or "openai/gpt-oss-20b"
    if not re.fullmatch(r"[\w.-]+",api) or not re.fullmatch(r"[\w./:-]+",model):
        raise SystemExit("Check GROQ_API_KEY and GROQ_MODEL in backend/.env.")
    with target.open("x",encoding="utf-8") as out:
        out.write(f"ADMIN_PASSWORD={secrets.token_hex(24)}\nAPP_PASSWORD={secrets.token_hex(24)}\n")
        out.write(f"GROQ_API_KEY={api}\nGROQ_MODEL={model}\n")
    target.chmod(0o600)
    print("Layout OK. Created private deploy/.env. Keep this file for future starts.")
