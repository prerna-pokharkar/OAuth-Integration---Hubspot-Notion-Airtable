import React, { useState } from 'react';
import axios from 'axios';
import { Button, Typography, Box, CircularProgress, Alert, List, ListItem, ListItemText, Paper } from '@mui/material';

const HubSpotIntegration = ({ onItemsLoad }) => {
  const [loading, setLoading] = useState(false);
  const [authorized, setAuthorized] = useState(false);
  const [credentials, setCredentials] = useState(null);
  const [items, setItems] = useState([]);
  const [error, setError] = useState(null);
  const [message, setMessage] = useState('');

  const handleAuthorize = async () => {
    console.log('🚀 HubSpot Authorization starting...');
    setLoading(true);
    setError(null);
    
    try {
      const form = new FormData();
      form.append('user_id', 'default_user');
      form.append('org_id', 'default_org');

      console.log('📡 Making API call to:', 'http://localhost:8000/integrations/hubspot/authorize');
      const response = await axios.post('http://localhost:8000/integrations/hubspot/authorize', form);
      
      console.log('✅ API Response:', response.data);
      
      if (response.data.private_app) {
        // Private App - no OAuth needed
        console.log('🔑 Using Private App - authorization complete');
        setCredentials(response.data.credentials);
        setAuthorized(true);
        setMessage('Private App authorized successfully! You can now load data.');
      } else if (response.data.auth_url) {
        console.log('🔗 Opening OAuth URL:', response.data.auth_url);
        // Open the authorization URL in a new window
        window.open(response.data.auth_url, '_blank');
        setMessage('Please complete the authorization in the new window, then click "Check Credentials"');
      }
    } catch (err) {
      console.error('❌ Authorization error:', err);
      setError(`Authorization failed: ${err.response?.data?.detail || err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleCheckCredentials = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const form = new FormData();
      form.append('user_id', 'default_user');
      form.append('org_id', 'default_org');

      const response = await axios.post('http://localhost:8000/integrations/hubspot/credentials', form);
      
      if (response.data) {
        setCredentials(response.data);
        setAuthorized(true);
        setMessage('Successfully authorized! You can now load data.');
      }
    } catch (err) {
      setError(`Failed to get credentials: ${err.response?.data?.detail || err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleLoadData = async () => {
    if (!credentials) {
      setError('Please authorize first');
      return;
    }

    setLoading(true);
    setError(null);
    
    try {
      const form = new FormData();
      form.append('credentials', JSON.stringify(credentials));

      const response = await axios.post('http://localhost:8000/integrations/hubspot/load', form);
      
      if (response.data) {
        setItems(response.data.items || []);
        setMessage(`Successfully loaded ${response.data.count || 0} HubSpot items`);
        
        // Call the parent callback if provided
        if (onItemsLoad) {
          onItemsLoad(response.data.items || []);
        }
      }
    } catch (err) {
      setError(`Failed to load data: ${err.response?.data?.detail || err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const renderItems = () => {
    if (!items || items.length === 0) {
      return <Typography variant="body2">No items loaded yet.</Typography>;
    }

    return (
      <Paper elevation={1} sx={{ maxHeight: 400, overflow: 'auto', mt: 2 }}>
        <List dense>
          {items.map((item, index) => (
            <ListItem key={index} divider>
              <ListItemText
                primary={`${item.type?.toUpperCase()}: ${item.name}`}
                secondary={
                  <Box>
                    <Typography variant="caption" display="block">
                      ID: {item.id}
                    </Typography>
                    {item.type === 'contact' && item.data?.email && (
                      <Typography variant="caption" display="block">
                        Email: {item.data.email}
                      </Typography>
                    )}
                    {item.type === 'company' && item.data?.domain && (
                      <Typography variant="caption" display="block">
                        Domain: {item.data.domain}
                      </Typography>
                    )}
                    {item.type === 'deal' && item.data?.amount && (
                      <Typography variant="caption" display="block">
                        Amount: ${item.data.amount}
                      </Typography>
                    )}
                  </Box>
                }
              />
            </ListItem>
          ))}
        </List>
      </Paper>
    );
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h5" gutterBottom>
        HubSpot Integration
      </Typography>
      
      <Typography variant="body2" color="text.secondary" paragraph>
        Connect to your HubSpot account to load contacts, companies, and deals.
      </Typography>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      {message && (
        <Alert severity="info" sx={{ mb: 2 }}>
          {message}
        </Alert>
      )}

      <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap', mb: 3 }}>
        <Button
          variant="contained"
          onClick={handleAuthorize}
          disabled={loading}
          startIcon={loading ? <CircularProgress size={20} /> : null}
        >
          {authorized ? 'Re-authorize' : 'Authorize HubSpot'}
        </Button>

        <Button
          variant="outlined"
          onClick={handleCheckCredentials}
          disabled={loading}
        >
          Check Credentials
        </Button>

        <Button
          variant="contained"
          color="secondary"
          onClick={handleLoadData}
          disabled={loading || !authorized}
          startIcon={loading ? <CircularProgress size={20} /> : null}
        >
          Load Data
        </Button>
      </Box>

      <Box>
        <Typography variant="h6" gutterBottom>
          Loaded Items ({items.length})
        </Typography>
        {renderItems()}
      </Box>
    </Box>
  );
};

export default HubSpotIntegration;
