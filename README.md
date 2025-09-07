# VectorShift Integrations Assessment

A full-stack assignment integrating Notion, AirTable, and HubSpot with a React frontend and FastAPI backend. Redis is used for caching and credential management.

## Project Structure

```
backend/
  main.py
  redis_client.py
  requirements.txt
  test_server.py
  integrations/
    airtable.py
    hubspot.py
    integration_item.py
    notion.py
frontend/
  package.json
  public/
    index.html
    ...
  src/
    App.js
    data-form.js
    integration-form.js
    integrations/
      airtable.js
      hubspot.js
      notion.js
      slack.js
redis/
  redis-server.exe
  redis-cli.exe
  ...
CREDENTIALS_SETUP.md
README.md
.gitignore
```

## Setup & Usage

1. **Install dependencies:**
   - Backend: `pip install -r backend/requirements.txt`
   - Frontend: `cd frontend && npm install`
2. **Start Redis:**
   - Run `redis/redis-server.exe` (Windows)
3. **Start backend:**
   - `cd backend && uvicorn main:app --reload`
4. **Start frontend:**
   - `cd frontend && npm start`

## Integrations & Credentials

- See [CREDENTIALS_SETUP.md](./CREDENTIALS_SETUP.md) for step-by-step instructions to set up Notion, AirTable, and HubSpot credentials.
- All sensitive keys are replaced with placeholders. Add your own credentials in the respective integration files.

## Features
- React frontend for integration management and data display
- FastAPI backend for API and integration logic
- Redis caching for state and credentials
- Modular integration code for Notion, AirTable, HubSpot

## Testing
- Start with HubSpot (pre-configured)
- Add Notion and AirTable credentials as described in the credentials guide
- Check console output for errors and debugging info

## License
MIT
