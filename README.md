# Multi-Tenant Notes API (FastAPI + MongoDB)

A clean, tenant-aware Notes API with role-based access control.

## Features
- Organizations (tenants)
- Users with roles: reader, writer, admin
- Notes per organization, strict isolation
- Header-based auth: `X-Org-ID`, `X-User-ID`
- Async MongoDB via Motor
- Minimal permission tests

## Endpoints
- POST `/organizations/` — create organization
- POST `/organizations/{org_id}/users/` — create user in org
- POST `/notes/` — create note (writer/admin)
- GET `/notes/` — list notes in current org (all roles)
- GET `/notes/{id}` — get note in current org (all roles)
- DELETE `/notes/{id}` — delete note (admin)

## Quickstart (local)

1. Install dependencies

```powershell
# from repo root
"C:/Users/DAVID IDUATE/Desktop/BLUETECH SOLUTIONS/.venv/Scripts/python.exe" -m pip install -r requirements.txt
```

2. Run MongoDB
- Option A: Local MongoDB on `mongodb://localhost:27017`
- Option B: Use Docker (see docker-compose below)

3. Run the API

```powershell
# Windows PowerShell
"C:/Users/DAVID IDUATE/Desktop/BLUETECH SOLUTIONS/.venv/Scripts/python.exe" -m uvicorn app.main:app --reload --port 8000
```

4. Try it

```powershell
# Create org
$org = Invoke-RestMethod -Method Post -Uri http://localhost:8000/organizations/ -ContentType application/json -Body '{"name":"Acme"}'
$org

# Create user (writer)
$user = Invoke-RestMethod -Method Post -Uri ("http://localhost:8000/organizations/{0}/users/" -f $org.id) -ContentType application/json -Body '{"name":"Wendy","role":"writer"}'
$user

# Create a note (writer/admin only)
Invoke-RestMethod -Method Post -Uri http://localhost:8000/notes/ -ContentType application/json -Headers @{"X-Org-ID"=$org.id;"X-User-ID"=$user.id} -Body '{"title":"Hello","content":"World"}'

# List notes
Invoke-RestMethod -Method Get -Uri http://localhost:8000/notes/ -Headers @{"X-Org-ID"=$org.id;"X-User-ID"=$user.id}
```

## Tests

- Unit tests for permission dependencies (no DB required):

```powershell
"C:/Users/DAVID IDUATE/Desktop/BLUETECH SOLUTIONS/.venv/Scripts/python.exe" -m pytest -q
```

## Docker (optional)

```yaml
# docker-compose.yml
version: "3.8"
services:
  mongo:
    image: mongo:7
    ports:
      - "27017:27017"
    volumes:
      - mongo_data:/data/db
  api:
    build: .
    environment:
      - MONGODB_URI=mongodb://mongo:27017
      - MONGODB_DB=notes_api
    ports:
      - "8000:8000"
    depends_on:
      - mongo
volumes:
  mongo_data:
```

```dockerfile
# Dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

To run with Docker:

```powershell
# Save the snippets above as docker-compose.yml and Dockerfile
# then run:
docker compose up --build
```

## Notes
- This implementation uses headers `X-Org-ID` and `X-User-ID` for simplicity.
- MongoDB collections: organizations, users, notes. Indexes are created on startup.
- Extend with more robust auth (JWT) and additional tests as desired.

## Troubleshooting

### ServerSelectionTimeoutError on startup

If you see an error like:

> ServerSelectionTimeoutError: localhost:27017: No connection could be made because the target machine actively refused it

It means MongoDB isn't running. Fix it by one of the following:

- Start MongoDB with Docker (recommended):

```powershell
docker compose up -d mongo
```

- Or install MongoDB locally and run it on port 27017, then restart the API.

Tip: You can also point the API at a remote MongoDB by setting environment variables before launching:

```powershell
$env:MONGODB_URI = "mongodb://localhost:27017"; $env:MONGODB_DB = "notes_api"; uvicorn app.main:app --reload --port 8000
```

The app now waits and retries index creation until MongoDB is reachable, so the startup logs may show brief retry warnings until the database is ready.
