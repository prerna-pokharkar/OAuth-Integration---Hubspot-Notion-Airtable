import { useState } from 'react';
import {
    Box,
    Autocomplete,
    TextField,
    Paper,
    Typography,
    Grid,
    Card,
    CardContent,
    Chip,
    Fade,
    Zoom,
} from '@mui/material';
import { styled } from '@mui/material/styles';
import { AirtableIntegration } from './integrations/airtable';
import { NotionIntegration } from './integrations/notion';
import HubSpotIntegration from './integrations/hubspot';
import { DataForm } from './data-form';
import PersonIcon from '@mui/icons-material/Person';
import BusinessIcon from '@mui/icons-material/Business';
import ExtensionIcon from '@mui/icons-material/Extension';

const integrationMapping = {
    'HubSpot': HubSpotIntegration,
    'Notion': NotionIntegration,
    'Airtable': AirtableIntegration,
};

const integrationInfo = {
    'HubSpot': {
        description: 'CRM platform for customer relationship management',
        color: '#ff6b47',
        features: ['Contacts', 'Companies', 'Deals', 'Private App Auth'],
    },
    'Notion': {
        description: 'All-in-one workspace for notes and collaboration',
        color: '#000000',
        features: ['Pages', 'Databases', 'OAuth 2.0', 'Workspace Access'],
    },
    'Airtable': {
        description: 'Cloud collaboration platform with database features',
        color: '#18bfff',
        features: ['Bases', 'Tables', 'PKCE Security', 'OAuth 2.0'],
    },
};

// Styled components for better visual appeal
const StyledCard = styled(Card)(({ theme, selected }) => ({
    cursor: 'pointer',
    transition: 'all 0.3s ease-in-out',
    border: selected ? `2px solid ${theme.palette.primary.main}` : '2px solid transparent',
    '&:hover': {
        transform: 'translateY(-4px)',
        boxShadow: theme.shadows[8],
        borderColor: theme.palette.primary.light,
    },
}));

const IntegrationCard = ({ name, info, selected, onClick }) => (
    <Zoom in timeout={300}>
        <StyledCard selected={selected} onClick={onClick}>
            <CardContent sx={{ textAlign: 'center', p: 3 }}>
                <Box 
                    sx={{ 
                        width: 60, 
                        height: 60, 
                        borderRadius: '50%', 
                        bgcolor: info.color, 
                        display: 'flex', 
                        alignItems: 'center', 
                        justifyContent: 'center', 
                        mx: 'auto', 
                        mb: 2,
                        color: 'white',
                    }}
                >
                    <ExtensionIcon fontSize="large" />
                </Box>
                <Typography variant="h6" fontWeight={600} gutterBottom>
                    {name}
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                    {info.description}
                </Typography>
                <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5, justifyContent: 'center' }}>
                    {info.features.map((feature, index) => (
                        <Chip 
                            key={index} 
                            label={feature} 
                            size="small" 
                            variant="outlined"
                            sx={{ fontSize: '0.7rem' }}
                        />
                    ))}
                </Box>
            </CardContent>
        </StyledCard>
    </Zoom>
);

export const IntegrationForm = () => {
    const [integrationParams, setIntegrationParams] = useState({});
    const [user, setUser] = useState('TestUser');
    const [org, setOrg] = useState('TestOrg');
    const [currType, setCurrType] = useState(null);
    const CurrIntegration = integrationMapping[currType];

    const handleIntegrationSelect = (integrationType) => {
        setCurrType(integrationType);
        setIntegrationParams({});
    };

    return (
        <Box sx={{ width: '100%' }}>
            {/* User Configuration Section */}
            <Paper 
                elevation={0} 
                sx={{ 
                    p: 3, 
                    mb: 4, 
                    bgcolor: 'grey.50', 
                    borderRadius: 2,
                    border: '1px solid',
                    borderColor: 'grey.200',
                }}
            >
                <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', mb: 3 }}>
                    <PersonIcon sx={{ mr: 1, color: 'primary.main' }} />
                    Configuration
                </Typography>
                <Grid container spacing={3}>
                    <Grid item xs={12} md={6}>
                        <TextField
                            label="User ID"
                            value={user}
                            onChange={(e) => setUser(e.target.value)}
                            fullWidth
                            variant="outlined"
                            InputProps={{
                                startAdornment: <PersonIcon sx={{ mr: 1, color: 'action.active' }} />,
                            }}
                        />
                    </Grid>
                    <Grid item xs={12} md={6}>
                        <TextField
                            label="Organization ID"
                            value={org}
                            onChange={(e) => setOrg(e.target.value)}
                            fullWidth
                            variant="outlined"
                            InputProps={{
                                startAdornment: <BusinessIcon sx={{ mr: 1, color: 'action.active' }} />,
                            }}
                        />
                    </Grid>
                </Grid>
            </Paper>

            {/* Integration Selection */}
            <Box sx={{ mb: 4 }}>
                <Typography variant="h6" gutterBottom sx={{ mb: 3 }}>
                    Select Integration Platform
                </Typography>
                <Grid container spacing={3}>
                    {Object.entries(integrationInfo).map(([name, info]) => (
                        <Grid item xs={12} md={4} key={name}>
                            <IntegrationCard
                                name={name}
                                info={info}
                                selected={currType === name}
                                onClick={() => handleIntegrationSelect(name)}
                            />
                        </Grid>
                    ))}
                </Grid>
            </Box>

            {/* Selected Integration Component */}
            {currType && (
                <Fade in timeout={500}>
                    <Paper 
                        elevation={0} 
                        sx={{ 
                            p: 4, 
                            mb: 4, 
                            borderRadius: 2,
                            border: '2px solid',
                            borderColor: 'primary.light',
                            bgcolor: 'primary.50',
                        }}
                    >
                        <Typography 
                            variant="h6" 
                            gutterBottom 
                            sx={{ 
                                mb: 3,
                                color: 'primary.main',
                                display: 'flex',
                                alignItems: 'center',
                            }}
                        >
                            <Box 
                                sx={{ 
                                    width: 32, 
                                    height: 32, 
                                    borderRadius: '50%', 
                                    bgcolor: integrationInfo[currType].color, 
                                    display: 'flex', 
                                    alignItems: 'center', 
                                    justifyContent: 'center', 
                                    mr: 2,
                                    color: 'white',
                                }}
                            >
                                <ExtensionIcon />
                            </Box>
                            {currType} Integration
                        </Typography>
                        <CurrIntegration 
                            user={user} 
                            org={org} 
                            integrationParams={integrationParams} 
                            setIntegrationParams={setIntegrationParams} 
                        />
                    </Paper>
                </Fade>
            )}

            {/* Data Display Section */}
            {integrationParams?.credentials && (
                <Fade in timeout={700}>
                    <Paper 
                        elevation={0} 
                        sx={{ 
                            p: 4, 
                            borderRadius: 2,
                            border: '1px solid',
                            borderColor: 'success.light',
                            bgcolor: 'success.50',
                        }}
                    >
                        <Typography 
                            variant="h6" 
                            gutterBottom 
                            sx={{ 
                                mb: 3,
                                color: 'success.dark',
                                fontWeight: 600,
                            }}
                        >
                            📊 Integration Data
                        </Typography>
                        <DataForm 
                            integrationType={integrationParams?.type} 
                            credentials={integrationParams?.credentials} 
                        />
                    </Paper>
                </Fade>
            )}
        </Box>
    );
};
