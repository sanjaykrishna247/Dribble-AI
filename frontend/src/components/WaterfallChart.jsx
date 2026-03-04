import React from 'react';
import { Box, Typography, Tooltip } from '@mui/material';

export default function WaterfallChart({ data }) {
    if (!data) return null;

    const entries = Object.entries(data);
    const total = entries.reduce((acc, [_, v]) => acc + v, 0);

    return (
        <Box sx={{ mt: 2, p: 2, bgcolor: 'rgba(59, 130, 246, 0.05)', borderRadius: 2 }}>
            <Typography variant="subtitle2" sx={{ mb: 1.5, fontWeight: 600 }}>Score Breakdown (XAI)</Typography>
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
                {entries.map(([key, value]) => (
                    <Box key={key} sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <Typography variant="caption" sx={{ minWidth: 80, textTransform: 'capitalize' }}>
                            {key.replace('_', ' ')}
                        </Typography>
                        <Box sx={{ flexGrow: 1, height: 8, bgcolor: 'rgba(255,255,255,0.05)', borderRadius: 4, position: 'relative' }}>
                            <Tooltip title={`${value.toFixed(1)}% contribution`}>
                                <Box sx={{
                                    width: `${(value / 30) * 100}%`, // Scaling based on max possible weight (~25-30)
                                    height: '100%',
                                    bgcolor: '#3B82F6',
                                    borderRadius: 4,
                                    transition: 'width 1s ease-in-out'
                                }} />
                            </Tooltip>
                        </Box>
                        <Typography variant="caption" sx={{ fontWeight: 600 }}>+{value.toFixed(1)}</Typography>
                    </Box>
                ))}
            </Box>
            <Box sx={{ mt: 1.5, pt: 1, borderTop: '1px solid rgba(255,255,255,0.1)', display: 'flex', justifyContent: 'space-between' }}>
                <Typography variant="caption" sx={{ fontWeight: 700 }}>Total Weighted Probability</Typography>
                <Typography variant="caption" sx={{ fontWeight: 700, color: '#3B82F6' }}>{total.toFixed(0)}%</Typography>
            </Box>
        </Box>
    );
}
