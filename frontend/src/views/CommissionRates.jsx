import React, { useState, useEffect } from 'react';
import {
    Box, Typography, Paper, CircularProgress,
    Table, TableBody, TableCell, TableContainer, TableHead, TableRow,
    Chip, LinearProgress, TextField, InputAdornment,
} from '@mui/material';
import SearchIcon from '@mui/icons-material/Search';
import PercentIcon from '@mui/icons-material/Percent';
import { getRates } from '../services/api';

const getRateColor = (rate) => {
    if (rate >= 10) return '#10B981';
    if (rate >= 5) return '#34D399';
    if (rate >= 4) return '#FF9900';
    if (rate >= 3) return '#F59E0B';
    if (rate >= 2) return '#FB923C';
    return '#EF4444';
};

export default function CommissionRates() {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [search, setSearch] = useState('');

    useEffect(() => {
        getRates()
            .then(setData)
            .catch((err) => console.error('Failed to load rates:', err))
            .finally(() => setLoading(false));
    }, []);

    const filteredRates = data?.rates.filter((r) =>
        r.category.toLowerCase().includes(search.toLowerCase()) ||
        r.example_products?.some((p) => p.toLowerCase().includes(search.toLowerCase()))
    ) || [];

    const maxRate = Math.max(...(data?.rates.map((r) => r.rate) || [20]));

    return (
        <Box>
            {/* Header */}
            <Box sx={{ mb: 4 }}>
                <Typography variant="h4" sx={{ mb: 0.5 }}>
                    <Box component="span" sx={{ color: 'primary.main' }}>Commission</Box> Rates
                </Typography>
                <Typography variant="subtitle1">
                    Amazon Associates fee schedule — sorted by commission percentage
                </Typography>
                {data && (
                    <Chip
                        label={`Source: ${data.source.toUpperCase()}`}
                        size="small"
                        sx={{ mt: 1, bgcolor: 'rgba(255,153,0,0.12)', color: 'primary.main', fontWeight: 600 }}
                    />
                )}
            </Box>

            {/* Search*/}
            <Paper sx={{ p: 2, mb: 3 }}>
                <TextField
                    fullWidth
                    placeholder="Search by category or product..."
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                    size="small"
                    InputProps={{
                        startAdornment: (
                            <InputAdornment position="start">
                                <SearchIcon sx={{ color: 'text.secondary' }} />
                            </InputAdornment>
                        ),
                    }}
                />
            </Paper>

            {/* Table */}
            <Paper>
                {loading ? (
                    <Box sx={{ p: 6, textAlign: 'center' }}>
                        <CircularProgress sx={{ color: 'primary.main' }} />
                    </Box>
                ) : (
                    <TableContainer>
                        <Table>
                            <TableHead>
                                <TableRow>
                                    <TableCell>Category</TableCell>
                                    <TableCell align="center">Rate</TableCell>
                                    <TableCell>Visual</TableCell>
                                    <TableCell>Example Products</TableCell>
                                </TableRow>
                            </TableHead>
                            <TableBody>
                                {filteredRates.map((rate, idx) => (
                                    <TableRow key={rate.category} hover sx={{ '&:hover': { bgcolor: 'rgba(255,153,0,0.04)' } }}>
                                        <TableCell>
                                            <Typography variant="body2" sx={{ fontWeight: 600 }}>
                                                {rate.category}
                                            </Typography>
                                        </TableCell>
                                        <TableCell align="center">
                                            <Chip
                                                label={`${rate.rate}%`}
                                                size="small"
                                                sx={{
                                                    bgcolor: `${getRateColor(rate.rate)}22`,
                                                    color: getRateColor(rate.rate),
                                                    fontWeight: 700,
                                                    minWidth: 60,
                                                }}
                                            />
                                        </TableCell>
                                        <TableCell sx={{ minWidth: 200 }}>
                                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
                                                <LinearProgress
                                                    variant="determinate"
                                                    value={(rate.rate / maxRate) * 100}
                                                    sx={{
                                                        flex: 1, height: 8, borderRadius: 4,
                                                        bgcolor: 'rgba(255,255,255,0.06)',
                                                        '& .MuiLinearProgress-bar': {
                                                            borderRadius: 4,
                                                            background: `linear-gradient(90deg, ${getRateColor(rate.rate)}88, ${getRateColor(rate.rate)})`,
                                                        },
                                                    }}
                                                />
                                            </Box>
                                        </TableCell>
                                        <TableCell>
                                            <Typography variant="body2" color="text.secondary" sx={{ fontSize: '0.8rem' }}>
                                                {rate.example_products?.join(', ') || '—'}
                                            </Typography>
                                        </TableCell>
                                    </TableRow>
                                ))}
                            </TableBody>
                        </Table>
                    </TableContainer>
                )}
                <Box sx={{ p: 2, borderTop: '1px solid rgba(255,255,255,0.06)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <Typography variant="body2" color="text.secondary">
                        {filteredRates.length} categories
                    </Typography>
                    <Typography variant="body2" color="text.secondary" sx={{ fontSize: '0.75rem' }}>
                        Rates as of {new Date().toLocaleDateString()}
                    </Typography>
                </Box>
            </Paper>
        </Box>
    );
}
