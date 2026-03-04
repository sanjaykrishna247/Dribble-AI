/** Dribble AI - Analytics Page with Chart.js visualizations. */
import React, { useState, useEffect } from 'react';
import { Box, Card, CardContent, Typography, Grid, ToggleButtonGroup, ToggleButton, Skeleton } from '@mui/material';
import { Line, Bar } from 'react-chartjs-2';
import {
    Chart as ChartJS, CategoryScale, LinearScale, PointElement,
    LineElement, BarElement, Title, Tooltip, Legend, Filler,
} from 'chart.js';
import { useAuth } from '../contexts/AuthContext';
import api from '../api/client';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, BarElement, Title, Tooltip, Legend, Filler);

export default function AnalyticsPage() {
    const { user } = useAuth();
    const [driftHistory, setDriftHistory] = useState([]);
    const [activities, setActivities] = useState([]);
    const [days, setDays] = useState(90);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        if (!user) return;
        setLoading(true);
        Promise.allSettled([
            api.get(`/api/drift/${user.id}/history?days=${days}`),
            api.get(`/api/activity/${user.id}?days=${days}&limit=500`),
        ]).then(([d, a]) => {
            if (d.status === 'fulfilled') setDriftHistory(d.value.data);
            if (a.status === 'fulfilled') setActivities(a.value.data);
            setLoading(false);
        });
    }, [user, days]);

    // Drift trend chart data
    const driftChartData = {
        labels: driftHistory.map(d => d.date),
        datasets: [{
            label: 'Drift Score',
            data: driftHistory.map(d => d.drift_score),
            borderColor: '#3B82F6',
            backgroundColor: 'rgba(59,130,246,0.1)',
            fill: true,
            tension: 0.4,
            pointRadius: 1,
            pointHoverRadius: 5,
        }],
    };

    const driftChartOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: { display: false },
            tooltip: {
                backgroundColor: '#1E293B',
                borderColor: '#334155',
                borderWidth: 1,
                titleColor: '#F1F5F9',
                bodyColor: '#94A3B8',
                callbacks: {
                    label: (ctx) => `Drift: ${ctx.parsed.y.toFixed(1)}%`,
                },
            },
        },
        scales: {
            x: { grid: { color: '#1E293B' }, ticks: { color: '#64748B', maxTicksLimit: 10 } },
            y: {
                min: 0, max: 100,
                grid: { color: '#1E293B' },
                ticks: { color: '#64748B' },
            },
        },
    };

    // Activity breakdown by type per week
    const getWeeklyBreakdown = () => {
        const weeks = {};
        activities.forEach(a => {
            const d = new Date(a.date);
            const weekStart = new Date(d);
            weekStart.setDate(d.getDate() - d.getDay());
            const key = weekStart.toISOString().split('T')[0];
            if (!weeks[key]) weeks[key] = { coding: 0, aptitude: 0, soft_skill: 0, industry_exposure: 0 };
            if (weeks[key][a.activity_type] !== undefined) weeks[key][a.activity_type]++;
        });
        const sorted = Object.entries(weeks).sort((a, b) => a[0].localeCompare(b[0]));
        return {
            labels: sorted.map(([k]) => k),
            datasets: [
                { label: 'Coding', data: sorted.map(([, v]) => v.coding), backgroundColor: '#3B82F6' },
                { label: 'Aptitude', data: sorted.map(([, v]) => v.aptitude), backgroundColor: '#A78BFA' },
                { label: 'Soft Skills', data: sorted.map(([, v]) => v.soft_skill), backgroundColor: '#10B981' },
                { label: 'Industry', data: sorted.map(([, v]) => v.industry_exposure), backgroundColor: '#F59E0B' },
            ],
        };
    };

    const barOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: { labels: { color: '#94A3B8', usePointStyle: true, pointStyle: 'circle' } },
            tooltip: { backgroundColor: '#1E293B', borderColor: '#334155', borderWidth: 1 },
        },
        scales: {
            x: { stacked: true, grid: { display: false }, ticks: { color: '#64748B', maxTicksLimit: 8 } },
            y: { stacked: true, grid: { color: '#1E293B' }, ticks: { color: '#64748B' } },
        },
    };

    if (loading) {
        return (
            <Box className="fade-in">
                <Typography variant="h4" sx={{ mb: 3, fontWeight: 700 }}>Analytics</Typography>
                <Skeleton variant="rounded" height={400} sx={{ bgcolor: '#1E293B', mb: 3 }} />
            </Box>
        );
    }

    return (
        <Box className="fade-in">
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
                <Box>
                    <Typography variant="h4" sx={{ fontWeight: 700 }}>Analytics</Typography>
                    <Typography variant="body2" sx={{ color: '#94A3B8' }}>Track your progress over time</Typography>
                </Box>
                <ToggleButtonGroup value={days} exclusive onChange={(_, v) => v && setDays(v)} size="small"
                    sx={{ '& .MuiToggleButton-root': { color: '#94A3B8', borderColor: '#334155', '&.Mui-selected': { bgcolor: '#3B82F620', color: '#3B82F6' } } }}>
                    <ToggleButton value={30}>30D</ToggleButton>
                    <ToggleButton value={60}>60D</ToggleButton>
                    <ToggleButton value={90}>90D</ToggleButton>
                </ToggleButtonGroup>
            </Box>

            <Grid container spacing={3}>
                {/* Drift Trend Chart */}
                <Grid item xs={12}>
                    <Card>
                        <CardContent sx={{ p: 3 }}>
                            <Typography variant="h6" sx={{ mb: 2 }}>Drift Score Trend</Typography>
                            <Box sx={{ height: 350, position: 'relative' }}>
                                {/* Zone indicators */}
                                <Box sx={{ position: 'absolute', top: 0, left: 60, right: 0, bottom: 30, zIndex: 0, pointerEvents: 'none' }}>
                                    <Box sx={{ position: 'absolute', bottom: '50%', top: 0, left: 0, right: 0, bgcolor: 'rgba(239,68,68,0.05)', borderBottom: '1px dashed rgba(239,68,68,0.3)' }} />
                                    <Box sx={{ position: 'absolute', bottom: '30%', top: '50%', left: 0, right: 0, bgcolor: 'rgba(245,158,11,0.05)', borderBottom: '1px dashed rgba(245,158,11,0.3)' }} />
                                </Box>
                                <Line data={driftChartData} options={driftChartOptions} />
                            </Box>
                            <Box sx={{ display: 'flex', gap: 3, mt: 1, justifyContent: 'center' }}>
                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                                    <Box sx={{ width: 10, height: 10, borderRadius: '50%', bgcolor: '#10B981' }} />
                                    <Typography variant="caption" sx={{ color: '#94A3B8' }}>Green (0-30%)</Typography>
                                </Box>
                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                                    <Box sx={{ width: 10, height: 10, borderRadius: '50%', bgcolor: '#F59E0B' }} />
                                    <Typography variant="caption" sx={{ color: '#94A3B8' }}>Yellow (30-50%)</Typography>
                                </Box>
                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                                    <Box sx={{ width: 10, height: 10, borderRadius: '50%', bgcolor: '#EF4444' }} />
                                    <Typography variant="caption" sx={{ color: '#94A3B8' }}>Red (50%+)</Typography>
                                </Box>
                            </Box>
                        </CardContent>
                    </Card>
                </Grid>

                {/* Activity Breakdown */}
                <Grid item xs={12}>
                    <Card>
                        <CardContent sx={{ p: 3 }}>
                            <Typography variant="h6" sx={{ mb: 2 }}>Activity Breakdown by Week</Typography>
                            <Box sx={{ height: 300 }}>
                                <Bar data={getWeeklyBreakdown()} options={barOptions} />
                            </Box>
                        </CardContent>
                    </Card>
                </Grid>

                {/* Stats Summary */}
                <Grid item xs={12}>
                    <Grid container spacing={2}>
                        {[
                            { label: 'Total Activities', value: activities.length, color: '#3B82F6' },
                            { label: 'Coding Problems', value: activities.filter(a => a.activity_type === 'coding').length, color: '#60A5FA' },
                            { label: 'Aptitude Tests', value: activities.filter(a => a.activity_type === 'aptitude').length, color: '#A78BFA' },
                            { label: 'Active Days', value: new Set(activities.map(a => a.date)).size, color: '#10B981' },
                        ].map(stat => (
                            <Grid item xs={6} md={3} key={stat.label}>
                                <Card sx={{ textAlign: 'center' }}>
                                    <CardContent>
                                        <Typography variant="h4" sx={{ fontWeight: 800, color: stat.color }}>{stat.value}</Typography>
                                        <Typography variant="body2" sx={{ color: '#94A3B8', mt: 0.5 }}>{stat.label}</Typography>
                                    </CardContent>
                                </Card>
                            </Grid>
                        ))}
                    </Grid>
                </Grid>
            </Grid>
        </Box>
    );
}
