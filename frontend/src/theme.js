import { createTheme } from '@mui/material/styles';

const theme = createTheme({
    palette: {
        mode: 'dark',
        primary: { main: '#3B82F6', light: '#60A5FA', dark: '#2563EB' },
        secondary: { main: '#A78BFA', light: '#C4B5FD', dark: '#7C3AED' },
        success: { main: '#10B981', light: '#34D399', dark: '#059669' },
        warning: { main: '#F59E0B', light: '#FBBF24', dark: '#D97706' },
        error: { main: '#EF4444', light: '#F87171', dark: '#DC2626' },
        background: { default: '#0F172A', paper: '#1E293B' },
        text: { primary: '#F1F5F9', secondary: '#94A3B8' },
        divider: '#334155',
    },
    typography: {
        fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, sans-serif",
        h4: { fontWeight: 700 },
        h5: { fontWeight: 600 },
        h6: { fontWeight: 600 },
    },
    shape: { borderRadius: 12 },
    components: {
        MuiCard: {
            styleOverrides: {
                root: {
                    backgroundImage: 'none',
                    border: '1px solid #334155',
                    transition: 'all 0.3s ease',
                    '&:hover': { borderColor: '#475569', transform: 'translateY(-2px)' },
                },
            },
        },
        MuiButton: {
            styleOverrides: {
                root: {
                    textTransform: 'none',
                    fontWeight: 600,
                    borderRadius: 10,
                    padding: '8px 20px',
                },
            },
        },
        MuiChip: {
            styleOverrides: {
                root: { fontWeight: 500 },
            },
        },
    },
});

export default theme;
