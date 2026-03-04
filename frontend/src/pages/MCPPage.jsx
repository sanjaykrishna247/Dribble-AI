/** Dribble AI - MCP (Multi-Channel Platform) Integration Page.
 *  Shows mock seed data from LeetCode, GitHub, and HackerRank.
 *  This is a prototype — data is hardcoded, not fetched live.
 */
import React from 'react';
import {
    Box, Card, CardContent, Typography, Grid, Chip, Avatar,
    LinearProgress, Divider,
} from '@mui/material';
import { Code, GitHub, EmojiEvents, Star, TrendingUp } from '@mui/icons-material';
import { useAuth } from '../contexts/AuthContext';

// ─── Mock Seed Data (per user) ────────────────────────
const MOCK_DATA = {
    // Arjun Patel (user 3 — the default test user)
    default: {
        leetcode: {
            username: 'arjun_swe',
            total_solved: 187,
            easy: 82,
            medium: 79,
            hard: 26,
            ranking: 148520,
            contest_rating: 1643,
            contests_attended: 12,
            top_percentage: 28.4,
            acceptance_rate: 68.3,
            top_languages: [
                { name: 'Python', count: 104 },
                { name: 'C++', count: 56 },
                { name: 'Java', count: 27 },
            ],
            streak: 14,
        },
        github: {
            username: 'arjun-patel',
            avatar_url: '',
            public_repos: 23,
            followers: 47,
            following: 12,
            total_stars: 156,
            recent_pushes: 18,
            recent_prs: 5,
            top_repos: [
                { name: 'dsa-patterns', language: 'Python', stars: 42, forks: 8, description: 'Collection of DSA patterns for interviews' },
                { name: 'react-dashboard', language: 'JavaScript', stars: 35, forks: 12, description: 'Full-stack dashboard with analytics' },
                { name: 'ml-pipeline', language: 'Python', stars: 28, forks: 5, description: 'End-to-end ML pipeline with FastAPI' },
                { name: 'system-design', language: 'Markdown', stars: 24, forks: 6, description: 'System design notes and diagrams' },
                { name: 'leetcode-solutions', language: 'C++', stars: 18, forks: 3, description: '180+ solved LeetCode problems' },
            ],
            languages: { Python: 8, JavaScript: 6, 'C++': 4, Java: 2, Markdown: 2, TypeScript: 1 },
        },
        hackerrank: {
            username: 'arjun_p',
            level: 6,
            followers: 23,
            total_badges: 8,
            total_stars: 14,
            badges: [
                { name: 'Problem Solving', stars: 4, domain: 'algorithms' },
                { name: 'Python', stars: 3, domain: 'python' },
                { name: 'SQL', stars: 3, domain: 'sql' },
                { name: 'Java', stars: 2, domain: 'java' },
                { name: '30 Days of Code', stars: 2, domain: 'tutorials' },
            ],
            scores: [
                { domain: 'Algorithms', score: 412 },
                { domain: 'Data Structures', score: 287 },
                { domain: 'Python', score: 198 },
                { domain: 'SQL', score: 156 },
                { domain: 'Java', score: 94 },
            ],
        },
    },
};

// ─── Color Palette ────────────────────────────────────
const PLATFORM_COLORS = {
    leetcode: { primary: '#FFA116', bg: 'rgba(255,161,22,0.08)', border: 'rgba(255,161,22,0.2)' },
    github: { primary: '#F0F6FC', bg: 'rgba(240,246,252,0.06)', border: 'rgba(240,246,252,0.15)' },
    hackerrank: { primary: '#00EA64', bg: 'rgba(0,234,100,0.08)', border: 'rgba(0,234,100,0.2)' },
};

const difficultyColors = { easy: '#00B8A3', medium: '#FFC01E', hard: '#FF375F' };

export default function MCPPage() {
    const { user } = useAuth();
    const data = MOCK_DATA.default;

    return (
        <Box className="fade-in">
            <Typography variant="h4" sx={{ mb: 0.5, fontWeight: 700 }}>
                Platform Integrations 🔗
            </Typography>
            <Typography variant="body2" sx={{ color: '#94A3B8', mb: 3 }}>
                Multi-Channel Platform data synced from your coding profiles
            </Typography>

            <Grid container spacing={3}>

                {/* ═══════════ LEETCODE CARD ═══════════ */}
                <Grid item xs={12} md={6}>
                    <Card sx={{ border: `1px solid ${PLATFORM_COLORS.leetcode.border}`, background: PLATFORM_COLORS.leetcode.bg, height: '100%' }}>
                        <CardContent sx={{ p: 3 }}>
                            <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2.5 }}>
                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
                                    <Box sx={{ width: 40, height: 40, borderRadius: 2, bgcolor: 'rgba(255,161,22,0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                                        <Code sx={{ color: PLATFORM_COLORS.leetcode.primary, fontSize: 22 }} />
                                    </Box>
                                    <Box>
                                        <Typography variant="h6" sx={{ fontWeight: 700, fontSize: '1rem', color: '#F1F5F9' }}>LeetCode</Typography>
                                        <Typography variant="caption" sx={{ color: '#64748B' }}>@{data.leetcode.username}</Typography>
                                    </Box>
                                </Box>
                                <Chip label={`🔥 ${data.leetcode.streak}-day streak`} size="small"
                                    sx={{ bgcolor: 'rgba(255,161,22,0.15)', color: PLATFORM_COLORS.leetcode.primary, fontWeight: 600, fontSize: '0.7rem' }}
                                />
                            </Box>

                            {/* Stats Row */}
                            <Box sx={{ display: 'flex', gap: 2, mb: 2.5 }}>
                                <Box sx={{ flex: 1, textAlign: 'center', p: 1.5, bgcolor: '#0F172A', borderRadius: 2 }}>
                                    <Typography variant="h4" sx={{ fontWeight: 800, color: PLATFORM_COLORS.leetcode.primary }}>{data.leetcode.total_solved}</Typography>
                                    <Typography variant="caption" sx={{ color: '#64748B' }}>Solved</Typography>
                                </Box>
                                <Box sx={{ flex: 1, textAlign: 'center', p: 1.5, bgcolor: '#0F172A', borderRadius: 2 }}>
                                    <Typography variant="h4" sx={{ fontWeight: 800, color: '#3B82F6' }}>{data.leetcode.contest_rating}</Typography>
                                    <Typography variant="caption" sx={{ color: '#64748B' }}>Rating</Typography>
                                </Box>
                                <Box sx={{ flex: 1, textAlign: 'center', p: 1.5, bgcolor: '#0F172A', borderRadius: 2 }}>
                                    <Typography variant="h4" sx={{ fontWeight: 800, color: '#10B981' }}>{data.leetcode.acceptance_rate}%</Typography>
                                    <Typography variant="caption" sx={{ color: '#64748B' }}>Acc. Rate</Typography>
                                </Box>
                            </Box>

                            {/* Difficulty Breakdown */}
                            <Typography variant="body2" sx={{ color: '#94A3B8', mb: 1.5, fontWeight: 500 }}>Difficulty Breakdown</Typography>
                            {[
                                { label: 'Easy', count: data.leetcode.easy, total: 800, color: difficultyColors.easy },
                                { label: 'Medium', count: data.leetcode.medium, total: 1700, color: difficultyColors.medium },
                                { label: 'Hard', count: data.leetcode.hard, total: 750, color: difficultyColors.hard },
                            ].map(d => (
                                <Box key={d.label} sx={{ mb: 1 }}>
                                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
                                        <Typography variant="caption" sx={{ color: d.color, fontWeight: 600 }}>{d.label}</Typography>
                                        <Typography variant="caption" sx={{ color: '#94A3B8' }}>{d.count} / {d.total}</Typography>
                                    </Box>
                                    <LinearProgress variant="determinate" value={(d.count / d.total) * 100}
                                        sx={{ height: 6, borderRadius: 3, bgcolor: '#1E293B', '& .MuiLinearProgress-bar': { bgcolor: d.color, borderRadius: 3 } }} />
                                </Box>
                            ))}

                            <Divider sx={{ borderColor: '#334155', my: 2 }} />

                            {/* Top Languages */}
                            <Typography variant="body2" sx={{ color: '#94A3B8', mb: 1, fontWeight: 500 }}>Top Languages</Typography>
                            <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                                {data.leetcode.top_languages.map(l => (
                                    <Chip key={l.name} label={`${l.name} (${l.count})`} size="small"
                                        sx={{ bgcolor: '#1E293B', color: '#CBD5E1', fontSize: '0.7rem' }} />
                                ))}
                            </Box>

                            <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 2 }}>
                                <Typography variant="caption" sx={{ color: '#64748B' }}>Contests: {data.leetcode.contests_attended}</Typography>
                                <Typography variant="caption" sx={{ color: '#64748B' }}>Top {data.leetcode.top_percentage}%</Typography>
                                <Typography variant="caption" sx={{ color: '#64748B' }}>Rank: #{data.leetcode.ranking.toLocaleString()}</Typography>
                            </Box>
                        </CardContent>
                    </Card>
                </Grid>

                {/* ═══════════ GITHUB CARD ═══════════ */}
                <Grid item xs={12} md={6}>
                    <Card sx={{ border: `1px solid ${PLATFORM_COLORS.github.border}`, background: PLATFORM_COLORS.github.bg, height: '100%' }}>
                        <CardContent sx={{ p: 3 }}>
                            <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2.5 }}>
                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
                                    <Box sx={{ width: 40, height: 40, borderRadius: 2, bgcolor: 'rgba(240,246,252,0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                                        <GitHub sx={{ color: PLATFORM_COLORS.github.primary, fontSize: 22 }} />
                                    </Box>
                                    <Box>
                                        <Typography variant="h6" sx={{ fontWeight: 700, fontSize: '1rem', color: '#F1F5F9' }}>GitHub</Typography>
                                        <Typography variant="caption" sx={{ color: '#64748B' }}>@{data.github.username}</Typography>
                                    </Box>
                                </Box>
                                <Chip label={`${data.github.recent_pushes} pushes this month`} size="small"
                                    sx={{ bgcolor: 'rgba(240,246,252,0.08)', color: '#94A3B8', fontWeight: 600, fontSize: '0.7rem' }}
                                />
                            </Box>

                            {/* Stats Row */}
                            <Box sx={{ display: 'flex', gap: 2, mb: 2.5 }}>
                                <Box sx={{ flex: 1, textAlign: 'center', p: 1.5, bgcolor: '#0F172A', borderRadius: 2 }}>
                                    <Typography variant="h4" sx={{ fontWeight: 800, color: '#F1F5F9' }}>{data.github.public_repos}</Typography>
                                    <Typography variant="caption" sx={{ color: '#64748B' }}>Repos</Typography>
                                </Box>
                                <Box sx={{ flex: 1, textAlign: 'center', p: 1.5, bgcolor: '#0F172A', borderRadius: 2 }}>
                                    <Typography variant="h4" sx={{ fontWeight: 800, color: '#FFC01E' }}>{data.github.total_stars}</Typography>
                                    <Typography variant="caption" sx={{ color: '#64748B' }}>Stars ⭐</Typography>
                                </Box>
                                <Box sx={{ flex: 1, textAlign: 'center', p: 1.5, bgcolor: '#0F172A', borderRadius: 2 }}>
                                    <Typography variant="h4" sx={{ fontWeight: 800, color: '#3B82F6' }}>{data.github.followers}</Typography>
                                    <Typography variant="caption" sx={{ color: '#64748B' }}>Followers</Typography>
                                </Box>
                            </Box>

                            {/* Top Repos */}
                            <Typography variant="body2" sx={{ color: '#94A3B8', mb: 1.5, fontWeight: 500 }}>Top Repositories</Typography>
                            {data.github.top_repos.map(repo => (
                                <Box key={repo.name} sx={{ p: 1.5, mb: 1, bgcolor: '#0F172A', borderRadius: 2, border: '1px solid #1E293B' }}>
                                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                        <Typography variant="body2" sx={{ fontWeight: 600, color: '#60A5FA', fontSize: '0.8rem' }}>{repo.name}</Typography>
                                        <Box sx={{ display: 'flex', gap: 1, alignItems: 'center' }}>
                                            <Typography variant="caption" sx={{ color: '#FFC01E' }}>⭐ {repo.stars}</Typography>
                                            <Chip label={repo.language} size="small"
                                                sx={{ height: 18, fontSize: '0.6rem', bgcolor: '#1E293B', color: '#94A3B8' }} />
                                        </Box>
                                    </Box>
                                    <Typography variant="caption" sx={{ color: '#64748B' }}>{repo.description}</Typography>
                                </Box>
                            ))}

                            <Divider sx={{ borderColor: '#334155', my: 2 }} />

                            {/* Languages */}
                            <Typography variant="body2" sx={{ color: '#94A3B8', mb: 1, fontWeight: 500 }}>Languages Used</Typography>
                            <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                                {Object.entries(data.github.languages).map(([lang, count]) => (
                                    <Chip key={lang} label={`${lang} (${count})`} size="small"
                                        sx={{ bgcolor: '#1E293B', color: '#CBD5E1', fontSize: '0.7rem' }} />
                                ))}
                            </Box>
                        </CardContent>
                    </Card>
                </Grid>

                {/* ═══════════ HACKERRANK CARD ═══════════ */}
                <Grid item xs={12}>
                    <Card sx={{ border: `1px solid ${PLATFORM_COLORS.hackerrank.border}`, background: PLATFORM_COLORS.hackerrank.bg }}>
                        <CardContent sx={{ p: 3 }}>
                            <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2.5 }}>
                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
                                    <Box sx={{ width: 40, height: 40, borderRadius: 2, bgcolor: 'rgba(0,234,100,0.12)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                                        <EmojiEvents sx={{ color: PLATFORM_COLORS.hackerrank.primary, fontSize: 22 }} />
                                    </Box>
                                    <Box>
                                        <Typography variant="h6" sx={{ fontWeight: 700, fontSize: '1rem', color: '#F1F5F9' }}>HackerRank</Typography>
                                        <Typography variant="caption" sx={{ color: '#64748B' }}>@{data.hackerrank.username}</Typography>
                                    </Box>
                                </Box>
                                <Chip label={`Level ${data.hackerrank.level}`} size="small"
                                    sx={{ bgcolor: 'rgba(0,234,100,0.15)', color: PLATFORM_COLORS.hackerrank.primary, fontWeight: 700, fontSize: '0.7rem' }}
                                />
                            </Box>

                            <Grid container spacing={3}>
                                {/* Badges */}
                                <Grid item xs={12} md={6}>
                                    <Typography variant="body2" sx={{ color: '#94A3B8', mb: 1.5, fontWeight: 500 }}>
                                        Badges ({data.hackerrank.total_badges}) — {data.hackerrank.total_stars} ⭐ total
                                    </Typography>
                                    {data.hackerrank.badges.map(badge => (
                                        <Box key={badge.name} sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', p: 1.5, mb: 1, bgcolor: '#0F172A', borderRadius: 2 }}>
                                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                                <EmojiEvents sx={{ color: PLATFORM_COLORS.hackerrank.primary, fontSize: 18 }} />
                                                <Typography variant="body2" sx={{ color: '#F1F5F9', fontWeight: 500, fontSize: '0.85rem' }}>{badge.name}</Typography>
                                            </Box>
                                            <Box sx={{ display: 'flex', gap: 0.3 }}>
                                                {Array.from({ length: 5 }).map((_, i) => (
                                                    <Star key={i} sx={{ fontSize: 16, color: i < badge.stars ? '#FFC01E' : '#334155' }} />
                                                ))}
                                            </Box>
                                        </Box>
                                    ))}
                                </Grid>

                                {/* Scores */}
                                <Grid item xs={12} md={6}>
                                    <Typography variant="body2" sx={{ color: '#94A3B8', mb: 1.5, fontWeight: 500 }}>Domain Scores</Typography>
                                    {data.hackerrank.scores.map(s => {
                                        const maxScore = 500;
                                        const pct = Math.min(100, (s.score / maxScore) * 100);
                                        return (
                                            <Box key={s.domain} sx={{ mb: 1.5 }}>
                                                <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
                                                    <Typography variant="caption" sx={{ color: '#CBD5E1', fontWeight: 500 }}>{s.domain}</Typography>
                                                    <Typography variant="caption" sx={{ color: PLATFORM_COLORS.hackerrank.primary, fontWeight: 700 }}>{s.score}</Typography>
                                                </Box>
                                                <LinearProgress variant="determinate" value={pct}
                                                    sx={{ height: 6, borderRadius: 3, bgcolor: '#1E293B', '& .MuiLinearProgress-bar': { bgcolor: PLATFORM_COLORS.hackerrank.primary, borderRadius: 3 } }} />
                                            </Box>
                                        );
                                    })}
                                </Grid>
                            </Grid>
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>
        </Box>
    );
}
