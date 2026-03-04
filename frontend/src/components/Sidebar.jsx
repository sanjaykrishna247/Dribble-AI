/** Dribble AI - Sidebar Navigation Component. */
import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import {
    Drawer, List, ListItemButton, ListItemIcon, ListItemText,
    Typography, Box, Avatar, Divider, Badge,
} from '@mui/material';
import {
    Dashboard, Analytics, Lightbulb, Warning,
    ChatBubble, Person, Logout, Hub,
} from '@mui/icons-material';
import { useAuth } from '../contexts/AuthContext';
import DribbleLogo from './DribbleLogo';
import api from '../api/client';

const DRAWER_WIDTH = 260;

const menuItems = [
    { text: 'Dashboard', icon: <Dashboard />, path: '/' },
    { text: 'Analytics', icon: <Analytics />, path: '/analytics' },
    { text: 'Recommendations', icon: <Lightbulb />, path: '/recommendations' },
    { text: 'Risks', icon: <Warning />, path: '/risks' },
    { text: 'AI Chat', icon: <ChatBubble />, path: '/chat' },
    { text: 'Integrations', icon: <Hub />, path: '/integrations' },
    { text: 'Profile', icon: <Person />, path: '/profile' },
];

export default function Sidebar() {
    const navigate = useNavigate();
    const location = useLocation();
    const { user, logout } = useAuth();
    const [riskCount, setRiskCount] = useState(0);

    useEffect(() => {
        if (!user) return;
        api.get(`/api/risk/${user.id}/summary`).then(res => {
            setRiskCount(res.data.risk_count || 0);
        }).catch(() => { });
    }, [user]);

    return (
        <Drawer
            variant="permanent"
            sx={{
                width: DRAWER_WIDTH,
                flexShrink: 0,
                '& .MuiDrawer-paper': {
                    width: DRAWER_WIDTH,
                    boxSizing: 'border-box',
                    background: 'linear-gradient(180deg, #0F172A 0%, #1E293B 100%)',
                    borderRight: '1px solid #334155',
                },
            }}
        >
            {/* Logo */}
            <Box sx={{ p: 3, display: 'flex', alignItems: 'center', gap: 1.5 }}>
                <DribbleLogo size={36} />
                <Box>
                    <Typography variant="h6" sx={{ fontWeight: 800, color: '#F1F5F9', lineHeight: 1.2, letterSpacing: -0.5 }}>
                        Dribble AI
                    </Typography>
                    <Typography variant="caption" sx={{ color: '#64748B', fontSize: '0.65rem', letterSpacing: 1 }}>
                        PLACEMENT TRACKER
                    </Typography>
                </Box>
            </Box>

            <Divider sx={{ borderColor: '#334155', mx: 2 }} />

            {/* User Info */}
            <Box sx={{ p: 2, display: 'flex', alignItems: 'center', gap: 1.5, mt: 1 }}>
                <Avatar sx={{ bgcolor: '#3B82F6', width: 36, height: 36, fontSize: 14 }}>
                    {user?.name?.[0] || 'U'}
                </Avatar>
                <Box>
                    <Typography variant="body2" sx={{ fontWeight: 600, color: '#F1F5F9' }}>
                        {user?.name || 'Student'}
                    </Typography>
                    <Typography variant="caption" sx={{ color: '#64748B' }}>
                        {user?.email || ''}
                    </Typography>
                </Box>
            </Box>

            <Divider sx={{ borderColor: '#334155', mx: 2, mb: 1 }} />

            {/* Menu Items */}
            <List sx={{ px: 1.5, flex: 1 }}>
                {menuItems.map((item) => {
                    const isActive = location.pathname === item.path;
                    return (
                        <ListItemButton
                            key={item.text}
                            onClick={() => navigate(item.path)}
                            sx={{
                                borderRadius: 2,
                                mb: 0.5,
                                py: 1.2,
                                px: 2,
                                bgcolor: isActive ? 'rgba(59, 130, 246, 0.15)' : 'transparent',
                                borderLeft: isActive ? '3px solid #3B82F6' : '3px solid transparent',
                                '&:hover': {
                                    bgcolor: 'rgba(59, 130, 246, 0.08)',
                                },
                            }}
                        >
                            <ListItemIcon sx={{ color: isActive ? '#3B82F6' : '#94A3B8', minWidth: 40 }}>
                                {item.text === 'Risks' ? (
                                    <Badge badgeContent={riskCount} color="error" invisible={riskCount === 0}>
                                        <Warning />
                                    </Badge>
                                ) : item.icon}
                            </ListItemIcon>
                            <ListItemText
                                primary={item.text}
                                primaryTypographyProps={{
                                    fontSize: '0.875rem',
                                    fontWeight: isActive ? 600 : 400,
                                    color: isActive ? '#F1F5F9' : '#94A3B8',
                                }}
                            />
                        </ListItemButton>
                    );
                })}
            </List>

            {/* Logout */}
            <List sx={{ px: 1.5, pb: 2 }}>
                <ListItemButton
                    onClick={logout}
                    sx={{ borderRadius: 2, py: 1.2, px: 2, '&:hover': { bgcolor: 'rgba(239, 68, 68, 0.1)' } }}
                >
                    <ListItemIcon sx={{ color: '#EF4444', minWidth: 40 }}>
                        <Logout />
                    </ListItemIcon>
                    <ListItemText
                        primary="Logout"
                        primaryTypographyProps={{ fontSize: '0.875rem', color: '#EF4444' }}
                    />
                </ListItemButton>
            </List>
        </Drawer>
    );
}

export { DRAWER_WIDTH };
