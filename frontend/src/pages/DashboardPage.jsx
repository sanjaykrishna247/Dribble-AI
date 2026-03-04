/** Dribble AI - Dashboard Page. */
import React, { useState, useEffect } from 'react';
import {
    Box, Grid, Card, CardContent, Typography, Chip, LinearProgress,
    List, ListItem, ListItemText, ListItemIcon, Button, Skeleton,
} from '@mui/material';
import {
    TrendingUp, TrendingDown, TrendingFlat, Code, Psychology,
    Groups, Work, Warning, CheckCircle, ArrowForward,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import api from '../api/client';
import WaterfallChart from '../components/WaterfallChart';
import { InfoOutlined } from '@mui/icons-material';

const statusColors = { green: '#10B981', yellow: '#F59E0B', red: '#EF4444' };
const trendIcons = {
    improving: <TrendingUp sx={{ color: '#10B981' }} />,
    stable: <TrendingFlat sx={{ color: '#F59E0B' }} />,
    declining: <TrendingDown sx={{ color: '#EF4444' }} />,
};
const activityIcons = {
    coding: <Code sx={{ color: '#3B82F6' }} />,
    aptitude: <Psychology sx={{ color: '#A78BFA' }} />,
    soft_skill: <Groups sx={{ color: '#10B981' }} />,
    industry_exposure: <Work sx={{ color: '#F59E0B' }} />,
};

export default function DashboardPage() {
    const { user } = useAuth();
    const navigate = useNavigate();
    const [drift, setDrift] = useState(null);
    const [placement, setPlacement] = useState(null);
    const [risks, setRisks] = useState([]);
    const [activities, setActivities] = useState([]);
    const [recs, setRecs] = useState(null);
    const [loading, setLoading] = useState(true);
    const [showXAI, setShowXAI] = useState(false);

    useEffect(() => {
        if (!user) return;
        const uid = user.id;
        Promise.allSettled([
            api.get(`/api/drift/${uid}`),
            api.get(`/api/placement/${uid}`),
            api.get(`/api/risk/${uid}`),
            api.get(`/api/activity/${uid}?limit=5`),
            api.get(`/api/recommendations/${uid}`),
        ]).then(([d, p, r, a, rec]) => {
            if (d.status === 'fulfilled') setDrift(d.value.data);
            if (p.status === 'fulfilled') setPlacement(p.value.data);
            if (r.status === 'fulfilled') setRisks(r.value.data);
            if (a.status === 'fulfilled') setActivities(a.value.data);
            if (rec.status === 'fulfilled' && rec.value.data.length > 0) setRecs(rec.value.data[0]);
            setLoading(false);
        });
    }, [user]);

    if (loading) {
        return (
            <Box className="fade-in">
                <Typography variant="h4" sx={{ mb: 3, fontWeight: 700 }}>Dashboard</Typography>
                <Grid container spacing={3}>
                    {[1, 2, 3, 4].map(i => (
                        <Grid item xs={12} md={6} lg={3} key={i}>
                            <Skeleton variant="rounded" height={180} sx={{ bgcolor: '#1E293B' }} />
                        </Grid>
                    ))}
                </Grid>
            </Box>
        );
    }

    return (
        <Box className="fade-in">
            <Box sx={{ mb: 3, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <Box>
                    <Typography variant="h4" sx={{ fontWeight: 700 }}>
                        Welcome back, {user?.name?.split(' ')[0]} 👋
                    </Typography>
                    <Typography variant="body2" sx={{ color: '#94A3B8', mt: 0.5 }}>
                        Here's your placement readiness overview
                    </Typography>
                </Box>
            </Box>

            <Grid container spacing={3}>
                {/* Drift Score Card */}
                <Grid item xs={12} md={6} lg={3}>
                    <Card sx={{
                        background: `linear-gradient(135deg, ${statusColors[drift?.status || 'green']}15, ${statusColors[drift?.status || 'green']}05)`,
                        borderColor: `${statusColors[drift?.status || 'green']}40`,
                    }}>
                        <CardContent sx={{ p: 3 }}>
                            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1 }}>
                                <Typography variant="body2" sx={{ color: '#94A3B8', fontWeight: 500 }}>
                                    Drift Score
                                </Typography>
                                <Chip label="ML 🤖" size="small" sx={{ height: 18, fontSize: '0.55rem', bgcolor: 'rgba(139,92,246,0.15)', color: '#A78BFA', fontWeight: 700 }} />
                            </Box>
                            <Box sx={{ display: 'flex', alignItems: 'baseline', gap: 1 }}>
                                <Typography variant="h3" sx={{ fontWeight: 800, color: statusColors[drift?.status || 'green'] }}>
                                    {drift?.drift_score?.toFixed(0) || '—'}
                                </Typography>
                                <Typography variant="h6" sx={{ color: '#94A3B8' }}>%</Typography>
                            </Box>
                            <Box sx={{ display: 'flex', gap: 1, mt: 1.5, alignItems: 'center' }}>
                                <Chip
                                    label={drift?.status?.toUpperCase() || 'N/A'} size="small"
                                    sx={{ bgcolor: `${statusColors[drift?.status || 'green']}20`, color: statusColors[drift?.status || 'green'], fontWeight: 600 }}
                                />
                                {trendIcons[drift?.trend || 'stable']}
                                <Typography variant="caption" sx={{ color: '#94A3B8' }}>
                                    {drift?.trend || 'stable'}
                                </Typography>
                            </Box>
                        </CardContent>
                    </Card>
                </Grid>

                {/* Placement Probability Card */}
                <Grid item xs={12} md={6} lg={3}>
                    <Card sx={{ background: 'linear-gradient(135deg, rgba(59,130,246,0.1), rgba(59,130,246,0.02))' }}>
                        <CardContent sx={{ p: 3 }}>
                            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1 }}>
                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                    <Typography variant="body2" sx={{ color: '#94A3B8', fontWeight: 500 }}>
                                        Placement Probability
                                    </Typography>
                                    <Chip label="ML 🤖" size="small" sx={{ height: 18, fontSize: '0.55rem', bgcolor: 'rgba(139,92,246,0.15)', color: '#A78BFA', fontWeight: 700 }} />
                                </Box>
                                <Button size="small" variant="text" onClick={() => setShowXAI(!showXAI)}
                                    sx={{ minWidth: 0, p: 0.5, color: '#64748B', '&:hover': { color: '#3B82F6' } }}>
                                    <InfoOutlined fontSize="small" />
                                </Button>
                            </Box>
                            <Box sx={{ display: 'flex', alignItems: 'baseline', gap: 1 }}>
                                <Typography variant="h3" sx={{ fontWeight: 800, color: '#3B82F6' }}>
                                    {placement?.probability?.toFixed(0) || '—'}
                                </Typography>
                                <Typography variant="h6" sx={{ color: '#94A3B8' }}>%</Typography>
                            </Box>
                            {placement?.weakness_areas?.length > 0 && (
                                <Box sx={{ mt: 1.5 }}>
                                    <Typography variant="caption" sx={{ color: '#64748B' }}>Focus areas:</Typography>
                                    <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap', mt: 0.5 }}>
                                        {placement.weakness_areas.slice(0, 2).map(w => (
                                            <Chip key={w} label={w} size="small" sx={{ fontSize: '0.65rem', height: 22 }} />
                                        ))}
                                    </Box>
                                </Box>
                            )}
                            {showXAI && placement?.waterfall_data && (
                                <WaterfallChart data={placement.waterfall_data} />
                            )}
                        </CardContent>
                    </Card>
                </Grid>

                {/* Risk Alert Card */}
                <Grid item xs={12} md={6} lg={3}>
                    <Card sx={{ background: risks.length > 0 ? 'linear-gradient(135deg, rgba(239,68,68,0.1), rgba(239,68,68,0.02))' : undefined }}>
                        <CardContent sx={{ p: 3 }}>
                            <Typography variant="body2" sx={{ color: '#94A3B8', mb: 1, fontWeight: 500 }}>
                                Active Risks
                            </Typography>
                            <Typography variant="h3" sx={{ fontWeight: 800, color: risks.length > 0 ? '#EF4444' : '#10B981' }}>
                                {risks.length}
                            </Typography>
                            {risks.length > 0 ? (
                                <Box sx={{ mt: 1 }}>
                                    <Chip icon={<Warning />} label={risks[0]?.severity?.toUpperCase()} size="small"
                                        color={risks[0]?.severity === 'critical' ? 'error' : 'warning'} sx={{ fontWeight: 600 }} />
                                    <Button size="small" onClick={() => navigate('/risks')} sx={{ mt: 1, display: 'block' }}
                                        endIcon={<ArrowForward />}>View All</Button>
                                </Box>
                            ) : (
                                <Box sx={{ mt: 1, display: 'flex', alignItems: 'center', gap: 0.5 }}>
                                    <CheckCircle sx={{ color: '#10B981', fontSize: 18 }} />
                                    <Typography variant="caption" sx={{ color: '#10B981' }}>All clear!</Typography>
                                </Box>
                            )}
                        </CardContent>
                    </Card>
                </Grid>

                {/* Weekly Progress Card */}
                <Grid item xs={12} md={6} lg={3}>
                    <Card sx={{ background: 'linear-gradient(135deg, rgba(167,139,250,0.1), rgba(167,139,250,0.02))' }}>
                        <CardContent sx={{ p: 3 }}>
                            <Typography variant="body2" sx={{ color: '#94A3B8', mb: 1, fontWeight: 500 }}>
                                Weekly Progress
                            </Typography>
                            <Typography variant="h3" sx={{ fontWeight: 800, color: '#A78BFA' }}>
                                {recs?.completion_percentage?.toFixed(0) || 0}%
                            </Typography>
                            <LinearProgress
                                variant="determinate" value={recs?.completion_percentage || 0}
                                sx={{
                                    mt: 2, height: 6, borderRadius: 3, bgcolor: '#334155',
                                    '& .MuiLinearProgress-bar': { bgcolor: '#A78BFA', borderRadius: 3 }
                                }}
                            />
                            <Button size="small" onClick={() => navigate('/recommendations')} sx={{ mt: 1 }}
                                endIcon={<ArrowForward />}>View Plan</Button>
                        </CardContent>
                    </Card>
                </Grid>

                {/* Recent Activities */}
                <Grid item xs={12} md={7}>
                    <Card>
                        <CardContent sx={{ p: 3 }}>
                            <Typography variant="h6" sx={{ mb: 2 }}>Recent Activities</Typography>
                            {activities.length > 0 ? (
                                <List dense>
                                    {activities.slice(0, 5).map((act) => (
                                        <ListItem key={act.id} sx={{ px: 0, borderBottom: '1px solid #334155' }}>
                                            <ListItemIcon sx={{ minWidth: 36 }}>
                                                {activityIcons[act.activity_type] || <Code sx={{ color: '#94A3B8' }} />}
                                            </ListItemIcon>
                                            <ListItemText
                                                primary={`${act.activity_type.replace('_', ' ')} - ${act.value?.platform || act.value?.activity || act.value?.test_name || ''}`}
                                                secondary={`${act.date} via ${act.source}`}
                                                primaryTypographyProps={{ fontSize: '0.85rem', textTransform: 'capitalize' }}
                                                secondaryTypographyProps={{ fontSize: '0.75rem', color: '#64748B' }}
                                            />
                                            {act.value?.difficulty && (
                                                <Chip label={act.value.difficulty} size="small"
                                                    sx={{
                                                        fontSize: '0.65rem', height: 20,
                                                        bgcolor: act.value.difficulty === 'hard' ? '#EF444420' : act.value.difficulty === 'medium' ? '#F59E0B20' : '#10B98120',
                                                        color: act.value.difficulty === 'hard' ? '#EF4444' : act.value.difficulty === 'medium' ? '#F59E0B' : '#10B981',
                                                    }}
                                                />
                                            )}
                                        </ListItem>
                                    ))}
                                </List>
                            ) : (
                                <Typography variant="body2" sx={{ color: '#64748B' }}>No recent activities. Start logging!</Typography>
                            )}
                        </CardContent>
                    </Card>
                </Grid>

                {/* Today's Tasks */}
                <Grid item xs={12} md={5}>
                    <Card>
                        <CardContent sx={{ p: 3 }}>
                            <Typography variant="h6" sx={{ mb: 2 }}>Today's Tasks</Typography>
                            {recs?.plan?.daily_goals ? (
                                <List dense>
                                    {recs.plan.daily_goals.filter(g => {
                                        const days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
                                        return g.day === days[new Date().getDay()];
                                    }).map((goal, i) => (
                                        <ListItem key={i} sx={{ px: 0, alignItems: 'flex-start' }}>
                                            <ListItemIcon sx={{ minWidth: 32, mt: 0.5 }}>
                                                <CheckCircle sx={{ color: '#334155', fontSize: 20 }} />
                                            </ListItemIcon>
                                            <ListItemText
                                                primary={goal.task}
                                                secondary={goal.resources?.join(', ') || ''}
                                                primaryTypographyProps={{ fontSize: '0.85rem' }}
                                                secondaryTypographyProps={{ fontSize: '0.75rem', color: '#64748B' }}
                                            />
                                        </ListItem>
                                    ))}
                                </List>
                            ) : (
                                <Typography variant="body2" sx={{ color: '#64748B' }}>
                                    No plan yet. Visit Recommendations to generate one!
                                </Typography>
                            )}
                            <Button variant="outlined" size="small" onClick={() => navigate('/recommendations')}
                                sx={{ mt: 1 }} endIcon={<ArrowForward />}>Full Plan</Button>
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>
        </Box>
    );
}
