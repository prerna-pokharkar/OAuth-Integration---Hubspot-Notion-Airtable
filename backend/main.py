from fastapi import FastAPI, Form, Request
from fastapi.middleware.cors import CORSMiddleware

from integrations.airtable import authorize_airtable, get_items_airtable, oauth2callback_airtable, get_airtable_credentials
from integrations.notion import authorize_notion, get_items_notion, oauth2callback_notion, get_notion_credentials
from integrations.hubspot import authorize_hubspot, get_hubspot_credentials, get_items_hubspot, oauth2callback_hubspot

app = FastAPI()

origins = [
    "http://localhost:3000",  # React app address
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get('/')
def read_root():
    return {'Ping': 'Pong'}


# Airtable
@app.post('/integrations/airtable/authorize')
async def authorize_airtable_integration(user_id: str = Form(...), org_id: str = Form(...)):
    return await authorize_airtable(user_id, org_id)

@app.get('/integrations/airtable/oauth2callback')
async def oauth2callback_airtable_integration(request: Request):
    return await oauth2callback_airtable(request)

@app.post('/integrations/airtable/credentials')
async def get_airtable_credentials_integration(user_id: str = Form(...), org_id: str = Form(...)):
    return await get_airtable_credentials(user_id, org_id)

@app.post('/integrations/airtable/load')
async def get_airtable_items(credentials: str = Form(...)):
    import json
    from fastapi import HTTPException
    
    try:
        print(f"DEBUG: Received AirTable credentials type: {type(credentials)}")
        
        items = await get_items_airtable(credentials)
        
        # Convert IntegrationItem objects to dictionaries for JSON serialization
        serialized_items = [item.to_dict() for item in items]
        
        print(f"\n=== AirTable Integration Items ({len(items)} total) ===")
        for i, item in enumerate(items, 1):
            print(f"{i}. {item.type.upper()}: {item.name} (ID: {item.id})")
            print()
        
        return {
            "message": f"Successfully loaded {len(items)} AirTable items",
            "items": serialized_items,
            "count": len(items)
        }
    except Exception as e:
        error_msg = f"Error loading AirTable data: {str(e)}"
        print(f"DEBUG AirTable Error: {error_msg}")
        raise HTTPException(status_code=500, detail=error_msg)


# Notion
@app.post('/integrations/notion/authorize')
async def authorize_notion_integration(user_id: str = Form(...), org_id: str = Form(...)):
    return await authorize_notion(user_id, org_id)

@app.get('/integrations/notion/oauth2callback')
async def oauth2callback_notion_integration(request: Request):
    return await oauth2callback_notion(request)

@app.post('/integrations/notion/credentials')
async def get_notion_credentials_integration(user_id: str = Form(...), org_id: str = Form(...)):
    return await get_notion_credentials(user_id, org_id)

@app.post('/integrations/notion/load')
async def get_notion_items(credentials: str = Form(...)):
    import json
    from fastapi import HTTPException
    
    try:
        print(f"DEBUG: Received Notion credentials type: {type(credentials)}")
        print(f"DEBUG: Received Notion credentials value: {credentials[:100]}...")  # Only first 100 chars for safety
        
        items = await get_items_notion(credentials)
        
        # Convert IntegrationItem objects to dictionaries for JSON serialization
        serialized_items = [item.to_dict() for item in items]
        
        print(f"\n=== Notion Integration Items ({len(items)} total) ===")
        for i, item in enumerate(items, 1):
            print(f"{i}. {item.type.upper()}: {item.name} (ID: {item.id})")
            if item.creation_time:
                print(f"   Created: {item.creation_time}")
            if item.parent_id:
                print(f"   Parent ID: {item.parent_id}")
            print()
        
        return {
            "message": f"Successfully loaded {len(items)} Notion items",
            "items": serialized_items,
            "count": len(items)
        }
    except Exception as e:
        error_msg = f"Error loading Notion data: {str(e)}"
        print(f"DEBUG Notion Error: {error_msg}")
        print(f"DEBUG Error type: {type(e)}")
        import traceback
        print(f"DEBUG Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=error_msg)

# HubSpot
@app.post('/integrations/hubspot/authorize')
async def authorize_hubspot_integration(user_id: str = Form(...), org_id: str = Form(...)):
    return await authorize_hubspot(user_id, org_id)

@app.get('/integrations/hubspot/oauth2callback')
async def oauth2callback_hubspot_integration(request: Request):
    return await oauth2callback_hubspot(request)

@app.post('/integrations/hubspot/credentials')
async def get_hubspot_credentials_integration(user_id: str = Form(...), org_id: str = Form(...)):
    return await get_hubspot_credentials(user_id, org_id)

@app.post('/integrations/hubspot/load')
async def get_hubspot_items_integration(credentials: str = Form(...)):
    import json
    from fastapi import HTTPException
    
    try:
        print(f"DEBUG: Received credentials type: {type(credentials)}")
        print(f"DEBUG: Received credentials value: {credentials[:100]}...")  # Only first 100 chars for safety
        
        # Parse credentials string to dict if needed
        if isinstance(credentials, str):
            credentials_dict = json.loads(credentials)
        else:
            credentials_dict = credentials
            
        print(f"DEBUG: Parsed credentials type: {type(credentials_dict)}")
        print(f"DEBUG: Credentials keys: {list(credentials_dict.keys()) if isinstance(credentials_dict, dict) else 'Not a dict'}")
            
        items = await get_items_hubspot(credentials_dict)
        
        # Print to console as requested in assignment
        print(f"\n=== HubSpot Integration Items ({len(items)} total) ===")
        for i, item in enumerate(items, 1):
            print(f"{i}. {item.type.upper()}: {item.name} (ID: {item.id})")
            if item.type == "contact" and hasattr(item, 'data'):
                email = item.data.get("email") if item.data else None
                if email:
                    print(f"   Email: {email}")
            elif item.type == "company" and hasattr(item, 'data'):
                domain = item.data.get("domain") if item.data else None
                if domain:
                    print(f"   Domain: {domain}")
            elif item.type == "deal" and hasattr(item, 'data'):
                amount = item.data.get("amount") if item.data else None
                if amount:
                    print(f"   Amount: ${amount}")
            print()
        
        return {
            "message": f"Successfully loaded {len(items)} HubSpot items",
            "items": items,
            "count": len(items)
        }
    except json.JSONDecodeError as e:
        error_msg = f"Invalid credentials format: {str(e)}"
        print(f"DEBUG JSON Error: {error_msg}")
        raise HTTPException(status_code=400, detail=error_msg)
    except Exception as e:
        error_msg = f"Error loading HubSpot data: {str(e)}"
        print(f"DEBUG General Error: {error_msg}")
        print(f"DEBUG Error type: {type(e)}")
        import traceback
        print(f"DEBUG Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=error_msg)
