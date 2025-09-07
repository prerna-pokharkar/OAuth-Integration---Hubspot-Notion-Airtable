# airtable.py

import datetime
import json
import secrets
from fastapi import Request, HTTPException
from fastapi.responses import HTMLResponse
import httpx
import asyncio
import base64
import hashlib

import requests
from integrations.integration_item import IntegrationItem

from redis_client import add_key_value_redis, get_value_redis, delete_key_redis

# TODO: Replace these with your actual AirTable OAuth credentials
CLIENT_ID = 'YOUR_CLIENT_ID'
CLIENT_SECRET = 'YOUR_CLIENT_SECRET'
REDIRECT_URI = 'http://localhost:8000/integrations/airtable/oauth2callback'
authorization_url = f'https://airtable.com/oauth2/v1/authorize?client_id={CLIENT_ID}&response_type=code&owner=user&redirect_uri=http%3A%2F%2Flocalhost%3A8000%2Fintegrations%2Fairtable%2Foauth2callback'

encoded_client_id_secret = base64.b64encode(f'{CLIENT_ID}:{CLIENT_SECRET}'.encode()).decode()
scope = 'data.records:read data.records:write data.recordComments:read data.recordComments:write schema.bases:read schema.bases:write'

async def authorize_airtable(user_id, org_id):
    """Start AirTable OAuth authorization flow"""
    try:
        print(f"DEBUG: Starting AirTable authorization for user_id: {user_id}, org_id: {org_id}")
        
        state_data = {
            'state': secrets.token_urlsafe(32),
            'user_id': user_id,
            'org_id': org_id
        }
        print(f"DEBUG: Created state_data: {state_data}")
        
        encoded_state = base64.urlsafe_b64encode(json.dumps(state_data).encode('utf-8')).decode('utf-8')
        print(f"DEBUG: Encoded state: {encoded_state[:50]}...")

        code_verifier = secrets.token_urlsafe(32)
        print(f"DEBUG: Generated code_verifier: {code_verifier[:20]}...")
        
        m = hashlib.sha256()
        m.update(code_verifier.encode('utf-8'))
        code_challenge = base64.urlsafe_b64encode(m.digest()).decode('utf-8').replace('=', '')
        print(f"DEBUG: Generated code_challenge: {code_challenge[:20]}...")

        auth_url = f'{authorization_url}&state={encoded_state}&code_challenge={code_challenge}&code_challenge_method=S256&scope={scope}'
        print(f"DEBUG: Generated auth_url: {auth_url[:100]}...")
        
        print(f"DEBUG: Storing state and verifier in Redis...")
        await asyncio.gather(
            add_key_value_redis(f'airtable_state:{org_id}:{user_id}', json.dumps(state_data), expire=600),
            add_key_value_redis(f'airtable_verifier:{org_id}:{user_id}', code_verifier, expire=600),
        )
        print(f"DEBUG: Successfully stored state and verifier in Redis")

        print(f"DEBUG: Returning auth_url")
        return auth_url
        
    except Exception as e:
        print(f"DEBUG: Error in authorize_airtable: {str(e)}")
        print(f"DEBUG: Error type: {type(e)}")
        import traceback
        print(f"DEBUG: Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Error starting AirTable authorization: {str(e)}")

async def oauth2callback_airtable(request: Request):
    """Handle AirTable OAuth callback"""
    try:
        print(f"DEBUG: AirTable OAuth callback received")
        print(f"DEBUG: Query params: {dict(request.query_params)}")
        
        if request.query_params.get('error'):
            error_desc = request.query_params.get('error_description', 'Unknown error')
            print(f"DEBUG: OAuth error: {request.query_params.get('error')} - {error_desc}")
            raise HTTPException(status_code=400, detail=error_desc)
            
        code = request.query_params.get('code')
        encoded_state = request.query_params.get('state')
        
        print(f"DEBUG: Received code: {code[:20] if code else None}...")
        print(f"DEBUG: Received encoded_state: {encoded_state[:50] if encoded_state else None}...")
        
        if not encoded_state:
            print("DEBUG: Missing state parameter")
            raise HTTPException(status_code=400, detail='Missing "state" parameter.')
            
        if not code:
            print("DEBUG: Missing code parameter")
            raise HTTPException(status_code=400, detail='Missing "code" parameter.')
        
        # Decode and parse state
        try:
            state_data = json.loads(base64.urlsafe_b64decode(encoded_state).decode('utf-8'))
            print(f"DEBUG: Decoded state_data: {state_data}")
        except Exception as e:
            print(f"DEBUG: State decoding error: {e}")
            raise HTTPException(status_code=400, detail=f'Invalid state format: {str(e)}')

        original_state = state_data.get('state')
        user_id = state_data.get('user_id')
        org_id = state_data.get('org_id')
        
        print(f"DEBUG: Extracted - user_id: {user_id}, org_id: {org_id}, state: {original_state[:20] if original_state else None}...")

        # Validate state
        saved_state_key = f'airtable_state:{org_id}:{user_id}'
        code_verifier_key = f'airtable_verifier:{org_id}:{user_id}'
        print(f"DEBUG: Looking for saved state key: {saved_state_key}")
        
        saved_state, code_verifier = await asyncio.gather(
            get_value_redis(saved_state_key),
            get_value_redis(code_verifier_key),
        )
        
        print(f"DEBUG: Saved state found: {bool(saved_state)}")
        print(f"DEBUG: Code verifier found: {bool(code_verifier)}")
        print(f"DEBUG: Saved state type: {type(saved_state)}")

        if not saved_state:
            print("DEBUG: No saved state found")
            raise HTTPException(status_code=400, detail='No saved state found. Please restart authorization.')
        
        # Handle both string and dict data from Redis
        try:
            if isinstance(saved_state, str):
                print("DEBUG: Parsing saved state from JSON string")
                saved_state_data = json.loads(saved_state)
            elif isinstance(saved_state, dict):
                print("DEBUG: Saved state already parsed as dict")
                saved_state_data = saved_state
            else:
                print(f"DEBUG: Unexpected saved state type: {type(saved_state)}")
                raise ValueError(f"Unexpected saved state type: {type(saved_state)}")
        except (json.JSONDecodeError, ValueError) as e:
            print(f"DEBUG: Error parsing saved state: {e}")
            raise HTTPException(status_code=400, detail=f"Invalid saved state format: {str(e)}")

        if original_state != saved_state_data.get('state'):
            print("DEBUG: State validation failed")
            raise HTTPException(status_code=400, detail='State does not match.')

        print(f"DEBUG: Making token exchange request to AirTable...")
        
        # Ensure code_verifier is a string
        if isinstance(code_verifier, bytes):
            code_verifier_str = code_verifier.decode('utf-8')
        elif isinstance(code_verifier, str):
            code_verifier_str = code_verifier
        else:
            print(f"DEBUG: Unexpected code_verifier type: {type(code_verifier)}")
            raise HTTPException(status_code=500, detail=f"Invalid code verifier type: {type(code_verifier)}")
        
        print(f"DEBUG: Code verifier prepared: {code_verifier_str[:20]}...")
        
        async with httpx.AsyncClient() as client:
            response, _, _ = await asyncio.gather(
                client.post(
                    'https://airtable.com/oauth2/v1/token',
                    data={
                        'grant_type': 'authorization_code',
                        'code': code,
                        'redirect_uri': REDIRECT_URI,
                        'client_id': CLIENT_ID,
                        'code_verifier': code_verifier_str,
                    },
                    headers={
                        'Authorization': f'Basic {encoded_client_id_secret}',
                        'Content-Type': 'application/x-www-form-urlencoded',
                    }
                ),
                delete_key_redis(saved_state_key),
                delete_key_redis(code_verifier_key),
            )

        print(f"DEBUG: Token exchange response status: {response.status_code}")
        print(f"DEBUG: Token exchange response: {response.text[:200]}...")
        
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=f"Token exchange failed: {response.text}")

        credentials_key = f'airtable_credentials:{org_id}:{user_id}'
        await add_key_value_redis(credentials_key, json.dumps(response.json()), expire=600)
        print(f"DEBUG: Credentials stored with key: {credentials_key}")
        
        # Enhanced close window script with postMessage for better UX
        close_window_script = f"""
        <html>
            <script>
                // Send success message to parent window
                if (window.opener) {{
                    window.opener.postMessage({{
                        type: 'AIRTABLE_AUTH_SUCCESS',
                        success: true,
                        message: 'AirTable authorization completed successfully'
                    }}, 'http://localhost:3000');
                }}
                
                // Close the popup window
                window.close();
                
                // Fallback for browsers that don't support window.close()
                setTimeout(function() {{
                    document.body.innerHTML = '<h2>Authorization successful! You can close this window.</h2>';
                }}, 100);
            </script>
            <body>
                <h2>Authorization successful! This window will close automatically...</h2>
            </body>
        </html>
        """
        return HTMLResponse(content=close_window_script)
        
    except HTTPException:
        raise  # Re-raise HTTP exceptions as-is
    except Exception as e:
        print(f"DEBUG: Unexpected error in oauth2callback_airtable: {str(e)}")
        print(f"DEBUG: Error type: {type(e)}")
        import traceback
        print(f"DEBUG: Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"OAuth callback error: {str(e)}")

async def get_airtable_credentials(user_id, org_id):
    """Retrieve AirTable OAuth credentials from Redis"""
    try:
        print(f"DEBUG: Getting AirTable credentials for user_id: {user_id}, org_id: {org_id}")
        
        credentials_key = f'airtable_credentials:{org_id}:{user_id}'
        print(f"DEBUG: Looking for credentials key: {credentials_key}")
        
        credentials = await get_value_redis(credentials_key)
        print(f"DEBUG: Raw credentials from Redis: {type(credentials)} - {bool(credentials)}")
        
        if not credentials:
            print("DEBUG: No credentials found in Redis")
            raise HTTPException(status_code=400, detail='No AirTable credentials found. Please complete OAuth authorization first.')
        
        # Handle both string and dict data from Redis
        if isinstance(credentials, str):
            print("DEBUG: Parsing credentials from JSON string")
            credentials_dict = json.loads(credentials)
        elif isinstance(credentials, dict):
            print("DEBUG: Credentials already parsed as dict")
            credentials_dict = credentials
        else:
            print(f"DEBUG: Unexpected credentials type: {type(credentials)}")
            raise HTTPException(status_code=500, detail=f'Invalid credentials format: {type(credentials)}')
        
        print(f"DEBUG: Parsed credentials keys: {list(credentials_dict.keys()) if isinstance(credentials_dict, dict) else 'Not a dict'}")
        
        # Delete credentials after retrieval (one-time use)
        await delete_key_redis(credentials_key)
        print("DEBUG: Credentials deleted from Redis after retrieval")
        
        return credentials_dict
        
    except json.JSONDecodeError as e:
        error_msg = f"Failed to parse AirTable credentials JSON: {str(e)}"
        print(f"DEBUG: {error_msg}")
        raise HTTPException(status_code=500, detail=error_msg)
    except HTTPException:
        raise  # Re-raise HTTP exceptions as-is
    except Exception as e:
        error_msg = f"Unexpected error retrieving AirTable credentials: {str(e)}"
        print(f"DEBUG: {error_msg}")
        print(f"DEBUG: Exception type: {type(e)}")
        import traceback
        print(f"DEBUG: Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=error_msg)

def create_integration_item_metadata_object(
    response_json: str, item_type: str, parent_id=None, parent_name=None
) -> IntegrationItem:
    parent_id = None if parent_id is None else parent_id + '_Base'
    integration_item_metadata = IntegrationItem(
        id=response_json.get('id', None) + '_' + item_type,
        name=response_json.get('name', None),
        type=item_type,
        parent_id=parent_id,
        parent_path_or_name=parent_name,
    )

    return integration_item_metadata


def fetch_items(
    access_token: str, url: str, aggregated_response: list, offset=None
) -> dict:
    """Fetching the list of bases"""
    params = {'offset': offset} if offset is not None else {}
    headers = {'Authorization': f'Bearer {access_token}'}
    print(f"DEBUG: Making AirTable API request to: {url}")
    print(f"DEBUG: Request headers: Authorization: Bearer {access_token[:20]}...")
    response = requests.get(url, headers=headers, params=params)

    print(f"DEBUG: AirTable API response status: {response.status_code}")
    if response.status_code == 200:
        response_json = response.json()
        print(f"DEBUG: AirTable API response keys: {list(response_json.keys())}")
        print(f"DEBUG: AirTable API response: {str(response_json)[:200]}...")
        
        # The API returns 'bases' array directly
        results = response_json.get('bases', [])
        offset = response_json.get('offset', None)
        
        print(f"DEBUG: Found {len(results)} bases")
        for item in results:
            aggregated_response.append(item)

        if offset is not None:
            fetch_items(access_token, url, aggregated_response, offset)
        else:
            return
    else:
        print(f"DEBUG: AirTable API error: {response.text}")
        return


async def get_items_airtable(credentials) -> list[IntegrationItem]:
    print(f"DEBUG: Received AirTable credentials type: {type(credentials)}")
    credentials = json.loads(credentials)
    print(f"DEBUG: Parsed credentials keys: {list(credentials.keys())}")
    url = 'https://api.airtable.com/v0/meta/bases'
    list_of_integration_item_metadata = []
    list_of_responses = []

    print("DEBUG: Starting to fetch AirTable bases...")
    fetch_items(credentials.get('access_token'), url, list_of_responses)
    print(f"DEBUG: Total bases fetched: {len(list_of_responses)}")
    
    for response in list_of_responses:
        print(f"DEBUG: Processing base: {response.get('name', 'Unknown')} (ID: {response.get('id', 'Unknown')})")
        print(f"DEBUG: Base response keys: {list(response.keys())}")
        print(f"DEBUG: Full base response: {response}")
        list_of_integration_item_metadata.append(
            create_integration_item_metadata_object(response, 'Base')
        )
        
        # Fetch tables for this base
        tables_url = f'https://api.airtable.com/v0/meta/bases/{response.get("id")}/tables'
        print(f"DEBUG: Fetching tables from: {tables_url}")
        tables_response = requests.get(
            tables_url,
            headers={'Authorization': f'Bearer {credentials.get("access_token")}'},
        )
        print(f"DEBUG: Tables API response status: {tables_response.status_code}")
        
        if tables_response.status_code == 200:
            tables_response_json = tables_response.json()
            print(f"DEBUG: Tables response keys: {list(tables_response_json.keys())}")
            tables = tables_response_json.get('tables', [])
            print(f"DEBUG: Found {len(tables)} tables in base {response.get('name')}")
            
            for table in tables:
                print(f"DEBUG: Processing table: {table.get('name', 'Unknown')}")
                print(f"DEBUG: Table response keys: {list(table.keys())}")
                print(f"DEBUG: Full table response: {table}")
                list_of_integration_item_metadata.append(
                    create_integration_item_metadata_object(
                        table,
                        'Table',
                        response.get('id', None),
                        response.get('name', None),
                    )
                )
        else:
            print(f"DEBUG: Tables API error: {tables_response.text}")

    print(f'DEBUG: Final list_of_integration_item_metadata: {len(list_of_integration_item_metadata)} items')
    print(f'list_of_integration_item_metadata: {list_of_integration_item_metadata}')
    return list_of_integration_item_metadata
