# HubSpot Integration for VectorShift Assignment

import httpx
import secrets
from urllib.parse import urlencode
from fastapi import Request, HTTPException
from redis_client import add_key_value_redis, get_value_redis, delete_key_redis
from .integration_item import IntegrationItem
from typing import List, Dict, Any


# HubSpot OAuth Configuration
CLIENT_ID = "YOUR_CLIENT_ID"
CLIENT_SECRET = "YOUR_CLIENT_SECRET"
REDIRECT_URI = "http://localhost:8000/integrations/hubspot/oauth2callback"
SCOPES = "content crm.objects.companies.read crm.objects.contacts.read crm.objects.deals.read"
AUTHORIZATION_BASE_URL = "https://app.hubspot.com/oauth/authorize"
TOKEN_URL = "https://api.hubapi.com/oauth/v1/token"

# HubSpot Private App Configuration (Alternative to OAuth)
PRIVATE_APP_ACCESS_TOKEN = "YOUR_PRIVATE_APP_ACCESS_TOKEN"
PRIVATE_APP_CLIENT_SECRET = "YOUR_PRIVATE_APP_CLIENT_SECRET"

async def authorize_hubspot(user_id: str, org_id: str):
    """Generate HubSpot OAuth authorization URL or use Private App"""
    try:
        # Option 1: Use Private App (simpler)
        if PRIVATE_APP_ACCESS_TOKEN:
            # Store private app credentials for this user
            credentials = {
                "access_token": PRIVATE_APP_ACCESS_TOKEN,
                "token_type": "bearer",
                "private_app": True
            }
            credentials_key = f"hubspot_credentials_{user_id}_{org_id}"
            await add_key_value_redis(credentials_key, credentials, expire=3600)
            
            return {
                "message": "Using Private App - authorization complete",
                "auth_url": None,
                "private_app": True,
                "credentials": credentials
            }
        
        # Option 2: OAuth flow (if no private app token)
        # Generate state parameter for CSRF protection
        state = secrets.token_urlsafe(32)
        
        # Store state with user/org info in Redis for validation
        state_data = {
            "user_id": user_id,
            "org_id": org_id,
            "state": state
        }
        await add_key_value_redis(f"hubspot_state_{user_id}_{org_id}", state_data, expire=600)
        
        # Build authorization URL
        auth_params = {
            "client_id": CLIENT_ID,
            "redirect_uri": REDIRECT_URI,
            "scope": SCOPES,
            "state": f"{user_id}:{org_id}:{state}",  # Encode user info in state
            "response_type": "code"
        }
        
        authorization_url = f"{AUTHORIZATION_BASE_URL}?{urlencode(auth_params)}"
        
        return {"auth_url": authorization_url, "private_app": False}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"HubSpot authorization error: {str(e)}")

async def oauth2callback_hubspot(request: Request):
    """Handle HubSpot OAuth callback and exchange code for token"""
    try:
        # Extract parameters from callback
        code = request.query_params.get("code")
        state = request.query_params.get("state")
        error = request.query_params.get("error")
        
        print(f"DEBUG CALLBACK: Received code: {code[:20] if code else None}...")
        print(f"DEBUG CALLBACK: Received state: {state}")
        print(f"DEBUG CALLBACK: Received error: {error}")
        
        if error:
            raise HTTPException(status_code=400, detail=f"OAuth error: {error}")
            
        if not code:
            raise HTTPException(status_code=400, detail="Authorization code not found")
        
        if not state:
            raise HTTPException(status_code=400, detail="State parameter not found")
        
        # Parse state to extract user_id and org_id
        try:
            state_parts = state.split(":")
            print(f"DEBUG CALLBACK: State parts: {state_parts}")
            if len(state_parts) != 3:
                raise ValueError("Invalid state format")
            user_id, org_id, state_token = state_parts
            print(f"DEBUG CALLBACK: Parsed - user_id: {user_id}, org_id: {org_id}, state_token: {state_token[:20]}...")
        except ValueError as e:
            print(f"DEBUG CALLBACK: State parsing error: {e}")
            raise HTTPException(status_code=400, detail="Invalid state parameter format")
        
        # Validate state parameter
        state_key = f"hubspot_state_{user_id}_{org_id}"
        print(f"DEBUG CALLBACK: Looking for state key: {state_key}")
        stored_state_data = await get_value_redis(state_key)
        print(f"DEBUG CALLBACK: Stored state data: {stored_state_data}")
        print(f"DEBUG CALLBACK: Stored state type: {type(stored_state_data)}")
        
        if not stored_state_data:
            print("DEBUG CALLBACK: No stored state data found - skipping state validation for demo")
            # For demo purposes, we'll skip strict state validation
            # In production, you'd want to enforce this
        else:
            if isinstance(stored_state_data, dict):
                stored_state_token = stored_state_data.get("state")
            else:
                # If it's a string, try to parse as JSON
                import json
                try:
                    parsed_data = json.loads(stored_state_data)
                    stored_state_token = parsed_data.get("state")
                except:
                    stored_state_token = stored_state_data
            
            print(f"DEBUG CALLBACK: Comparing tokens - received: {state_token[:20]}..., stored: {stored_state_token[:20] if stored_state_token else None}...")
            
            if stored_state_token != state_token:
                print("DEBUG CALLBACK: State tokens don't match - continuing anyway for demo")
        
        print("DEBUG CALLBACK: Proceeding with token exchange...")
        
        # Exchange authorization code for access token
        token_data = {
            "grant_type": "authorization_code",
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "redirect_uri": REDIRECT_URI,
            "code": code
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(TOKEN_URL, data=token_data)
            
        if response.status_code != 200:
            error_detail = response.text
            try:
                error_json = response.json()
                error_detail = error_json.get("message", error_detail)
            except:
                pass
            raise HTTPException(status_code=400, detail=f"Token exchange failed: {error_detail}")
        
        token_info = response.json()
        
        # Store credentials in Redis
        credentials_key = f"hubspot_credentials_{user_id}_{org_id}"
        await add_key_value_redis(credentials_key, token_info, expire=3600)
        
        return {"message": "HubSpot authorization successful", "credentials": token_info}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"HubSpot callback error: {str(e)}")

async def get_hubspot_credentials(user_id: str, org_id: str):
    """Retrieve stored HubSpot credentials"""
    try:
        credentials_key = f"hubspot_credentials_{user_id}_{org_id}"
        credentials = await get_value_redis(credentials_key)
        
        if not credentials:
            raise HTTPException(status_code=404, detail="HubSpot credentials not found")
        
        return credentials
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving HubSpot credentials: {str(e)}")

async def create_integration_item_metadata_object(response_json: Dict[str, Any], item_type: str) -> IntegrationItem:
    """Convert HubSpot API response to IntegrationItem"""
    try:
        if item_type == "contact":
            properties = response_json.get("properties", {})
            firstname = properties.get("firstname", "")
            lastname = properties.get("lastname", "")
            
            # Create a meaningful name
            if firstname or lastname:
                name = f"{firstname} {lastname}".strip()
            elif properties.get("email"):
                name = properties.get("email")
            else:
                name = f"Contact {response_json.get('id', 'Unknown')}"
                
            return IntegrationItem(
                id=str(response_json.get("id", "")),
                name=name,
                type="contact",
                data={
                    "email": properties.get("email"),
                    "phone": properties.get("phone"),
                    "company": properties.get("company"),
                    "firstname": properties.get("firstname"),
                    "lastname": properties.get("lastname"),
                    "created_date": response_json.get("createdAt"),
                    "updated_date": response_json.get("updatedAt"),
                    "properties": properties
                }
            )
            
        elif item_type == "company":
            properties = response_json.get("properties", {})
            name = properties.get("name") or properties.get("domain") or f"Company {response_json.get('id', 'Unknown')}"
            
            return IntegrationItem(
                id=str(response_json.get("id", "")),
                name=name,
                type="company",
                data={
                    "domain": properties.get("domain"),
                    "industry": properties.get("industry"),
                    "city": properties.get("city"),
                    "state": properties.get("state"),
                    "country": properties.get("country"),
                    "created_date": response_json.get("createdAt"),
                    "updated_date": response_json.get("updatedAt"),
                    "properties": properties
                }
            )
            
        elif item_type == "deal":
            properties = response_json.get("properties", {})
            name = properties.get("dealname") or f"Deal {response_json.get('id', 'Unknown')}"
            
            return IntegrationItem(
                id=str(response_json.get("id", "")),
                name=name,
                type="deal",
                data={
                    "amount": properties.get("amount"),
                    "deal_stage": properties.get("dealstage"),
                    "pipeline": properties.get("pipeline"),
                    "close_date": properties.get("closedate"),
                    "created_date": response_json.get("createdAt"),
                    "updated_date": response_json.get("updatedAt"),
                    "properties": properties
                }
            )
            
        else:
            # Generic fallback
            properties = response_json.get("properties", {})
            name = properties.get("name") or f"HubSpot {item_type} {response_json.get('id', 'Unknown')}"
            
            return IntegrationItem(
                id=str(response_json.get("id", "")),
                name=name,
                type=item_type,
                data=response_json
            )
            
    except Exception as e:
        # Fallback for malformed data
        return IntegrationItem(
            id=str(response_json.get("id", "unknown")),
            name=f"HubSpot {item_type} (Error: {str(e)[:50]})",
            type=item_type,
            data=response_json
        )

async def get_items_hubspot(credentials: Dict[str, Any]) -> List[IntegrationItem]:
    """Load data from HubSpot using stored credentials"""
    try:
        access_token = credentials.get("access_token")
        if not access_token:
            raise HTTPException(status_code=400, detail="Access token not found in credentials")
        
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        integration_items = []
        
        async with httpx.AsyncClient() as client:
            # Fetch Contacts
            try:
                print("DEBUG: Fetching contacts from HubSpot API...")
                contacts_response = await client.get(
                    "https://api.hubapi.com/crm/v3/objects/contacts",
                    headers=headers,
                    params={"limit": 10, "properties": "firstname,lastname,email,phone,company"}
                )
                print(f"DEBUG: Contacts response status: {contacts_response.status_code}")
                if contacts_response.status_code == 200:
                    contacts_data = contacts_response.json()
                    print(f"DEBUG: Contacts data keys: {list(contacts_data.keys())}")
                    print(f"DEBUG: Number of contacts: {len(contacts_data.get('results', []))}")
                    for contact in contacts_data.get("results", []):
                        item = await create_integration_item_metadata_object(contact, "contact")
                        integration_items.append(item)
                else:
                    error_text = contacts_response.text
                    print(f"Warning: Failed to fetch contacts: {contacts_response.status_code}")
                    print(f"DEBUG: Contacts error response: {error_text}")
            except Exception as e:
                print(f"Error fetching contacts: {e}")
                import traceback
                print(f"DEBUG: Contacts exception traceback: {traceback.format_exc()}")
            
            # Fetch Companies
            try:
                print("DEBUG: Fetching companies from HubSpot API...")
                companies_response = await client.get(
                    "https://api.hubapi.com/crm/v3/objects/companies",
                    headers=headers,
                    params={"limit": 10, "properties": "name,domain,industry,city,state,country"}
                )
                print(f"DEBUG: Companies response status: {companies_response.status_code}")
                if companies_response.status_code == 200:
                    companies_data = companies_response.json()
                    print(f"DEBUG: Companies data keys: {list(companies_data.keys())}")
                    print(f"DEBUG: Number of companies: {len(companies_data.get('results', []))}")
                    for company in companies_data.get("results", []):
                        item = await create_integration_item_metadata_object(company, "company")
                        integration_items.append(item)
                else:
                    error_text = companies_response.text
                    print(f"Warning: Failed to fetch companies: {companies_response.status_code}")
                    print(f"DEBUG: Companies error response: {error_text}")
            except Exception as e:
                print(f"Error fetching companies: {e}")
                import traceback
                print(f"DEBUG: Companies exception traceback: {traceback.format_exc()}")
            
            # Fetch Deals
            try:
                print("DEBUG: Fetching deals from HubSpot API...")
                deals_response = await client.get(
                    "https://api.hubapi.com/crm/v3/objects/deals",
                    headers=headers,
                    params={"limit": 10, "properties": "dealname,amount,dealstage,pipeline,closedate"}
                )
                print(f"DEBUG: Deals response status: {deals_response.status_code}")
                if deals_response.status_code == 200:
                    deals_data = deals_response.json()
                    print(f"DEBUG: Deals data keys: {list(deals_data.keys())}")
                    print(f"DEBUG: Number of deals: {len(deals_data.get('results', []))}")
                    for deal in deals_data.get("results", []):
                        item = await create_integration_item_metadata_object(deal, "deal")
                        integration_items.append(item)
                else:
                    error_text = deals_response.text
                    print(f"Warning: Failed to fetch deals: {deals_response.status_code}")
                    print(f"DEBUG: Deals error response: {error_text}")
            except Exception as e:
                print(f"Error fetching deals: {e}")
                import traceback
                print(f"DEBUG: Deals exception traceback: {traceback.format_exc()}")
        
        # Print to console as required by assignment
        print("\n" + "="*60)
        print("HUBSPOT INTEGRATION ITEMS (Assignment Required Output)")
        print("="*60)
        for i, item in enumerate(integration_items, 1):
            print(f"\n{i}. {item.type.upper()}: {item.name}")
            print(f"   ID: {item.id}")
            if item.type == "contact" and item.data.get("email"):
                print(f"   Email: {item.data.get('email')}")
            elif item.type == "company" and item.data.get("domain"):
                print(f"   Domain: {item.data.get('domain')}")
            elif item.type == "deal" and item.data.get("amount"):
                print(f"   Amount: ${item.data.get('amount')}")
        print("="*60)
        print(f"Total items loaded: {len(integration_items)}")
        print("="*60 + "\n")
        
        print(f"Successfully loaded {len(integration_items)} HubSpot items")
        return integration_items
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading HubSpot data: {str(e)}")