/** Dribble AI - Recommendations Page. */
import React, { useState, useEffect } from 'react';
import {
    Box, Card, CardContent, Typography, Grid, Checkbox, LinearProgress,
    List, ListItem, ListItemIcon, ListItemText, Chip, Skeleton, Button, Divider,
} from '@mui/material';
import { CheckCircle, RadioButtonUnchecked, EmojiEvents, ArrowForward } from '@mui/icons-material';
import { useAuth } from '../contexts/AuthContext';
import api from '../api/client';

const focusColors = {
    coding: '#3B82F6', aptitude: '#A78BFA', soft_skills: '#10B981',
    'coding+theory': '#60A5FA', 'project+coding': '#F59E0B', review: '#64748B',
};

export default function RecommendationsPage() {
    const { user } = useAuth();
    const [recs, setRecs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [completed, setCompleted] = useState(new Set());

    useEffect(() => {
        if (!user) return;
        api.get(`/api/recommendations/${user.id}`).then(res => {
            setRecs(res.data);
            const active = res.data[0];
            if (active?.plan?.completed_tasks) setCompleted(new Set(active.plan.completed_tasks));
            setLoading(false);
        }).catch(() => setLoading(false));
    }, [user]);

    const toggleTask = (taskId) => {
        const next = new Set(completed);
        if (next.has(taskId)) next.delete(taskId); else next.add(taskId);
        setCompleted(next);
        const active = recs[0];
        if (active) {
            const total = active.plan?.daily_goals?.length || 7;
            const pct = (next.size / total) * 100;
            api.post(`/api/recommendations/${user.id}/feedback`, {
                recommendation_id: active.id, completed_tasks: [...next], completion_percentage: pct,
            });
        }
    };

    const active = recs[0];

    if (loading) {
        return (
            <Box className="fade-in">
                <Typography variant="h4" sx={{ mb: 3, fontWeight: 700 }}>Recommendations</Typography>
                <Skeleton variant="rounded" height={300} sx={{ bgcolor: '#1E293B' }} />
            </Box>
        );
    }

    return (
        <Box className="fade-in">
            <Typography variant="h4" sx={{ mb: 0.5, fontWeight: 700 }}>Weekly Recommendations</Typography>
            <Typography variant="body2" sx={{ color: '#94A3B8', mb: 3 }}>Your personalized action plan</Typography>

            {active ? (
                <Grid container spacing={3}>
                    {/* Progress */}
                    <Grid item xs={12}>
                        <Card sx={{ background: 'linear-gradient(135deg, rgba(167,139,250,0.08), rgba(59,130,246,0.05))' }}>
                            <CardContent sx={{ p: 3 }}>
                                <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                                    <Typography variant="h6">Week of {active.week_start_date}</Typography>
                                    <Chip icon={<EmojiEvents />} label={`${completed.size}/${active.plan?.daily_goals?.length || 7} tasks`}
                                        color="secondary" size="small" />
                                </Box>
                                <LinearProgress variant="determinate"
                                    value={(completed.size / (active.plan?.daily_goals?.length || 7)) * 100}
                                    sx={{ height: 8, borderRadius: 4, bgcolor: '#334155', '& .MuiLinearProgress-bar': { bgcolor: '#A78BFA', borderRadius: 4 } }}
                                />
                                <Typography variant="body2" sx={{ color: '#94A3B8', mt: 1 }}>
                                    🎯 Target: {active.plan?.weekly_target || 'Complete all daily tasks'}
                                </Typography>
                            </CardContent>
                        </Card>
                    </Grid>

                    {/* Priority Topics */}
                    <Grid item xs={12} md={4}>
                        <Card sx={{ height: '100%' }}>
                            <CardContent sx={{ p: 3 }}>
                                <Typography variant="h6" sx={{ mb: 2 }}>Priority Topics</Typography>
                                {active.plan?.priority_topics?.map((topic, i) => (
                                    <Box key={topic} sx={{ display: 'flex', alignItems: 'center', gap: 1.5, mb: 1.5 }}>
                                        <Box sx={{
                                            width: 28, height: 28, borderRadius: '50%', bgcolor: '#3B82F620', color: '#3B82F6',
                                            display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.8rem', fontWeight: 700
                                        }}>
                                            {i + 1}
                                        </Box>
                                        <Typography variant="body2" sx={{ fontWeight: 500 }}>{topic}</Typography>
                                    </Box>
                                ))}
                                {active.plan?.rationale?.length > 0 && (
                                    <Box sx={{ mt: 2, p: 1.5, bgcolor: '#0F172A', borderRadius: 2 }}>
                                        <Typography variant="caption" sx={{ color: '#64748B', fontWeight: 600 }}>WHY THESE?</Typography>
                                        {active.plan.rationale.map((r, i) => (
                                            <Typography key={i} variant="caption" sx={{ display: 'block', color: '#94A3B8', mt: 0.5 }}>• {r}</Typography>
                                        ))}
                                    </Box>
                                )}
                            </CardContent>
                        </Card>
                    </Grid>

                    {/* Daily Goals */}
                    <Grid item xs={12} md={8}>
                        <Card>
                            <CardContent sx={{ p: 3 }}>
                                <Typography variant="h6" sx={{ mb: 2 }}>Daily Plan</Typography>
                                <List>
                                    {active.plan?.daily_goals?.map((goal, i) => {
                                        const taskId = `task-${i}`;
                                        const isDone = completed.has(taskId);
                                        const isToday = goal.day === ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'][new Date().getDay()];
                                        return (
                                            <ListItem key={i} sx={{
                                                mb: 1, borderRadius: 2, px: 2,
                                                bgcolor: isToday ? 'rgba(59,130,246,0.08)' : 'transparent',
                                                border: isToday ? '1px solid rgba(59,130,246,0.2)' : '1px solid transparent',
                                                opacity: isDone ? 0.6 : 1,
                                            }}>
                                                <ListItemIcon sx={{ minWidth: 36 }}>
                                                    <Checkbox
                                                        checked={isDone} onChange={() => toggleTask(taskId)} size="small"
                                                        icon={<RadioButtonUnchecked />} checkedIcon={<CheckCircle sx={{ color: '#10B981' }} />}
                                                    />
                                                </ListItemIcon>
                                                <ListItemText
                                                    primary={
                                                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                                            <Chip label={goal.day} size="small" sx={{
                                                                fontSize: '0.65rem', height: 20, fontWeight: 600,
                                                                bgcolor: isToday ? '#3B82F620' : '#1E293B', color: isToday ? '#3B82F6' : '#94A3B8',
                                                            }} />
                                                            <Typography variant="body2" sx={{ textDecoration: isDone ? 'line-through' : 'none' }}>
                                                                {goal.task}
                                                            </Typography>
                                                        </Box>
                                                    }
                                                    secondary={goal.resources?.length ? `📚 ${goal.resources.join(', ')}` : ''}
                                                    secondaryTypographyProps={{ fontSize: '0.72rem', color: '#64748B', mt: 0.3 }}
                                                />
                                                <Chip label={goal.focus} size="small" sx={{
                                                    fontSize: '0.6rem', height: 18,
                                                    bgcolor: (focusColors[goal.focus] || '#64748B') + '20',
                                                    color: focusColors[goal.focus] || '#64748B',
                                                }} />
                                            </ListItem>
                                        );
                                    })}
                                </List>
                            </CardContent>
                        </Card>
                    </Grid>

                    {/* Past Weeks */}
                    {recs.length > 1 && (
                        <Grid item xs={12}>
                            <Card>
                                <CardContent sx={{ p: 3 }}>
                                    <Typography variant="h6" sx={{ mb: 2 }}>Past Weeks</Typography>
                                    {recs.slice(1).map(rec => (
                                        <Box key={rec.id} sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 1.5, p: 1.5, bgcolor: '#0F172A', borderRadius: 2 }}>
                                            <Typography variant="body2" sx={{ minWidth: 100 }}>{rec.week_start_date}</Typography>
                                            <LinearProgress variant="determinate" value={rec.completion_percentage} sx={{ flex: 1, height: 6, borderRadius: 3, bgcolor: '#334155' }} />
                                            <Typography variant="caption" sx={{ color: '#94A3B8', minWidth: 40 }}>{rec.completion_percentage?.toFixed(0)}%</Typography>
                                            <Chip label={rec.status} size="small" sx={{ fontSize: '0.65rem', height: 20 }} />
                                        </Box>
                                    ))}
                                </CardContent>
                            </Card>
                        </Grid>
                    )}
                </Grid>
            ) : (
                <Card><CardContent sx={{ p: 4, textAlign: 'center' }}>
                    <Typography variant="h6" sx={{ mb: 1 }}>No recommendations yet</Typography>
                    <Typography variant="body2" sx={{ color: '#94A3B8' }}>Recommendations are generated weekly based on your activity and goals.</Typography>
                </CardContent></Card>
            )}
        </Box>
    );
}
