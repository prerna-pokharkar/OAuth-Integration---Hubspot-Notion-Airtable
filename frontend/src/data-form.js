import { useState } from 'react';
import {
    Box,
    Button,
    Typography,
    Paper,
    Divider,
    Card,
    CardContent,
    Chip,
    Grid,
    CircularProgress,
    Fade,
    Grow,
    Alert,
    IconButton,
    Collapse,
    LinearProgress,
} from '@mui/material';
import { styled } from '@mui/material/styles';
import axios from 'axios';
import DownloadIcon from '@mui/icons-material/Download';
import ClearIcon from '@mui/icons-material/Clear';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import ExpandLessIcon from '@mui/icons-material/ExpandLess';
import DataObjectIcon from '@mui/icons-material/DataObject';
import AccountCircleIcon from '@mui/icons-material/AccountCircle';
import BusinessIcon from '@mui/icons-material/Business';
import HandshakeIcon from '@mui/icons-material/Handshake';
import TableChartIcon from '@mui/icons-material/TableChart';
import DescriptionIcon from '@mui/icons-material/Description';
import CalendarTodayIcon from '@mui/icons-material/CalendarToday';

const endpointMapping = {
    'Notion': 'notion',
    'Airtable': 'airtable',
    'HubSpot': 'hubspot',
};

const typeIcons = {
    'CONTACT': AccountCircleIcon,
    'COMPANY': BusinessIcon,
    'DEAL': HandshakeIcon,
    'BASE': TableChartIcon,
    'TABLE': TableChartIcon,
    'PAGE': DescriptionIcon,
    'ITEM': DataObjectIcon,
};

const typeColors = {
    'CONTACT': '#4CAF50',
    'COMPANY': '#2196F3',
    'DEAL': '#FF9800',
    'BASE': '#9C27B0',
    'TABLE': '#673AB7',
    'PAGE': '#607D8B',
    'ITEM': '#795548',
};

// Styled components
const StyledCard = styled(Card)(({ theme, itemType }) => ({
    borderLeft: `4px solid ${typeColors[itemType] || theme.palette.primary.main}`,
    transition: 'all 0.3s ease-in-out',
    '&:hover': {
        transform: 'translateX(4px)',
        boxShadow: theme.shadows[4],
    },
}));

const StatCard = styled(Paper)(({ theme }) => ({
    padding: theme.spacing(2),
    textAlign: 'center',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    color: 'white',
    borderRadius: theme.spacing(2),
}));

const ItemCard = ({ item, index, expanded, onToggle }) => {
    const IconComponent = typeIcons[item.type?.toUpperCase()] || DataObjectIcon;
    const itemColor = typeColors[item.type?.toUpperCase()] || '#607D8B';

    return (
        <Grow in timeout={(index + 1) * 200}>
            <StyledCard elevation={2} sx={{ mb: 2 }} itemType={item.type?.toUpperCase()}>
                <CardContent>
                    <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
                        <Box display="flex" alignItems="center">
                            <Box
                                sx={{
                                    width: 40,
                                    height: 40,
                                    borderRadius: '50%',
                                    bgcolor: itemColor,
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    mr: 2,
                                    color: 'white',
                                }}
                            >
                                <IconComponent />
                            </Box>
                            <Box>
                                <Typography variant="h6" fontWeight={600}>
                                    {item.name || 'Untitled'}
                                </Typography>
                                <Chip 
                                    label={item.type?.toUpperCase() || 'ITEM'} 
                                    size="small" 
                                    sx={{ bgcolor: itemColor, color: 'white', fontWeight: 600 }}
                                />
                            </Box>
                        </Box>
                        <IconButton onClick={onToggle} size="small">
                            {expanded ? <ExpandLessIcon /> : <ExpandMoreIcon />}
                        </IconButton>
                    </Box>

                    <Collapse in={expanded}>
                        <Grid container spacing={2}>
                            <Grid item xs={12} md={6}>
                                <Typography variant="body2" color="text.secondary" gutterBottom>
                                    <strong>ID:</strong> {item.id || 'N/A'}
                                </Typography>
                            </Grid>
                            {item.creation_time && (
                                <Grid item xs={12} md={6}>
                                    <Box display="flex" alignItems="center">
                                        <CalendarTodayIcon sx={{ mr: 1, fontSize: 16, color: 'text.secondary' }} />
                                        <Typography variant="body2" color="text.secondary">
                                            <strong>Created:</strong> {new Date(item.creation_time).toLocaleDateString()}
                                        </Typography>
                                    </Box>
                                </Grid>
                            )}
                            {item.last_modified_time && (
                                <Grid item xs={12} md={6}>
                                    <Typography variant="body2" color="text.secondary">
                                        <strong>Last Modified:</strong> {new Date(item.last_modified_time).toLocaleDateString()}
                                    </Typography>
                                </Grid>
                            )}
                            {item.parent_id && (
                                <Grid item xs={12} md={6}>
                                    <Typography variant="body2" color="text.secondary">
                                        <strong>Parent ID:</strong> {item.parent_id}
                                    </Typography>
                                </Grid>
                            )}
                            {item.parent_path_or_name && (
                                <Grid item xs={12}>
                                    <Typography variant="body2" color="text.secondary">
                                        <strong>Parent:</strong> {item.parent_path_or_name}
                                    </Typography>
                                </Grid>
                            )}
                            {item.data && Object.keys(item.data).length > 0 && (
                                <Grid item xs={12}>
                                    <Paper elevation={0} sx={{ p: 2, bgcolor: 'grey.50', borderRadius: 1 }}>
                                        <Typography variant="caption" color="text.secondary" gutterBottom display="block">
                                            Additional Data:
                                        </Typography>
                                        <Typography variant="body2" sx={{ fontFamily: 'monospace', fontSize: '0.8rem' }}>
                                            {JSON.stringify(item.data, null, 2)}
                                        </Typography>
                                    </Paper>
                                </Grid>
                            )}
                        </Grid>
                    </Collapse>
                </CardContent>
            </StyledCard>
        </Grow>
    );
};

export const DataForm = ({ integrationType, credentials }) => {
    const [loadedData, setLoadedData] = useState(null);
    const [loading, setLoading] = useState(false);
    const [expandedItems, setExpandedItems] = useState(new Set());
    const endpoint = endpointMapping[integrationType];

    const handleLoad = async () => {
        setLoading(true);
        try {
            const formData = new FormData();
            formData.append('credentials', JSON.stringify(credentials));
            const response = await axios.post(`http://localhost:8000/integrations/${endpoint}/load`, formData);
            const data = response.data;
            setLoadedData(data);
            // Auto-expand first few items
            setExpandedItems(new Set([0, 1, 2]));
        } catch (e) {
            alert(e?.response?.data?.detail || 'An error occurred while loading data');
        } finally {
            setLoading(false);
        }
    };

    const toggleItemExpansion = (index) => {
        const newExpanded = new Set(expandedItems);
        if (newExpanded.has(index)) {
            newExpanded.delete(index);
        } else {
            newExpanded.add(index);
        }
        setExpandedItems(newExpanded);
    };

    const expandAll = () => {
        const items = loadedData?.items || [];
        setExpandedItems(new Set(items.map((_, index) => index)));
    };

    const collapseAll = () => {
        setExpandedItems(new Set());
    };

    const renderLoadedData = () => {
        if (!loadedData) return null;

        const items = loadedData.items || (Array.isArray(loadedData) ? loadedData : []);
        const message = loadedData.message || `Successfully loaded ${items.length} ${integrationType} items`;

        // Calculate statistics
        const typeStats = items.reduce((acc, item) => {
            const type = item.type?.toUpperCase() || 'UNKNOWN';
            acc[type] = (acc[type] || 0) + 1;
            return acc;
        }, {});

        return (
            <Fade in timeout={500}>
                <Box sx={{ mt: 3 }}>
                    {/* Success Alert */}
                    <Alert severity="success" sx={{ mb: 3, borderRadius: 2 }}>
                        <Typography variant="body1" fontWeight={600}>
                            {message}
                        </Typography>
                    </Alert>

                    {items.length > 0 && (
                        <>
                            {/* Statistics Cards */}
                            <Grid container spacing={2} sx={{ mb: 3 }}>
                                <Grid item xs={6} md={3}>
                                    <StatCard elevation={3}>
                                        <Typography variant="h4" fontWeight={700}>
                                            {items.length}
                                        </Typography>
                                        <Typography variant="body2">Total Items</Typography>
                                    </StatCard>
                                </Grid>
                                <Grid item xs={6} md={3}>
                                    <StatCard elevation={3}>
                                        <Typography variant="h4" fontWeight={700}>
                                            {Object.keys(typeStats).length}
                                        </Typography>
                                        <Typography variant="body2">Types</Typography>
                                    </StatCard>
                                </Grid>
                                <Grid item xs={6} md={3}>
                                    <StatCard elevation={3}>
                                        <Typography variant="h4" fontWeight={700}>
                                            {integrationType}
                                        </Typography>
                                        <Typography variant="body2">Platform</Typography>
                                    </StatCard>
                                </Grid>
                                <Grid item xs={6} md={3}>
                                    <StatCard elevation={3}>
                                        <Typography variant="h4" fontWeight={700}>
                                            {expandedItems.size}
                                        </Typography>
                                        <Typography variant="body2">Expanded</Typography>
                                    </StatCard>
                                </Grid>
                            </Grid>

                            {/* Type Distribution */}
                            <Paper elevation={0} sx={{ p: 2, mb: 3, bgcolor: 'grey.50', borderRadius: 2 }}>
                                <Typography variant="subtitle1" fontWeight={600} gutterBottom>
                                    Item Types Distribution
                                </Typography>
                                <Box display="flex" flexWrap="wrap" gap={1}>
                                    {Object.entries(typeStats).map(([type, count]) => (
                                        <Chip
                                            key={type}
                                            label={`${type}: ${count}`}
                                            sx={{
                                                bgcolor: typeColors[type] || '#607D8B',
                                                color: 'white',
                                                fontWeight: 600,
                                            }}
                                        />
                                    ))}
                                </Box>
                            </Paper>

                            {/* Expand/Collapse Controls */}
                            <Box display="flex" gap={1} mb={2}>
                                <Button 
                                    variant="outlined" 
                                    size="small" 
                                    onClick={expandAll}
                                    startIcon={<ExpandMoreIcon />}
                                >
                                    Expand All
                                </Button>
                                <Button 
                                    variant="outlined" 
                                    size="small" 
                                    onClick={collapseAll}
                                    startIcon={<ExpandLessIcon />}
                                >
                                    Collapse All
                                </Button>
                            </Box>

                            {/* Progress Bar for Large Lists */}
                            {items.length > 10 && (
                                <Box sx={{ mb: 2 }}>
                                    <Typography variant="body2" color="text.secondary" gutterBottom>
                                        Viewing {items.length} items
                                    </Typography>
                                    <LinearProgress 
                                        variant="determinate" 
                                        value={100} 
                                        sx={{ borderRadius: 1, height: 6 }}
                                    />
                                </Box>
                            )}

                            {/* Items List */}
                            <Box>
                                {items.map((item, index) => (
                                    <ItemCard
                                        key={item.id || index}
                                        item={item}
                                        index={index}
                                        expanded={expandedItems.has(index)}
                                        onToggle={() => toggleItemExpansion(index)}
                                    />
                                ))}
                            </Box>
                        </>
                    )}

                    {items.length === 0 && (
                        <Paper elevation={0} sx={{ p: 4, textAlign: 'center', bgcolor: 'grey.50', borderRadius: 2 }}>
                            <DataObjectIcon sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
                            <Typography variant="h6" color="text.secondary" gutterBottom>
                                No items found
                            </Typography>
                            <Typography variant="body2" color="text.secondary">
                                The integration loaded successfully but returned no data items.
                            </Typography>
                        </Paper>
                    )}
                </Box>
            </Fade>
        );
    };

    return (
        <Box sx={{ width: '100%' }}>
            <Box display="flex" gap={2} mb={3}>
                <Button
                    onClick={handleLoad}
                    variant="contained"
                    size="large"
                    disabled={loading}
                    startIcon={loading ? <CircularProgress size={20} color="inherit" /> : <DownloadIcon />}
                    sx={{ 
                        borderRadius: 2,
                        textTransform: 'none',
                        fontWeight: 600,
                        px: 3,
                    }}
                >
                    {loading ? 'Loading Data...' : 'Load Data'}
                </Button>
                
                {loadedData && (
                    <Button
                        onClick={() => {
                            setLoadedData(null);
                            setExpandedItems(new Set());
                        }}
                        variant="outlined"
                        size="large"
                        startIcon={<ClearIcon />}
                        sx={{ 
                            borderRadius: 2,
                            textTransform: 'none',
                            fontWeight: 600,
                        }}
                    >
                        Clear Data
                    </Button>
                )}
            </Box>
            
            {renderLoadedData()}
        </Box>
    );
};
