import { IntegrationForm } from './integration-form';
import { 
  CssBaseline, 
  ThemeProvider, 
  createTheme,
  Container,
  Typography,
  Box,
  AppBar,
  Toolbar,
  Paper,
  Chip,
  Grid
} from '@mui/material';
import { styled } from '@mui/material/styles';
import IntegrationInstructionsIcon from '@mui/icons-material/IntegrationInstructions';
import CloudIcon from '@mui/icons-material/Cloud';
import SecurityIcon from '@mui/icons-material/Security';
import SpeedIcon from '@mui/icons-material/Speed';

// Create a modern theme with VectorShift branding
const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#6366f1', // Modern indigo
      light: '#818cf8',
      dark: '#4f46e5',
    },
    secondary: {
      main: '#ec4899', // Modern pink
      light: '#f472b6',
      dark: '#db2777',
    },
    background: {
      default: '#f8fafc',
      paper: '#ffffff',
    },
    text: {
      primary: '#1e293b',
      secondary: '#64748b',
    },
  },
  typography: {
    fontFamily: '"Inter", "Segoe UI", "Roboto", sans-serif',
    h3: {
      fontWeight: 700,
      letterSpacing: '-0.025em',
    },
    h4: {
      fontWeight: 600,
      letterSpacing: '-0.025em',
    },
    h6: {
      fontWeight: 600,
    },
  },
  shape: {
    borderRadius: 12,
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          textTransform: 'none',
          fontWeight: 600,
          borderRadius: 8,
          padding: '8px 24px',
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          boxShadow: '0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06)',
          '&:hover': {
            boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)',
            transform: 'translateY(-2px)',
            transition: 'all 0.2s ease-in-out',
          },
        },
      },
    },
  },
});

// Gradient background component
const GradientBackground = styled(Box)(({ theme }) => ({
  background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
  minHeight: '40vh',
  display: 'flex',
  alignItems: 'center',
  position: 'relative',
  '&::before': {
    content: '""',
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    background: 'rgba(0, 0, 0, 0.1)',
  },
}));

// Feature card component
const FeatureCard = ({ icon, title, description }) => (
  <Paper 
    elevation={0} 
    sx={{ 
      p: 3, 
      textAlign: 'center',
      background: 'rgba(255, 255, 255, 0.8)',
      backdropFilter: 'blur(10px)',
      border: '1px solid rgba(255, 255, 255, 0.2)',
      height: '100%',
    }}
  >
    <Box sx={{ color: 'primary.main', mb: 2 }}>
      {icon}
    </Box>
    <Typography variant="h6" gutterBottom color="text.primary">
      {title}
    </Typography>
    <Typography variant="body2" color="text.secondary">
      {description}
    </Typography>
  </Paper>
);

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      
      {/* Modern App Bar */}
      <AppBar position="static" elevation={0} sx={{ background: 'rgba(255, 255, 255, 0.95)', backdropFilter: 'blur(10px)' }}>
        <Toolbar>
          <IntegrationInstructionsIcon sx={{ mr: 2, color: 'primary.main' }} />
          <Typography variant="h6" component="div" sx={{ flexGrow: 1, color: 'text.primary', fontWeight: 700 }}>
            VectorShift Integrations
          </Typography>
          <Chip 
            label="Technical Assessment" 
            color="primary" 
            variant="outlined"
            size="small"
          />
        </Toolbar>
      </AppBar>

      {/* Hero Section */}
      <GradientBackground>
        <Container maxWidth="lg" sx={{ position: 'relative', zIndex: 1 }}>
          <Box textAlign="center" py={8}>
            <Typography 
              variant="h3" 
              component="h1" 
              gutterBottom 
              sx={{ 
                color: 'white',
                mb: 3,
                textShadow: '0 2px 4px rgba(0,0,0,0.3)',
              }}
            >
              Enterprise OAuth Integrations
            </Typography>
            <Typography 
              variant="h6" 
              sx={{ 
                color: 'rgba(255, 255, 255, 0.9)',
                mb: 4,
                maxWidth: '600px',
                mx: 'auto',
                textShadow: '0 1px 2px rgba(0,0,0,0.3)',
              }}
            >
              Production-ready OAuth 2.0 integrations with HubSpot, Notion, and AirTable featuring PKCE security, comprehensive error handling, and professional UI design.
            </Typography>
            
            {/* Feature highlights */}
            <Grid container spacing={3} sx={{ mt: 4 }}>
              <Grid item xs={12} md={3}>
                <FeatureCard
                  icon={<SecurityIcon fontSize="large" />}
                  title="Enterprise Security"
                  description="PKCE, state validation, and secure session management"
                />
              </Grid>
              <Grid item xs={12} md={3}>
                <FeatureCard
                  icon={<CloudIcon fontSize="large" />}
                  title="Real OAuth Apps"
                  description="Live integrations with production API endpoints"
                />
              </Grid>
              <Grid item xs={12} md={3}>
                <FeatureCard
                  icon={<SpeedIcon fontSize="large" />}
                  title="Modern Architecture"
                  description="FastAPI backend with Redis and React frontend"
                />
              </Grid>
              <Grid item xs={12} md={3}>
                <FeatureCard
                  icon={<IntegrationInstructionsIcon fontSize="large" />}
                  title="Professional UI"
                  description="Material-UI components with beautiful data display"
                />
              </Grid>
            </Grid>
          </Box>
        </Container>
      </GradientBackground>

      {/* Main Content */}
      <Container maxWidth="lg" sx={{ py: 6 }}>
        <Box textAlign="center" mb={6}>
          <Typography variant="h4" component="h2" gutterBottom color="text.primary">
            Test the Integrations
          </Typography>
          <Typography variant="body1" color="text.secondary" sx={{ maxWidth: '600px', mx: 'auto' }}>
            Select an integration below to test OAuth authentication and data loading. 
            Each integration demonstrates production-grade security and error handling.
          </Typography>
        </Box>
        
        {/* Integration Form */}
        <Paper 
          elevation={0} 
          sx={{ 
            p: 4, 
            borderRadius: 3,
            background: 'rgba(255, 255, 255, 0.8)',
            backdropFilter: 'blur(10px)',
            border: '1px solid rgba(0, 0, 0, 0.05)',
          }}
        >
          <IntegrationForm />
        </Paper>
      </Container>

      {/* Footer */}
      <Box 
        component="footer" 
        sx={{ 
          bgcolor: 'grey.100', 
          py: 4, 
          mt: 6,
          borderTop: '1px solid',
          borderColor: 'grey.200',
        }}
      >
        <Container maxWidth="lg">
          <Typography variant="body2" color="text.secondary" align="center">
            VectorShift Integrations Technical Assessment - Built with FastAPI, React, and Material-UI
          </Typography>
          <Typography variant="caption" color="text.secondary" align="center" display="block" sx={{ mt: 1 }}>
            Featuring production-grade OAuth 2.0 with PKCE security and comprehensive error handling
          </Typography>
        </Container>
      </Box>
    </ThemeProvider>
  );
}

export default App;
