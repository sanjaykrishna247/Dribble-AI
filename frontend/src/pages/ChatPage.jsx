/** Dribble AI - AI Chatbot Page. */
import React, { useState, useEffect, useRef } from 'react';
import {
    Box, Card, CardContent, Typography, TextField, IconButton, Chip,
    Avatar, CircularProgress, Paper,
} from '@mui/material';
import { Send, SmartToy, Person, Delete, Mic, MicOff, VolumeUp, VolumeOff } from '@mui/icons-material';
import { useAuth } from '../contexts/AuthContext';
import api from '../api/client';

const quickActions = [
    { label: 'Start Mock Interview', icon: '🚀' },
    { label: "What's my drift score?", icon: '📊' },
    { label: 'Show my recommendations', icon: '💡' },
    { label: 'Log an activity', icon: '📝' },
];

export default function ChatPage() {
    const { user } = useAuth();
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState('');
    const [sending, setSending] = useState(false);
    const [isListening, setIsListening] = useState(false);
    const [voiceMode, setVoiceMode] = useState(false);
    const [lastMetrics, setLastMetrics] = useState(null);
    const bottomRef = useRef(null);
    const recognitionRef = useRef(null);

    useEffect(() => {
        if (!user) return;
        api.get(`/api/chat/history/${user.id}?limit=30`).then(res => {
            const msgs = [];
            res.data.forEach(m => {
                msgs.push({ role: 'user', text: m.message, time: m.created_at });
                msgs.push({ role: 'assistant', text: m.response, time: m.created_at });
            });
            setMessages(msgs);
        }).catch(() => { });
    }, [user]);

    useEffect(() => {
        bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages]);

    // Initialize Speech Recognition
    useEffect(() => {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (SpeechRecognition) {
            const recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = false;
            recognition.lang = 'en-US';

            recognition.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                setInput(transcript);
                sendMessage(transcript);
            };

            recognition.onend = () => setIsListening(false);
            recognition.onerror = () => setIsListening(false);
            recognitionRef.current = recognition;
        }
    }, []);

    const speak = (text) => {
        if (!voiceMode || !window.speechSynthesis) return;
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.rate = 1.0;
        utterance.pitch = 1.0;
        window.speechSynthesis.speak(utterance);
    };

    const toggleListening = () => {
        if (isListening) {
            recognitionRef.current?.stop();
        } else {
            setIsListening(true);
            recognitionRef.current?.start();
        }
    };

    const sendMessage = async (text) => {
        if (!text.trim() || sending) return;
        const userMsg = { role: 'user', text: text.trim(), time: new Date().toISOString() };
        setMessages(prev => [...prev, userMsg]);
        setInput('');
        setSending(true);

        try {
            const res = await api.post('/api/chat/message', { user_id: user.id, message: text.trim() });
            const assistantMsg = {
                role: 'assistant',
                text: res.data.response,
                time: new Date().toISOString(),
                metrics: res.data.session_metadata
            };
            setMessages(prev => [...prev, assistantMsg]);
            if (res.data.session_metadata) setLastMetrics(res.data.session_metadata);
            speak(res.data.response);
        } catch {
            setMessages(prev => [...prev, {
                role: 'assistant', text: "Sorry, I'm having trouble connecting right now. Please try again.",
                time: new Date().toISOString(),
            }]);
        }
        setSending(false);
    };

    const clearChat = () => {
        api.delete(`/api/chat/history/${user.id}`).then(() => setMessages([])).catch(() => { });
    };

    const handleKeyDown = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage(input);
        }
    };

    return (
        <Box className="fade-in" sx={{ height: 'calc(100vh - 48px)', display: 'flex', flexDirection: 'column' }}>
            {/* Header */}
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                <Box>
                    <Typography variant="h4" sx={{ fontWeight: 700 }}>AI Career Assistant</Typography>
                    <Typography variant="body2" sx={{ color: '#94A3B8' }}>Your personal placement preparation guide</Typography>
                </Box>
                <Box sx={{ display: 'flex', gap: 1 }}>
                    <IconButton onClick={() => setVoiceMode(!voiceMode)} sx={{ color: voiceMode ? '#3B82F6' : '#64748B' }} title="Toggle Voice Mode">
                        {voiceMode ? <VolumeUp /> : <VolumeOff />}
                    </IconButton>
                    <IconButton onClick={clearChat} sx={{ color: '#64748B' }} title="Clear chat">
                        <Delete />
                    </IconButton>
                </Box>
            </Box>

            {/* Speech metrics HUD */}
            {lastMetrics && lastMetrics.filler_counts && (
                <Paper sx={{ p: 1.5, mb: 2, bgcolor: '#1E293B', border: '1px solid #334155', borderRadius: 2 }}>
                    <Typography variant="caption" sx={{ color: '#94A3B8', display: 'block', mb: 0.5 }}>Speech Analysis (Last Answer)</Typography>
                    <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
                        <Box>
                            <Typography variant="body2" sx={{ fontWeight: 700, color: '#3B82F6' }}>{lastMetrics.fluency_score}%</Typography>
                            <Typography variant="caption" sx={{ color: '#64748B' }}>Fluency Score</Typography>
                        </Box>
                        <Box sx={{ borderLeft: '1px solid #334155', pl: 2 }}>
                            <Typography variant="body2" sx={{ fontWeight: 700, color: lastMetrics.filler_counts ? '#EF4444' : '#10B981' }}>
                                {Object.values(lastMetrics.filler_counts).reduce((a, b) => a + b, 0)}
                            </Typography>
                            <Typography variant="caption" sx={{ color: '#64748B' }}>Filler Words</Typography>
                        </Box>
                        <Box sx={{ ml: 'auto' }}>
                            {Object.entries(lastMetrics.filler_counts).map(([f, c]) => (
                                <Chip key={f} label={`${f}: ${c}`} size="small" sx={{ mr: 0.5, fontSize: '0.65rem', height: 18, bgcolor: '#334155' }} />
                            ))}
                        </Box>
                    </Box>
                </Paper>
            )}

            {/* Chat Area */}
            <Card sx={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
                <CardContent sx={{ flex: 1, overflow: 'auto', p: 3, display: 'flex', flexDirection: 'column', gap: 2 }}>
                    {/* Welcome message */}
                    {messages.length === 0 && (
                        <Box sx={{ textAlign: 'center', py: 6 }}>
                            <SmartToy sx={{ fontSize: 64, color: '#3B82F6', mb: 2 }} />
                            <Typography variant="h5" sx={{ fontWeight: 600, mb: 1 }}>Hi {user?.name?.split(' ')[0]}! 👋</Typography>
                            <Typography variant="body2" sx={{ color: '#94A3B8', maxWidth: 400, mx: 'auto' }}>
                                I'm your AI career assistant. Ask me about your drift score, recommendations, or just chat about your preparation!
                            </Typography>
                        </Box>
                    )}

                    {/* Messages */}
                    {messages.map((msg, i) => (
                        <Box key={i} sx={{
                            display: 'flex', gap: 1.5, justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
                            animation: 'fadeIn 0.3s ease-out',
                        }}>
                            {msg.role === 'assistant' && (
                                <Avatar sx={{ bgcolor: '#3B82F6', width: 32, height: 32, mt: 0.5 }}>
                                    <SmartToy sx={{ fontSize: 18 }} />
                                </Avatar>
                            )}
                            <Paper sx={{
                                maxWidth: '70%', p: 2, borderRadius: 2.5,
                                bgcolor: msg.role === 'user' ? '#3B82F6' : '#1E293B',
                                borderTopRightRadius: msg.role === 'user' ? 4 : 20,
                                borderTopLeftRadius: msg.role === 'assistant' ? 4 : 20,
                            }}>
                                <Typography variant="body2" sx={{
                                    color: msg.role === 'user' ? '#FFF' : '#E2E8F0',
                                    whiteSpace: 'pre-wrap', lineHeight: 1.6,
                                }}>
                                    {msg.text}
                                </Typography>
                                <Typography variant="caption" sx={{ color: msg.role === 'user' ? 'rgba(255,255,255,0.6)' : '#64748B', display: 'block', mt: 0.5, textAlign: 'right' }}>
                                    {new Date(msg.time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                                </Typography>
                            </Paper>
                            {msg.role === 'user' && (
                                <Avatar sx={{ bgcolor: '#A78BFA', width: 32, height: 32, mt: 0.5 }}>
                                    <Person sx={{ fontSize: 18 }} />
                                </Avatar>
                            )}
                        </Box>
                    ))}

                    {/* Typing indicator */}
                    {sending && (
                        <Box sx={{ display: 'flex', gap: 1.5, alignItems: 'center' }}>
                            <Avatar sx={{ bgcolor: '#3B82F6', width: 32, height: 32 }}>
                                <SmartToy sx={{ fontSize: 18 }} />
                            </Avatar>
                            <Paper sx={{ p: 1.5, borderRadius: 2, bgcolor: '#1E293B' }}>
                                <Box sx={{ display: 'flex', gap: 0.5 }}>
                                    {[0, 1, 2].map(i => (
                                        <Box key={i} sx={{
                                            width: 8, height: 8, borderRadius: '50%', bgcolor: '#64748B',
                                            animation: 'pulse 1.4s infinite', animationDelay: `${i * 0.2}s`,
                                        }} />
                                    ))}
                                </Box>
                            </Paper>
                        </Box>
                    )}
                    <div ref={bottomRef} />
                </CardContent>

                {/* Quick Actions */}
                <Box sx={{ px: 3, pb: 1, display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                    {quickActions.map(qa => (
                        <Chip key={qa.label} label={`${qa.icon} ${qa.label}`} variant="outlined" size="small"
                            onClick={() => sendMessage(qa.label)}
                            sx={{ cursor: 'pointer', borderColor: '#334155', '&:hover': { bgcolor: '#334155' } }}
                        />
                    ))}
                </Box>

                {/* Input area with Voice Controls */}
                <Box sx={{ p: 2, borderTop: '1px solid #334155', display: 'flex', gap: 1, alignItems: 'center' }}>
                    <IconButton
                        onClick={toggleListening}
                        sx={{
                            color: isListening ? '#EF4444' : '#64748B',
                            animation: isListening ? 'pulse 1.5s infinite' : 'none'
                        }}
                    >
                        {isListening ? <Mic /> : <MicOff />}
                    </IconButton>

                    <TextField
                        fullWidth multiline maxRows={3} placeholder={isListening ? "Listening..." : "Ask me anything..."}
                        value={input} onChange={(e) => setInput(e.target.value)} onKeyDown={handleKeyDown}
                        sx={{ '& .MuiOutlinedInput-root': { borderRadius: 3, bgcolor: '#0F172A' } }}
                    />

                    <IconButton onClick={() => sendMessage(input)} disabled={!input.trim() || sending}
                        sx={{
                            bgcolor: '#3B82F6', color: '#FFF', width: 48, height: 48,
                            '&:hover': { bgcolor: '#2563EB' }, '&.Mui-disabled': { bgcolor: '#334155', color: '#64748B' },
                        }}>
                        {sending ? <CircularProgress size={20} color="inherit" /> : <Send />}
                    </IconButton>
                </Box>
            </Card>
        </Box>
    );
}
