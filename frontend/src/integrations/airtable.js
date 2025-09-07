// airtable.js

import { useState, useEffect } from 'react';
import {
    Box,
    Button,
    CircularProgress
} from '@mui/material';
import axios from 'axios';

export const AirtableIntegration = ({ user, org, integrationParams, setIntegrationParams }) => {
    const [isConnected, setIsConnected] = useState(false);
    const [isConnecting, setIsConnecting] = useState(false);

    // Function to open OAuth in a new window
    const handleConnectClick = async () => {
        try {
            setIsConnecting(true);
            const formData = new FormData();
            formData.append('user_id', user);
            formData.append('org_id', org);
            const response = await axios.post(`http://localhost:8000/integrations/airtable/authorize`, formData);
            console.log(response);
            const authURL = response?.data;

            const newWindow = window.open(authURL, 'Airtable Authorization', 'width=600, height=600');

            // Listen for messages from the OAuth popup
            const handleMessage = (event) => {
                // Verify origin for security
                if (event.origin !== 'http://localhost:8000') {
                    return;
                }
                
                // Check if this is our AirTable auth success message
                if (event.data.type === 'AIRTABLE_AUTH_SUCCESS' && event.data.success) {
                    console.log('AirTable authorization successful!', event.data);
                    
                    // Remove the message listener
                    window.removeEventListener('message', handleMessage);
                    
                    // Close the popup if still open
                    if (newWindow && !newWindow.closed) {
                        newWindow.close();
                    }
                    
                    // Handle successful authorization
                    handleAuthSuccess();
                }
            };

            // Add message listener
            window.addEventListener('message', handleMessage);

            // Fallback: Polling for the window to close (in case postMessage fails)
            const pollTimer = window.setInterval(() => {
                if (newWindow?.closed !== false) { 
                    window.clearInterval(pollTimer);
                    window.removeEventListener('message', handleMessage);
                    
                    // Only call handleWindowClosed if we haven't already handled success
                    if (isConnecting) {
                        handleWindowClosed();
                    }
                }
            }, 500);
        } catch (e) {
            setIsConnecting(false);
            alert(e?.response?.data?.detail);
        }
    }

    // Function to handle successful authorization
    const handleAuthSuccess = async () => {
        try {
            const formData = new FormData();
            formData.append('user_id', user);
            formData.append('org_id', org);
            const response = await axios.post(`http://localhost:8000/integrations/airtable/credentials`, formData);
            const credentials = response.data; 
            if (credentials) {
                setIsConnecting(false);
                setIsConnected(true);
                setIntegrationParams(prev => ({ ...prev, credentials: credentials, type: 'Airtable' }));
                console.log('AirTable credentials saved successfully');
            } else {
                throw new Error('No credentials received');
            }
        } catch (e) {
            setIsConnecting(false);
            console.error('Error getting AirTable credentials:', e);
            alert(`Failed to get AirTable credentials: ${e?.response?.data?.detail || e.message}`);
        }
    }

    // Function to handle logic when the OAuth window closes (fallback)
    const handleWindowClosed = async () => {
        console.log('AirTable OAuth window closed, attempting to get credentials...');
        
        try {
            const formData = new FormData();
            formData.append('user_id', user);
            formData.append('org_id', org);
            const response = await axios.post(`http://localhost:8000/integrations/airtable/credentials`, formData);
            const credentials = response.data; 
            if (credentials) {
                setIsConnecting(false);
                setIsConnected(true);
                setIntegrationParams(prev => ({ ...prev, credentials: credentials, type: 'Airtable' }));
                console.log('AirTable credentials retrieved via fallback method');
            } else {
                throw new Error('No credentials found - authorization may have failed');
            }
        } catch (e) {
            setIsConnecting(false);
            console.error('Error in fallback credential retrieval:', e);
            alert(`Authorization may have failed: ${e?.response?.data?.detail || e.message}`);
        }
    }

    useEffect(() => {
        // Check if this specific integration has valid credentials
        const hasValidCredentials = integrationParams?.credentials && integrationParams?.type === 'Airtable';
        setIsConnected(hasValidCredentials);
    }, [integrationParams]);

    return (
        <>
        <Box sx={{mt: 2}}>
            Parameters
            <Box display='flex' alignItems='center' justifyContent='center' sx={{mt: 2}}>
                <Button 
                    variant='contained' 
                    onClick={isConnected ? () => {} :handleConnectClick}
                    color={isConnected ? 'success' : 'primary'}
                    disabled={isConnecting}
                    style={{
                        pointerEvents: isConnected ? 'none' : 'auto',
                        cursor: isConnected ? 'default' : 'pointer',
                        opacity: isConnected ? 1 : undefined
                    }}
                >
                    {isConnected ? 'Airtable Connected' : isConnecting ? <CircularProgress size={20} /> : 'Connect to Airtable'}
                </Button>
            </Box>
        </Box>
      </>
    );
}
