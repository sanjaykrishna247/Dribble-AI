/** Dribble AI - Risk Management Page. */
import React, { useState, useEffect } from 'react';
import {
    Box, Card, CardContent, Typography, Grid, Chip, Button,
    List, ListItem, Skeleton, Divider, LinearProgress,
} from '@mui/material';
import {
    Warning, GpsFixed, Schedule, School, Favorite,
    CheckCircle, Shield, TrendingUp, TrendingDown, Tune,
} from '@mui/icons-material';
import { Slider, Checkbox, FormControlLabel } from '@mui/material';
import { useAuth } from '../contexts/AuthContext';
import api from '../api/client';
import {
    Radar, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer,
    BarChart, Bar, XAxis, YAxis, Tooltip, Legend
} from 'recharts';

const riskIcons = {
    goal_misalignment: <GpsFixed sx={{ fontSize: 22 }} />,
    timeline_risk: <Schedule sx={{ fontSize: 22 }} />,
    skill_gap_risk: <School sx={{ fontSize: 22 }} />,
    wellness_risk: <Favorite sx={{ fontSize: 22 }} />,
};
const severityColors = {
    low: '#10B981', medium: '#F59E0B', high: '#EF4444', critical: '#DC2626',
};
const riskLabels = {
    goal_misalignment: 'Goal Misalignment',
    timeline_risk: 'Timeline Risk',
    skill_gap_risk: 'Skill Gap',
    wellness_risk: 'Wellness Risk',
};

export default function RiskPage() {
    const { user } = useAuth();
    const [risks, setRisks] = useState([]);
    const [history, setHistory] = useState([]);
    const [loading, setLoading] = useState(true);
    const [simulating, setSimulating] = useState(false);
    const [simResult, setSimResult] = useState(null);
    const [simValues, setSimValues] = useState({ coding_velocity: 3, consistency_score: 80 });
    const [benchmark, setBenchmark] = useState(null);
    const [readiness, setReadiness] = useState(null);

    useEffect(() => {
        if (!user) return;
        const fetchRiskData = async () => {
            try {
                const [r, h, b, rd] = await Promise.all([
                    api.get(`/api/risk/${user.id}`),
                    api.get(`/api/risk/${user.id}/history`),
                    api.get(`/api/risk/${user.id}/benchmark`),
                    api.get(`/api/risk/${user.id}/readiness?company=Google`),
                ]);
                console.log("Risk Data fetched:", { risks: r.data, benchmark: b.data, readiness: rd.data });
                setRisks(r.data);
                setHistory(h.data);
                setBenchmark(b.data);
                setReadiness(rd.data);
            } catch (err) {
                console.error("Failed to fetch risk intelligence:", err);
            } finally {
                setLoading(false);
            }
        };
        fetchRiskData();
    }, [user]);

    const acknowledge = (ids) => {
        api.post(`/api/risk/${user.id}/acknowledge`, { risk_ids: ids }).then(() => {
            setRisks(prev => prev.map(r => ids.includes(r.id) ? { ...r, acknowledged: true } : r));
        });
    };

    const handleSimulate = async (values) => {
        setSimulating(true);
        try {
            const res = await api.post(`/api/risk/${user.id}/simulate`, values);
            setSimResult(res.data);
        } catch (e) {
            console.error("Simulation failed", e);
        }
        setSimulating(false);
    };

    const toggleTask = (riskId, taskIndex, completed) => {
        api.post(`/api/risk/${user.id}/resolve-task`, { risk_id: riskId, task_index: taskIndex, completed })
            .then(res => {
                setRisks(prev => prev.map(r => {
                    if (r.id === riskId) {
                        const newTasks = [...r.resolution_tasks];
                        newTasks[taskIndex].completed = completed;
                        return { ...r, resolution_tasks: newTasks, resolved: res.data.risk_resolved };
                    }
                    return r;
                }));
            });
    };

    const activeRisks = (risks || []).filter(r => !r.resolved);

    const maxSeverity = activeRisks.reduce((max, r) => {
        const order = { low: 1, medium: 2, high: 3, critical: 4 };
        const rSev = (r.severity || 'low').toLowerCase();
        const maxSev = (max || 'low').toLowerCase();
        return (order[rSev] || 1) > (order[maxSev] || 1) ? rSev : maxSev;
    }, 'low');

    const riskScore = activeRisks.length === 0 ? 0 :
        Math.min(100, ({ low: 30, medium: 50, high: 75, critical: 95 }[maxSeverity] || 30) + (activeRisks.length * 2));

    const futureRiskAlert = simResult && simResult.delta < -5 ?
        "WARNING: Effort drift detected. Continued decline will increase critical risks." :
        simResult && simResult.delta > 5 ?
            "EXCELLENT: Current effort trajectory significantly reduces future risk." : null;

    if (loading) {
        return (
            <Box className="fade-in">
                <Typography variant="h4" sx={{ mb: 3, fontWeight: 700 }}>Risk Management</Typography>
                <Grid container spacing={3}>
                    {[1, 2].map(i => <Grid item xs={12} md={6} key={i}><Skeleton variant="rounded" height={200} sx={{ bgcolor: '#1E293B' }} /></Grid>)}
                </Grid>
            </Box>
        );
    }

    return (
        <Box className="fade-in">
            <Typography variant="h4" sx={{ mb: 0.5, fontWeight: 700 }}>Risk Management</Typography>
            <Typography variant="body2" sx={{ color: '#94A3B8', mb: 3 }}>Identify and mitigate career preparation risks</Typography>

            <Grid container spacing={3}>
                {/* What-If Simulator */}
                {/* Pending Risks (High Priority) */}
                <Grid item xs={12} md={8}>
                    <Card sx={{ height: '100%', border: risks.some(r => !r.acknowledged) ? '2px solid #3B82F6' : '1px solid #1E293B' }}>
                        <CardContent sx={{ p: 3 }}>
                            <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
                                <Typography variant="h6">Pending Risks</Typography>
                                {risks.filter(r => !r.acknowledged).length > 0 && (
                                    <Button
                                        variant="contained"
                                        size="small"
                                        startIcon={<Shield />}
                                        onClick={() => acknowledge(risks.filter(r => !r.acknowledged).map(r => r.id))}
                                        sx={{ bgcolor: '#3B82F6', '&:hover': { bgcolor: '#2563EB' } }}
                                    >
                                        Acknowledge All ({risks.filter(r => !r.acknowledged).length})
                                    </Button>
                                )}
                            </Box>
                            <Divider sx={{ mb: 2, borderColor: '#1E293B' }} />

                            {activeRisks.length > 0 ? activeRisks.map(risk => (
                                <Box key={risk.id} sx={{
                                    mb: 2, p: 2, borderRadius: 2, bgcolor: '#0F172A',
                                    border: `1px solid ${severityColors[risk.severity]}20`,
                                    borderLeft: `4px solid ${severityColors[risk.severity]}`,
                                }}>
                                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                            <Box sx={{ color: severityColors[risk.severity] }}>{riskIcons[risk.risk_type]}</Box>
                                            <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>{riskLabels[risk.risk_type] || risk.risk_type}</Typography>
                                        </Box>
                                        {!risk.acknowledged && <Chip label="NEW" size="small" color="primary" sx={{ height: 20, fontSize: '0.6rem' }} />}
                                    </Box>
                                    <Typography variant="body2" sx={{ color: '#CBD5E1', mb: 1 }}>{risk.description}</Typography>

                                    <Box sx={{ display: 'flex', justifyContent: 'flex-end' }}>
                                        {!risk.acknowledged && (
                                            <Button size="small" onClick={() => acknowledge([risk.id])} sx={{ color: '#3B82F6' }}>
                                                Acknowledge
                                            </Button>
                                        )}
                                    </Box>
                                </Box>
                            )) : (
                                <Box sx={{ textAlign: 'center', py: 6 }}>
                                    <CheckCircle sx={{ fontSize: 48, color: '#10B981', mb: 1 }} />
                                    <Typography variant="h6" sx={{ color: '#10B981' }}>All Clear!</Typography>
                                    <Typography variant="body2" sx={{ color: '#94A3B8' }}>No active risks pending. You are good to go! 🎉</Typography>
                                </Box>
                            )}
                        </CardContent>
                    </Card>
                </Grid>

                <Grid item xs={12} md={4}>
                    <Card sx={{ bgcolor: '#1E293B', border: '1px solid #334155' }}>
                        <CardContent sx={{ p: 3 }}>
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 2 }}>
                                <Tune sx={{ color: '#3B82F6' }} />
                                <Typography variant="h6">What-If Simulator</Typography>
                            </Box>
                            <Typography variant="caption" sx={{ color: '#94A3B8', mb: 3, display: 'block' }}>
                                Predict how changing your effort impacts your placement odds.
                            </Typography>

                            <Box sx={{ mb: 3 }}>
                                <Typography variant="body2" gutterBottom>Coding Intensity (probs/day)</Typography>
                                <Slider
                                    value={simValues.coding_velocity}
                                    min={0} max={10} step={1}
                                    onChange={(_, v) => {
                                        const newValues = { ...simValues, coding_velocity: v };
                                        setSimValues(newValues);
                                        handleSimulate(newValues);
                                    }}
                                    sx={{ color: '#3B82F6' }}
                                />
                            </Box>

                            <Box sx={{ mb: 4 }}>
                                <Typography variant="body2" gutterBottom>Preparation Consistency (%)</Typography>
                                <Slider
                                    value={simValues.consistency_score}
                                    min={20} max={100} step={5}
                                    onChange={(_, v) => {
                                        const newValues = { ...simValues, consistency_score: v };
                                        setSimValues(newValues);
                                        handleSimulate(newValues);
                                    }}
                                    sx={{ color: '#10B981' }}
                                />
                            </Box>

                            {simResult && (
                                <Box sx={{
                                    p: 2, borderRadius: 2, bgcolor: '#0F172A', textAlign: 'center',
                                    border: '1px solid #334155', animation: 'fadeIn 0.5s ease'
                                }}>
                                    <Typography variant="caption" sx={{ color: '#64748B' }}>PROJECTED PROBABILITY</Typography>
                                    <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 1, my: 1 }}>
                                        <Typography variant="h4" sx={{ fontWeight: 800, color: '#F1F5F9' }}>
                                            {simResult.projected_probability}%
                                        </Typography>
                                        <Typography variant="body2" sx={{
                                            color: simResult.delta >= 0 ? '#10B981' : '#EF4444',
                                            display: 'flex', alignItems: 'center'
                                        }}>
                                            {simResult.delta >= 0 ? <TrendingUp sx={{ fontSize: 16 }} /> : <TrendingDown sx={{ fontSize: 16 }} />}
                                            {Math.abs(simResult.delta)}%
                                        </Typography>
                                    </Box>
                                </Box>
                            )}
                        </CardContent>
                    </Card>

                    <Card sx={{
                        mt: 3,
                        background: activeRisks.length > 0
                            ? `linear-gradient(135deg, ${severityColors[maxSeverity]}10, ${severityColors[maxSeverity]}05)`
                            : 'linear-gradient(135deg, rgba(16,185,129,0.08), rgba(16,185,129,0.02))',
                    }}>
                        <CardContent sx={{ p: 3, textAlign: 'center' }}>
                            <Shield sx={{ fontSize: 48, color: activeRisks.length > 0 ? severityColors[maxSeverity] : '#10B981', mb: 1 }} />
                            <Typography variant="h6" sx={{ mb: 1 }}>Overall Risk Level</Typography>
                            <Chip
                                label={activeRisks.length > 0 ? maxSeverity.toUpperCase() : 'LOW'}
                                sx={{
                                    fontWeight: 700, fontSize: '0.9rem', px: 2,
                                    bgcolor: (activeRisks.length > 0 ? severityColors[maxSeverity] : '#10B981') + '20',
                                    color: activeRisks.length > 0 ? severityColors[maxSeverity] : '#10B981',
                                }}
                            />
                            <Box sx={{ mt: 2 }}>
                                <Typography variant="body2" sx={{ color: '#94A3B8', mb: 0.5 }}>Risk Score</Typography>
                                <Typography variant="h3" sx={{ fontWeight: 800, color: activeRisks.length > 0 ? severityColors[maxSeverity] : '#10B981' }}>
                                    {riskScore}
                                </Typography>
                            </Box>
                            <LinearProgress variant="determinate" value={riskScore}
                                sx={{
                                    mt: 2, height: 8, borderRadius: 4, bgcolor: '#334155',
                                    '& .MuiLinearProgress-bar': { bgcolor: activeRisks.length > 0 ? severityColors[maxSeverity] : '#10B981', borderRadius: 4 }
                                }} />
                        </CardContent>
                    </Card>

                    {/* Future Risk Insight */}
                    <Card sx={{ mt: 3, border: '1px dashed #334155', bgcolor: 'transparent' }}>
                        <CardContent sx={{ p: 2 }}>
                            <Typography variant="caption" sx={{ color: '#3B82F6', fontWeight: 700, display: 'block', mb: 1 }}>
                                🔮 RISK INTELLIGENCE HIGHLIGHTS
                            </Typography>
                            {futureRiskAlert ? (
                                <Typography variant="body2" sx={{ color: '#E2E8F0', fontStyle: 'italic', fontSize: '0.8rem' }}>
                                    {futureRiskAlert}
                                </Typography>
                            ) : (
                                <Typography variant="body2" sx={{ color: '#64748B', fontSize: '0.8rem' }}>
                                    Simulation required. Adjust the sliders above to project future risks.
                                </Typography>
                            )}
                            <Box sx={{ mt: 2, pt: 2, borderTop: '1px solid #1E293B' }}>
                                <Typography variant="caption" sx={{ color: '#94A3B8' }}>
                                    <b>Pending Resolutions:</b> {activeRisks.length} active threats identified.
                                </Typography>
                            </Box>
                        </CardContent>
                    </Card>
                </Grid>

                {/* Elite Intelligence Section */}
                <Grid item xs={12} md={6}>
                    <Card sx={{ height: '100%' }}>
                        <CardContent sx={{ p: 3 }}>
                            <Typography variant="h6" gutterBottom>Success Mirror (Peer Benchmark)</Typography>
                            <Typography variant="caption" sx={{ color: '#94A3B8', display: 'block', mb: 3 }}>
                                How you stack up against candidates who secured top-tier offers.
                            </Typography>

                            {benchmark ? (
                                <Box sx={{ height: 250, width: '100%', mt: 2 }}>
                                    <ResponsiveContainer width="100%" height="100%">
                                        <BarChart data={[
                                            { name: 'You', score: riskScore },
                                            { name: 'Elite', score: benchmark.avg_risk_score }
                                        ]}>
                                            <XAxis dataKey="name" stroke="#64748B" fontSize={12} />
                                            <YAxis axisLine={false} tick={false} />
                                            <Tooltip cursor={{ fill: '#1E293B' }} contentStyle={{ bgcolor: '#0F172A', border: '1px solid #1E293B' }} />
                                            <Bar dataKey="score" fill="#3B82F6" radius={[4, 4, 0, 0]} />
                                        </BarChart>
                                    </ResponsiveContainer>
                                </Box>
                            ) : (
                                <Skeleton variant="rectangular" height={250} sx={{ bgcolor: '#0F172A', borderRadius: 2 }} />
                            )}
                            <Box sx={{ mt: 2, p: 2, bgcolor: '#0F172A', borderRadius: 2, border: '1px solid #1E293B' }}>
                                <Typography variant="body2" sx={{ color: '#F1F5F9', fontWeight: 600 }}>
                                    {benchmark?.comparison.status === 'Competitive' ? '🌟 ON TRACK' : '⚠️ BEHIND PEERS'}
                                </Typography>
                                <Typography variant="caption" sx={{ color: '#94A3B8' }}>
                                    You are {Math.abs(benchmark?.comparison.risk_gap || 0)} points {benchmark?.comparison.risk_gap > 0 ? 'above' : 'below'} the safety benchmark.
                                </Typography>
                            </Box>
                        </CardContent>
                    </Card>
                </Grid>

                <Grid item xs={12} md={6}>
                    <Card sx={{ height: '100%' }}>
                        <CardContent sx={{ p: 3 }}>
                            <Typography variant="h6" gutterBottom>Readiness Radar: {readiness?.company}</Typography>
                            <Typography variant="caption" sx={{ color: '#94A3B8', display: 'block', mb: 2 }}>
                                Mapping your risk profile against {readiness?.company}'s standards.
                            </Typography>

                            {readiness ? (
                                <Box sx={{ height: 280, width: '100%' }}>
                                    <ResponsiveContainer width="100%" height="100%">
                                        <RadarChart cx="50%" cy="50%" outerRadius="70%" data={readiness.radar_data}>
                                            <PolarGrid stroke="#334155" />
                                            <PolarAngleAxis dataKey="subject" tick={{ fill: '#94A3B8', fontSize: 10 }} />
                                            <Radar name="You" dataKey="user" stroke="#3B82F6" fill="#3B82F6" fillOpacity={0.6} />
                                            <Radar name="Tier-1 Avg" dataKey="target" stroke="#10B981" fill="#10B981" fillOpacity={0.1} />
                                            <Tooltip contentStyle={{ bgcolor: '#0F172A', border: '1px solid #1E293B' }} />
                                        </RadarChart>
                                    </ResponsiveContainer>
                                </Box>
                            ) : (
                                <Skeleton variant="rectangular" height={280} sx={{ bgcolor: '#0F172A', borderRadius: 2 }} />
                            )}
                        </CardContent>
                    </Card>
                </Grid>

                {/* Risk Heatmap (Grid View) */}
                <Grid item xs={12}>
                    <Card sx={{ bgcolor: '#0F172A', border: '1px solid #1E293B' }}>
                        <CardContent sx={{ p: 3 }}>
                            <Typography variant="h6" sx={{ mb: 1 }}>Preparation Risk Heatmap</Typography>
                            <Typography variant="caption" sx={{ color: '#64748B', mb: 3, display: 'block' }}>
                                Historical view of your preparation criticality (Last 90 days)
                            </Typography>

                            <Box sx={{
                                display: 'grid', gridTemplateColumns: 'repeat(auto-fill, 12px)', gap: '4px',
                                overflowX: 'auto', pb: 1
                            }}>
                                {Array.from({ length: 90 }).map((_, i) => {
                                    const d = new Date();
                                    d.setDate(d.getDate() - (89 - i));
                                    const dateStr = d.toLocaleDateString('en-CA'); // YYYY-MM-DD

                                    // Check history for risks on this date
                                    const risksOnDate = history.filter(h => {
                                        if (!h.created_at) return false;
                                        const hDate = h.created_at.slice(0, 10);
                                        return hDate === dateStr;
                                    });
                                    const maxSev = risksOnDate.reduce((max, r) => {
                                        const order = { low: 1, medium: 2, high: 3, critical: 4 };
                                        return order[r.severity] > order[max] ? r.severity : max;
                                    }, null);

                                    // Colour Palette for a "Mix"
                                    const safeColours = ['#065F46', '#059669', '#10B981', '#34D399'];
                                    const blockColor = maxSev ? severityColors[maxSev] : safeColours[i % 4];
                                    const opacity = maxSev ? 1 : 0.3 + (i % 3) * 0.2;

                                    return (
                                        <Box
                                            key={i}
                                            title={dateStr + (maxSev ? `: ${maxSev.toUpperCase()} RISK` : ': HEALTHY')}
                                            sx={{
                                                width: 12, height: 12, borderRadius: '2px',
                                                bgcolor: blockColor,
                                                opacity: opacity,
                                                '&:hover': { transform: 'scale(1.2)', zIndex: 1, cursor: 'pointer', opacity: 1 },
                                                transition: 'all 0.1s'
                                            }}
                                        />
                                    );
                                })}
                            </Box>
                            <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 2, mt: 2, overflowX: 'auto' }}>
                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                                    <Box sx={{ width: 10, height: 10, borderRadius: '2px', bgcolor: '#10B98160' }} />
                                    <Typography variant="caption" sx={{ color: '#10B981' }}>Healthy</Typography>
                                </Box>
                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                                    <Box sx={{ width: 10, height: 10, borderRadius: '2px', bgcolor: severityColors.low }} />
                                    <Typography variant="caption" sx={{ color: '#64748B' }}>Low</Typography>
                                </Box>
                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                                    <Box sx={{ width: 10, height: 10, borderRadius: '2px', bgcolor: severityColors.medium }} />
                                    <Typography variant="caption" sx={{ color: '#64748B' }}>Med</Typography>
                                </Box>
                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                                    <Box sx={{ width: 10, height: 10, borderRadius: '2px', bgcolor: severityColors.high }} />
                                    <Typography variant="caption" sx={{ color: '#64748B' }}>High</Typography>
                                </Box>
                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                                    <Box sx={{ width: 10, height: 10, borderRadius: '2px', bgcolor: severityColors.critical }} />
                                    <Typography variant="caption" sx={{ color: '#64748B' }}>Critical</Typography>
                                </Box>
                            </Box>
                        </CardContent>
                    </Card>
                </Grid>

                {history.filter(r => r.resolved).length > 0 && (
                    <Grid item xs={12}>
                        <Card>
                            <CardContent sx={{ p: 3 }}>
                                <Typography variant="h6" sx={{ mb: 2 }}>Risk History</Typography>
                                {history.filter(r => r.resolved).slice(0, 5).map(risk => (
                                    <Box key={risk.id} sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 1, p: 1.5, bgcolor: '#0F172A', borderRadius: 2 }}>
                                        <CheckCircle sx={{ color: '#10B981', fontSize: 18 }} />
                                        <Typography variant="body2" sx={{ flex: 1 }}>{riskLabels[risk.risk_type]}: {risk.description.slice(0, 60)}...</Typography>
                                        <Typography variant="caption" sx={{ color: '#64748B' }}>{risk.created_at?.split('T')[0]}</Typography>
                                        <Chip label="Resolved" size="small" sx={{ bgcolor: '#10B98120', color: '#10B981', height: 20, fontSize: '0.65rem' }} />
                                    </Box>
                                ))}
                            </CardContent>
                        </Card>
                    </Grid>
                )}
            </Grid>
        </Box>
    );
}
