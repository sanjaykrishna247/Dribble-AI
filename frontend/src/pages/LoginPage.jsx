/** Dribble AI - Login / Register Page. */
import React, { useState } from 'react';
import {
    Box, Card, CardContent, TextField, Button, Typography, Tab, Tabs,
    Alert, CircularProgress, InputAdornment, IconButton,
} from '@mui/material';
import { Visibility, VisibilityOff } from '@mui/icons-material';
import DribbleLogo from '../components/DribbleLogo';
import { useAuth } from '../contexts/AuthContext';

export default function LoginPage() {
    const { login, register, loading } = useAuth();
    const [tab, setTab] = useState(0);
    const [form, setForm] = useState({ name: '', email: '', password: '' });
    const [error, setError] = useState('');
    const [showPw, setShowPw] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        let result;
        if (tab === 0) {
            result = await login(form.email, form.password);
        } else {
            if (!form.name.trim()) { setError('Name is required'); return; }
            result = await register(form.name, form.email, form.password);
        }
        if (!result.success) setError(result.error);
    };

    return (
        <Box sx={{
            minHeight: '100vh',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            background: 'linear-gradient(135deg, #0F172A 0%, #1E293B 50%, #0F172A 100%)',
            position: 'relative', overflow: 'hidden',
        }}>
            {/* Decorative elements */}
            <Box sx={{
                position: 'absolute', width: 400, height: 400, borderRadius: '50%',
                background: 'radial-gradient(circle, rgba(59,130,246,0.15) 0%, transparent 70%)',
                top: -100, right: -100,
            }} />
            <Box sx={{
                position: 'absolute', width: 300, height: 300, borderRadius: '50%',
                background: 'radial-gradient(circle, rgba(167,139,250,0.1) 0%, transparent 70%)',
                bottom: -80, left: -80,
            }} />

            <Card sx={{
                width: 420, maxWidth: '90vw', position: 'relative', zIndex: 1,
                background: 'rgba(30, 41, 59, 0.9)', backdropFilter: 'blur(20px)',
                border: '1px solid rgba(51, 65, 85, 0.6)',
            }}>
                <CardContent sx={{ p: 4 }}>
                    {/* Logo */}
                    <Box sx={{ textAlign: 'center', mb: 3 }}>
                        <DribbleLogo size={56} />
                        <Typography variant="h4" sx={{ fontWeight: 800, color: '#F1F5F9', letterSpacing: -1 }}>
                            Dribble AI
                        </Typography>
                        <Typography variant="body2" sx={{ color: '#64748B', mt: 0.5 }}>
                            Intelligent Placement Readiness Tracker
                        </Typography>
                    </Box>

                    {/* Tabs */}
                    <Tabs
                        value={tab} onChange={(_, v) => { setTab(v); setError(''); }}
                        variant="fullWidth"
                        sx={{ mb: 3, '& .MuiTab-root': { fontWeight: 600 } }}
                    >
                        <Tab label="Sign In" />
                        <Tab label="Register" />
                    </Tabs>

                    {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

                    <form onSubmit={handleSubmit}>
                        {tab === 1 && (
                            <TextField
                                fullWidth label="Full Name" variant="outlined" sx={{ mb: 2 }}
                                value={form.name}
                                onChange={(e) => setForm({ ...form, name: e.target.value })}
                            />
                        )}
                        <TextField
                            fullWidth label="Email" type="email" variant="outlined" sx={{ mb: 2 }}
                            value={form.email}
                            onChange={(e) => setForm({ ...form, email: e.target.value })}
                            required
                        />
                        <TextField
                            fullWidth label="Password" variant="outlined" sx={{ mb: 3 }}
                            type={showPw ? 'text' : 'password'}
                            value={form.password}
                            onChange={(e) => setForm({ ...form, password: e.target.value })}
                            required
                            InputProps={{
                                endAdornment: (
                                    <InputAdornment position="end">
                                        <IconButton onClick={() => setShowPw(!showPw)} edge="end" sx={{ color: '#94A3B8' }}>
                                            {showPw ? <VisibilityOff /> : <Visibility />}
                                        </IconButton>
                                    </InputAdornment>
                                ),
                            }}
                        />
                        <Button
                            type="submit" fullWidth variant="contained" size="large" disabled={loading}
                            sx={{
                                py: 1.5, fontSize: '1rem',
                                background: 'linear-gradient(135deg, #3B82F6, #2563EB)',
                                '&:hover': { background: 'linear-gradient(135deg, #2563EB, #1D4ED8)' },
                            }}
                        >
                            {loading ? <CircularProgress size={24} color="inherit" /> : (tab === 0 ? 'Sign In' : 'Create Account')}
                        </Button>
                    </form>

                    {/* Demo credentials hint */}
                    <Box sx={{ mt: 3, p: 2, bgcolor: 'rgba(59,130,246,0.08)', borderRadius: 2, border: '1px solid rgba(59,130,246,0.2)' }}>
                        <Typography variant="caption" sx={{ color: '#64748B', display: 'block', mb: 0.5 }}>
                            Demo credentials:
                        </Typography>
                        <Typography variant="caption" sx={{ color: '#94A3B8', fontFamily: 'monospace' }}>
                            rajesh@dribble.ai / password123
                        </Typography>
                    </Box>
                </CardContent>
            </Card>
        </Box>
    );
}
