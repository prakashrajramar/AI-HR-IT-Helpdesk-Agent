# AssistIQ local Docker demo

Merge this folder into the project root, next to backend and frontend. Back up any existing docker-compose.yml and .dockerignore first. The two image recipes live in deploy. The existing backend Dockerfile is unused.

Use Docker Desktop with Linux containers. In a PowerShell terminal at the project root with the Python virtual environment active, run:

```powershell
python deploy/setup.py
docker version
docker compose version
docker compose --env-file deploy/.env config --quiet
docker compose --env-file deploy/.env up --build -d
docker compose --env-file deploy/.env ps
```

Stop the previous Vite and Uvicorn terminals with Ctrl+C before starting Compose. Leave Windows PostgreSQL running. Only localhost ports 5173 and 8000 are published. Use http://127.0.0.1:5173 and http://127.0.0.1:8000/health. Check the microphone permission again if you switch from localhost to 127.0.0.1.

## What the setup does

- Reads GROQ_API_KEY and GROQ_MODEL from backend/.env and creates deploy/.env with a copy of the Groq configuration and two random passwords. It keeps existing values on later runs. If the Groq key changes, update deploy/.env too. Keep both private. Avoid sharing expanded Compose configuration.
- Starts a separate PostgreSQL 17 database in a named volume. On its first start it runs backend/database/init.sql, deploy/role.sql and backend/database/tickets.sql in order. Keep the three CREATE TABLE statements and both sample inserts in init.sql. Existing Windows tickets are not copied.
- Builds the policy index from the two text files and runs offline guardrail and ticket tests during the API build. The API runs ticket_app and launches the MCP server as a child process when requested. The demo identity is fixed to E102. Use fictional data only.
- Builds React with the existing npm lock file and serves static files through Nginx. The browser uses the Step 7 and 18 URLs on port 8000. This configuration is for local demos only.

## Check the running containers

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
python backend/validate_assignment.py
```

Review the actual results. Check a policy citation, eight remaining leave days for E102 and a blocked prompt. Create a demo ticket, refresh the browser and verify the ticket ID. Check voice manually. Rebuild after changing the frontend, backend or policies.

## Stop or troubleshoot

```powershell
docker compose --env-file deploy/.env logs --tail 60 db api web
docker compose --env-file deploy/.env down
```

The normal down command keeps the database volume. Keep deploy/.env together with that volume. If SQL initialization fails, inspect the database logs before retrying. A partially initialized database may require repair. Avoid deleting volumes containing tickets you need.
