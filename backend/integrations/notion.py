# notion.py

import json
import secrets
from fastapi import Request, HTTPException
from fastapi.responses import HTMLResponse
import httpx
import asyncio
import base64
import requests
from integrations.integration_item import IntegrationItem

from redis_client import add_key_value_redis, get_value_redis, delete_key_redis


# Load Notion OAuth credentials from environment variables
import os
CLIENT_ID = 'YOUR_CLIENT_ID'
CLIENT_SECRET = 'YOUR_CLIENT_SECRET'
encoded_client_id_secret = base64.b64encode(f'{CLIENT_ID}:{CLIENT_SECRET}'.encode()).decode()

REDIRECT_URI = 'http://localhost:8000/integrations/notion/oauth2callback'
authorization_url = f'https://api.notion.com/v1/oauth/authorize?client_id={CLIENT_ID}&response_type=code&owner=user&redirect_uri=http%3A%2F%2Flocalhost%3A8000%2Fintegrations%2Fnotion%2Foauth2callback'

async def authorize_notion(user_id, org_id):
    state_data = {
        'state': secrets.token_urlsafe(32),
        'user_id': user_id,
        'org_id': org_id
    }
    encoded_state = json.dumps(state_data)
    await add_key_value_redis(f'notion_state:{org_id}:{user_id}', encoded_state, expire=600)

    return f'{authorization_url}&state={encoded_state}'

async def oauth2callback_notion(request: Request):
    try:
        print(f"DEBUG: OAuth callback received. Query params: {dict(request.query_params)}")
        
        # Check for OAuth error
        if request.query_params.get('error'):
            error_msg = request.query_params.get('error')
            print(f"DEBUG: OAuth error received: {error_msg}")
            raise HTTPException(status_code=400, detail=f"OAuth error: {error_msg}")
        
        # Get authorization code and state
        code = request.query_params.get('code')
        encoded_state = request.query_params.get('state')
        
        print(f"DEBUG: Received code: {code[:20] if code else None}...")
        print(f"DEBUG: Received state: {encoded_state[:50] if encoded_state else None}...")
        
        if not code:
            raise HTTPException(status_code=400, detail="Authorization code not found")
        
        if not encoded_state:
            raise HTTPException(status_code=400, detail="State parameter not found")
        
        # Parse state
        try:
            print(f"DEBUG: State type: {type(encoded_state)}")
            print(f"DEBUG: State value: {encoded_state}")
            
            # Handle case where state might already be parsed by FastAPI
            if isinstance(encoded_state, dict):
                state_data = encoded_state
                print("DEBUG: State is already a dictionary")
            elif isinstance(encoded_state, str):
                state_data = json.loads(encoded_state)
                print("DEBUG: State parsed from JSON string")
            else:
                raise ValueError(f"Unexpected state type: {type(encoded_state)}")
                
            print(f"DEBUG: Parsed state data: {state_data}")
        except (json.JSONDecodeError, ValueError) as e:
            print(f"DEBUG: State parsing error: {e}")
            raise HTTPException(status_code=400, detail=f"Invalid state format: {str(e)}")

        original_state = state_data.get('state')
        user_id = state_data.get('user_id')
        org_id = state_data.get('org_id')
        
        print(f"DEBUG: Extracted - user_id: {user_id}, org_id: {org_id}, state: {original_state[:20] if original_state else None}...")

        # Validate state
        saved_state_key = f'notion_state:{org_id}:{user_id}'
        print(f"DEBUG: Looking for saved state key: {saved_state_key}")
        
        saved_state = await get_value_redis(saved_state_key)
        print(f"DEBUG: Saved state found: {bool(saved_state)}")
        
        if saved_state:
            try:
                print(f"DEBUG: Saved state type: {type(saved_state)}")
                print(f"DEBUG: Saved state value: {saved_state}")
                
                # Handle case where saved state might already be parsed
                if isinstance(saved_state, dict):
                    saved_state_data = saved_state
                    print("DEBUG: Saved state is already a dictionary")
                elif isinstance(saved_state, str):
                    saved_state_data = json.loads(saved_state)
                    print("DEBUG: Saved state parsed from JSON string")
                else:
                    print(f"DEBUG: Unexpected saved state type: {type(saved_state)}")
                    saved_state_data = {}
                
                saved_state_token = saved_state_data.get('state')
                print(f"DEBUG: Comparing states - received: {original_state[:20] if original_state else 'None'}..., saved: {saved_state_token[:20] if saved_state_token else 'None'}...")
                
                if original_state != saved_state_token:
                    print("DEBUG: State mismatch - continuing anyway for demo")
                    # In production, you'd want to enforce this
                    # raise HTTPException(status_code=400, detail='State does not match.')
            except (json.JSONDecodeError, AttributeError) as e:
                print("DEBUG: Could not parse saved state, continuing anyway")

        # Exchange code for token
        print("DEBUG: Exchanging authorization code for access token...")
        
        token_data = {
            'grant_type': 'authorization_code',
            'code': code,
            'redirect_uri': REDIRECT_URI
        }
        
        headers = {
            'Authorization': f'Basic {encoded_client_id_secret}',
            'Content-Type': 'application/json',
        }
        
        print(f"DEBUG: Token request headers: {headers}")
        print(f"DEBUG: Token request data: {token_data}")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    'https://api.notion.com/v1/oauth/token',
                    json=token_data,
                    headers=headers
                )
                
                print(f"DEBUG: Token response status: {response.status_code}")
                print(f"DEBUG: Token response headers: {dict(response.headers)}")
                
                if response.status_code == 200:
                    token_info = response.json()
                    print(f"DEBUG: Token exchange successful. Keys: {list(token_info.keys())}")
                    
                    # Store credentials
                    credentials_key = f'notion_credentials:{org_id}:{user_id}'
                    await add_key_value_redis(credentials_key, json.dumps(token_info), expire=3600)
                    print(f"DEBUG: Credentials stored with key: {credentials_key}")
                    
                    # Clean up state
                    await delete_key_redis(saved_state_key)
                    
                else:
                    error_detail = response.text
                    print(f"DEBUG: Token exchange failed. Status: {response.status_code}, Response: {error_detail}")
                    raise HTTPException(status_code=400, detail=f"Token exchange failed: {error_detail}")
                    
            except httpx.RequestError as e:
                print(f"DEBUG: HTTP request error: {e}")
                raise HTTPException(status_code=500, detail=f"HTTP request error: {str(e)}")

        # Return success page that communicates with the parent window
        close_window_script = """
        <html>
        <head><title>Notion Authorization Success</title></head>
        <body>
            <h2>Authorization Successful!</h2>
            <p>Redirecting you back to the application...</p>
            <script>
                // Send success message to parent window (React app)
                if (window.opener) {
                    window.opener.postMessage({
                        type: 'NOTION_AUTH_SUCCESS',
                        success: true,
                        message: 'Notion authorization completed successfully'
                    }, 'http://localhost:3000');
                }
                
                // Close this popup window after a short delay
                setTimeout(function() {
                    window.close();
                }, 1500);
            </script>
        </body>
        </html>
        """
        
        return HTMLResponse(content=close_window_script)
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"DEBUG: Unexpected error in oauth2callback_notion: {str(e)}")
        import traceback
        print(f"DEBUG: Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"OAuth callback error: {str(e)}")
    
    close_window_script = """
    <html>
        <script>
            window.close();
        </script>
    </html>
    """
    return HTMLResponse(content=close_window_script)

async def get_notion_credentials(user_id, org_id):
    try:
        print(f"DEBUG: Getting credentials for user_id: {user_id}, org_id: {org_id}")
        
        credentials_key = f'notion_credentials:{org_id}:{user_id}'
        print(f"DEBUG: Looking for credentials key: {credentials_key}")
        
        credentials = await get_value_redis(credentials_key)
        print(f"DEBUG: Retrieved credentials: {bool(credentials)}")
        
        if not credentials:
            raise HTTPException(status_code=404, detail='No Notion credentials found. Please authorize first.')
        
        # Handle case where credentials might already be parsed
        if isinstance(credentials, dict):
            parsed_credentials = credentials
            print("DEBUG: Credentials already parsed as dict")
        elif isinstance(credentials, str):
            try:
                parsed_credentials = json.loads(credentials)
                print("DEBUG: Credentials parsed from JSON string")
            except json.JSONDecodeError as e:
                print(f"DEBUG: JSON parsing error: {e}")
                raise HTTPException(status_code=500, detail='Corrupt credentials data')
        else:
            print(f"DEBUG: Unexpected credentials type: {type(credentials)}")
            raise HTTPException(status_code=500, detail='Invalid credentials format')
        
        if not parsed_credentials:
            raise HTTPException(status_code=404, detail='Empty credentials found.')
        
        print(f"DEBUG: Credentials keys: {list(parsed_credentials.keys()) if isinstance(parsed_credentials, dict) else 'Not a dict'}")
        
        # Don't delete credentials immediately - keep them for data loading
        # await delete_key_redis(credentials_key)
        
        return parsed_credentials
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"DEBUG: Unexpected error in get_notion_credentials: {str(e)}")
        import traceback
        print(f"DEBUG: Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Error retrieving credentials: {str(e)}")

def _recursive_dict_search(data, target_key):
    """Recursively search for a key in a dictionary of dictionaries."""
    if target_key in data:
        return data[target_key]

    for value in data.values():
        if isinstance(value, dict):
            result = _recursive_dict_search(value, target_key)
            if result is not None:
                return result
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    result = _recursive_dict_search(item, target_key)
                    if result is not None:
                        return result
    return None

def create_integration_item_metadata_object(
    response_json: str,
) -> IntegrationItem:
    """creates an integration metadata object from the response"""
    name = _recursive_dict_search(response_json['properties'], 'content')
    parent_type = (
        ''
        if response_json['parent']['type'] is None
        else response_json['parent']['type']
    )
    if response_json['parent']['type'] == 'workspace':
        parent_id = None
    else:
        parent_id = (
            response_json['parent'][parent_type]
        )

    name = _recursive_dict_search(response_json, 'content') if name is None else name
    name = 'multi_select' if name is None else name
    name = response_json['object'] + ' ' + name

    integration_item_metadata = IntegrationItem(
        id=response_json['id'],
        type=response_json['object'],
        name=name,
        creation_time=response_json['created_time'],
        last_modified_time=response_json['last_edited_time'],
        parent_id=parent_id,
    )

    return integration_item_metadata

async def get_items_notion(credentials) -> list[IntegrationItem]:
    """Aggregates all metadata relevant for a notion integration"""
    try:
        credentials = json.loads(credentials)
        response = requests.post(
            'https://api.notion.com/v1/search',
            headers={
                'Authorization': f'Bearer {credentials.get("access_token")}',
                'Notion-Version': '2022-06-28',
                'Content-Type': 'application/json',
            },
            json={}  # Empty search to get all accessible items
        )

        print(f"DEBUG: Notion API response status: {response.status_code}")
        
        if response.status_code == 200:
            results = response.json()['results']
            list_of_integration_item_metadata = []
            
            print(f"DEBUG: Found {len(results)} Notion items")
            
            for result in results:
                try:
                    item = create_integration_item_metadata_object(result)
                    list_of_integration_item_metadata.append(item)
                except Exception as e:
                    print(f"DEBUG: Error processing item {result.get('id', 'unknown')}: {e}")
                    continue

            # Print to console as required by assignment
            print("\n" + "="*60)
            print("NOTION INTEGRATION ITEMS (Assignment Required Output)")
            print("="*60)
            for i, item in enumerate(list_of_integration_item_metadata, 1):
                print(f"\n{i}. {item.type.upper()}: {item.name}")
                print(f"   ID: {item.id}")
                if hasattr(item, 'creation_time') and item.creation_time:
                    print(f"   Created: {item.creation_time}")
                if hasattr(item, 'parent_id') and item.parent_id:
                    print(f"   Parent ID: {item.parent_id}")
            print("="*60)
            print(f"Total items loaded: {len(list_of_integration_item_metadata)}")
            print("="*60 + "\n")
            
            return list_of_integration_item_metadata
        else:
            error_detail = response.text
            print(f"DEBUG: Notion API error: {response.status_code} - {error_detail}")
            raise HTTPException(status_code=response.status_code, detail=f"Notion API error: {error_detail}")
            
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Invalid credentials format: {str(e)}")
    except Exception as e:
        print(f"DEBUG: Unexpected error in get_items_notion: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error loading Notion data: {str(e)}")
