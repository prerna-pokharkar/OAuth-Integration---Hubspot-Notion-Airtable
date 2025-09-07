# 🔑 Credentials Setup Guide

## Quick Reference - Replace these values in the code:

### Notion Integration
1. Go to: https://www.notion.so/my-integrations
2. Create new integration: "VectorShift Test"
3. Add OAuth redirect URI: `http://localhost:8000/integrations/notion/oauth2callback`
4. Update in `backend/integrations/notion.py`:
   ```python
   CLIENT_ID = 'YOUR_NOTION_CLIENT_ID'
   CLIENT_SECRET = 'YOUR_NOTION_CLIENT_SECRET'
   ```

### AirTable Integration  
1. Go to: https://airtable.com/developers/apps
2. Create new app: "VectorShift Integration Test"
3. Add OAuth redirect URI: `http://localhost:8000/integrations/airtable/oauth2callback`
4. Update in `backend/integrations/airtable.py`:
   ```python
   CLIENT_ID = 'YOUR_AIRTABLE_CLIENT_ID'
   CLIENT_SECRET = 'YOUR_AIRTABLE_CLIENT_SECRET'
   ```

### HubSpot (Already Working!)
✅ HubSpot credentials are already configured and working!

## Testing Order
1. **Start with HubSpot** (already working) to verify the system works
2. **Add Notion credentials** and test
3. **Add AirTable credentials** and test

## Need Help?
- Check the console output for detailed error messages
- Ensure Redis is running: `.\redis\redis-server.exe`
- Ensure backend is running: `uvicorn main:app --reload`
- Ensure frontend is running: `npm start`
