/** Dribble AI - Profile / Settings Page. */
import React, { useState, useEffect } from 'react';
import {
    Box, Card, CardContent, Typography, Grid, TextField, Button,
    Chip, Avatar, Divider, Alert, Select, MenuItem, FormControl,
    InputLabel, CircularProgress,
} from '@mui/material';
import { Save, Person, Add, Close } from '@mui/icons-material';
import { useAuth } from '../contexts/AuthContext';
import api from '../api/client';

const TARGET_ROLES = [
    'Software Engineer', 'Data Scientist', 'Backend Engineer', 'Frontend Engineer',
    'Full Stack Developer', 'ML Engineer', 'DevOps Engineer', 'Core Engineer',
    'Product Manager', 'UI/UX Designer',
];

export default function ProfilePage() {
    const { user, logout } = useAuth();
    const [profile, setProfile] = useState(null);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [msg, setMsg] = useState(null);
    const [companyInput, setCompanyInput] = useState('');
    const [resumeFile, setResumeFile] = useState(null);
    const [resumeData, setResumeData] = useState(null);
    const [analyzing, setAnalyzing] = useState(false);
    const [syncing, setSyncing] = useState(false);
    const [syncResult, setSyncResult] = useState(null);

    useEffect(() => {
        if (!user) return;
        api.get(`/api/student/${user.id}`).then(res => {
            setProfile(res.data);
            setLoading(false);
        }).catch(() => setLoading(false));
    }, [user]);

    const handleSave = async () => {
        setSaving(true);
        setMsg(null);
        try {
            await api.put(`/api/student/${user.id}`, {
                name: profile.name,
                target_role: profile.target_role,
                target_companies: profile.target_companies,
                placement_timeline: profile.placement_timeline,
                github_username: profile.github_username,
                leetcode_username: profile.leetcode_username,
                hackerrank_username: profile.hackerrank_username,
            });
            setMsg({ type: 'success', text: 'Profile saved successfully!' });
        } catch (err) {
            setMsg({ type: 'error', text: err.response?.data?.detail || 'Save failed' });
        }
        setSaving(false);
    };

    const addCompany = () => {
        if (companyInput.trim() && !profile.target_companies?.includes(companyInput.trim())) {
            setProfile({
                ...profile,
                target_companies: [...(profile.target_companies || []), companyInput.trim()],
            });
            setCompanyInput('');
        }
    };

    const removeCompany = (c) => {
        setProfile({
            ...profile,
            target_companies: profile.target_companies.filter(x => x !== c),
        });
    };

    const handleResumeUpload = async (e) => {
        const file = e.target.files[0];
        if (!file || !file.name.endsWith('.pdf')) {
            setMsg({ type: 'error', text: 'Please upload a valid PDF resume' });
            return;
        }
        setAnalyzing(true);
        const formData = new FormData();
        formData.append('file', file);
        try {
            const res = await api.post(`/api/student/${user.id}/resume`, formData, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });
            setResumeData(res.data);
            setMsg({ type: 'success', text: 'Resume analyzed successfully!' });
        } catch (err) {
            setMsg({ type: 'error', text: 'Resume analysis failed' });
        }
        setAnalyzing(false);
    };

    if (loading) {
        return (
            <Box className="fade-in" sx={{ display: 'flex', justifyContent: 'center', pt: 10 }}>
                <CircularProgress />
            </Box>
        );
    }

    if (!profile) {
        return (
            <Box className="fade-in">
                <Typography variant="h5">Profile not found</Typography>
            </Box>
        );
    }

    const daysRemaining = profile.placement_timeline
        ? Math.max(0, Math.ceil((new Date(profile.placement_timeline) - new Date()) / (1000 * 60 * 60 * 24)))
        : null;

    return (
        <Box className="fade-in">
            <Typography variant="h4" sx={{ mb: 0.5, fontWeight: 700 }}>Profile & Settings</Typography>
            <Typography variant="body2" sx={{ color: '#94A3B8', mb: 3 }}>Manage your career goals and preferences</Typography>

            {msg && <Alert severity={msg.type} sx={{ mb: 2 }} onClose={() => setMsg(null)}>{msg.text}</Alert>}

            <Grid container spacing={3}>
                {/* Profile Card */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ textAlign: 'center', background: 'linear-gradient(135deg, rgba(59,130,246,0.08), rgba(167,139,250,0.05))' }}>
                        <CardContent sx={{ p: 4 }}>
                            <Avatar sx={{ width: 80, height: 80, mx: 'auto', mb: 2, bgcolor: '#3B82F6', fontSize: 28, fontWeight: 700 }}>
                                {profile.name?.[0]}
                            </Avatar>
                            <Typography variant="h5" sx={{ fontWeight: 700 }}>{profile.name}</Typography>
                            <Typography variant="body2" sx={{ color: '#94A3B8', mb: 2 }}>{profile.email}</Typography>
                            <Chip icon={<Person />} label={profile.target_role || 'Set your target role'} sx={{ mb: 1 }} />
                            {daysRemaining !== null && (
                                <Box sx={{ mt: 2, p: 1.5, bgcolor: '#0F172A', borderRadius: 2 }}>
                                    <Typography variant="h4" sx={{ fontWeight: 800, color: daysRemaining < 90 ? '#EF4444' : '#3B82F6' }}>
                                        {daysRemaining}
                                    </Typography>
                                    <Typography variant="caption" sx={{ color: '#64748B' }}>days until placement</Typography>
                                </Box>
                            )}
                            <Divider sx={{ my: 2, borderColor: '#334155' }} />
                            <Typography variant="caption" sx={{ color: '#64748B', display: 'block', mt: 1 }}>
                                Member since {new Date(profile.created_at).toLocaleDateString()}
                            </Typography>
                        </CardContent>
                    </Card>

                    {/* Resume Analyzer Card */}
                    <Card sx={{ mt: 3, border: '1px dashed #334155' }}>
                        <CardContent sx={{ p: 3 }}>
                            <Typography variant="h6" sx={{ mb: 1.5, fontSize: '1rem' }}>ATS Resume Analyzer</Typography>
                            {resumeData ? (
                                <Box>
                                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                                        <Typography variant="caption" sx={{ color: '#94A3B8' }}>ATS Compatibility</Typography>
                                        <Typography variant="caption" sx={{ fontWeight: 700, color: '#3B82F6' }}>{resumeData.score}%</Typography>
                                    </Box>
                                    <LinearProgress variant="determinate" value={resumeData.score} sx={{ height: 6, borderRadius: 3, mb: 1.5 }} />
                                    <Typography variant="body2" sx={{ fontSize: '0.75rem', color: '#CBD5E1', mb: 1 }}>{resumeData.advice}</Typography>
                                    <Button size="small" variant="text" onClick={() => setResumeData(null)}>Analyze New</Button>
                                </Box>
                            ) : (
                                <Box sx={{ textAlign: 'center', py: 1 }}>
                                    <Typography variant="body2" sx={{ color: '#64748B', mb: 2, fontSize: '0.8rem' }}>Upload your PDF resume to check ATS score for {profile.target_role}.</Typography>
                                    <Button variant="outlined" component="label" disabled={analyzing} size="small">
                                        {analyzing ? <CircularProgress size={16} /> : 'Upload PDF'}
                                        <input type="file" hidden accept=".pdf" onChange={handleResumeUpload} />
                                    </Button>
                                </Box>
                            )}
                        </CardContent>
                    </Card>
                </Grid>

                {/* Edit Form */}
                <Grid item xs={12} md={8}>
                    <Card>
                        <CardContent sx={{ p: 3 }}>
                            <Typography variant="h6" sx={{ mb: 3 }}>Career Goals</Typography>

                            <TextField
                                fullWidth label="Full Name" value={profile.name || ''} sx={{ mb: 3 }}
                                onChange={(e) => setProfile({ ...profile, name: e.target.value })}
                            />

                            <FormControl fullWidth sx={{ mb: 3 }}>
                                <InputLabel>Target Role</InputLabel>
                                <Select
                                    value={profile.target_role || ''} label="Target Role"
                                    onChange={(e) => setProfile({ ...profile, target_role: e.target.value })}
                                >
                                    {TARGET_ROLES.map(role => <MenuItem key={role} value={role}>{role}</MenuItem>)}
                                </Select>
                            </FormControl>

                            {/* Target Companies */}
                            <Typography variant="body2" sx={{ color: '#94A3B8', mb: 1, fontWeight: 500 }}>Target Companies</Typography>
                            <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mb: 1.5 }}>
                                {(profile.target_companies || []).map(c => (
                                    <Chip key={c} label={c} onDelete={() => removeCompany(c)}
                                        deleteIcon={<Close sx={{ fontSize: 16 }} />}
                                        sx={{ bgcolor: '#3B82F620', color: '#60A5FA' }}
                                    />
                                ))}
                            </Box>
                            <Box sx={{ display: 'flex', gap: 1, mb: 3 }}>
                                <TextField
                                    size="small" placeholder="Add company..." value={companyInput}
                                    onChange={(e) => setCompanyInput(e.target.value)}
                                    onKeyDown={(e) => e.key === 'Enter' && (e.preventDefault(), addCompany())}
                                    sx={{ flex: 1 }}
                                />
                                <Button variant="outlined" onClick={addCompany} startIcon={<Add />}>Add</Button>
                            </Box>

                            <TextField
                                fullWidth label="Placement Timeline" type="date" sx={{ mb: 3 }}
                                value={profile.placement_timeline || ''}
                                onChange={(e) => setProfile({ ...profile, placement_timeline: e.target.value })}
                                InputLabelProps={{ shrink: true }}
                            />

                            <Typography variant="h6" sx={{ mb: 2, mt: 1 }}>Platform Integrations 🔗</Typography>
                            <Typography variant="body2" sx={{ color: '#64748B', mb: 2 }}>Connect your coding profiles for automated progress tracking</Typography>
                            <Grid container spacing={2} sx={{ mb: 2 }}>
                                <Grid item xs={12} md={4}>
                                    <TextField
                                        fullWidth label="GitHub Username" value={profile.github_username || ''}
                                        onChange={(e) => setProfile({ ...profile, github_username: e.target.value })}
                                        placeholder="e.g. octocat"
                                        InputProps={{ startAdornment: <Box component="span" sx={{ color: '#64748B', mr: 0.5, fontSize: '0.8rem' }}>github.com/</Box> }}
                                    />
                                </Grid>
                                <Grid item xs={12} md={4}>
                                    <TextField
                                        fullWidth label="LeetCode Username" value={profile.leetcode_username || ''}
                                        onChange={(e) => setProfile({ ...profile, leetcode_username: e.target.value })}
                                        placeholder="e.g. neetcode"
                                        InputProps={{ startAdornment: <Box component="span" sx={{ color: '#64748B', mr: 0.5, fontSize: '0.8rem' }}>leetcode.com/u/</Box> }}
                                    />
                                </Grid>
                                <Grid item xs={12} md={4}>
                                    <TextField
                                        fullWidth label="HackerRank Username" value={profile.hackerrank_username || ''}
                                        onChange={(e) => setProfile({ ...profile, hackerrank_username: e.target.value })}
                                        placeholder="e.g. hacker123"
                                        InputProps={{ startAdornment: <Box component="span" sx={{ color: '#64748B', mr: 0.5, fontSize: '0.8rem' }}>hackerrank.com/</Box> }}
                                    />
                                </Grid>
                            </Grid>
                            <Button
                                variant="outlined" size="small" disabled={syncing}
                                onClick={async () => {
                                    setSyncing(true); setSyncResult(null);
                                    try {
                                        const res = await api.post(`/api/integrations/sync/${user.id}`);
                                        setSyncResult(res.data);
                                        setMsg({ type: 'success', text: 'Platforms synced successfully! Check your dashboard.' });
                                    } catch (err) {
                                        setMsg({ type: 'error', text: err.response?.data?.detail || 'Sync failed' });
                                    }
                                    setSyncing(false);
                                }}
                                sx={{ mb: 3, borderColor: '#3B82F6', color: '#3B82F6' }}
                            >
                                {syncing ? <><CircularProgress size={16} sx={{ mr: 1 }} /> Syncing...</> : '⚡ Sync Now'}
                            </Button>
                            {syncResult && (
                                <Box sx={{ mb: 3, p: 2, bgcolor: '#0F172A', borderRadius: 2, border: '1px solid #1E293B' }}>
                                    <Typography variant="caption" sx={{ color: '#64748B' }}>Last sync: {syncResult.synced_at}</Typography>
                                    {syncResult.leetcode && !syncResult.leetcode.error && (
                                        <Typography variant="body2" sx={{ color: '#10B981', mt: 0.5 }}>✅ LeetCode: {syncResult.leetcode.total_solved} problems solved</Typography>
                                    )}
                                    {syncResult.github && !syncResult.github.error && (
                                        <Typography variant="body2" sx={{ color: '#10B981', mt: 0.5 }}>✅ GitHub: {syncResult.github.public_repos} repos, {syncResult.github.total_stars}⭐</Typography>
                                    )}
                                    {syncResult.hackerrank && !syncResult.hackerrank.error && (
                                        <Typography variant="body2" sx={{ color: '#10B981', mt: 0.5 }}>✅ HackerRank: {syncResult.hackerrank.total_badges} badges</Typography>
                                    )}
                                </Box>
                            )}

                            <Box sx={{ display: 'flex', gap: 2, justifyContent: 'flex-end' }}>
                                <Button variant="contained" startIcon={saving ? <CircularProgress size={18} /> : <Save />}
                                    onClick={handleSave} disabled={saving}
                                    sx={{ background: 'linear-gradient(135deg, #3B82F6, #2563EB)', '&:hover': { background: 'linear-gradient(135deg, #2563EB, #1D4ED8)' } }}>
                                    Save Changes
                                </Button>
                            </Box>
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>
        </Box>
    );
}
