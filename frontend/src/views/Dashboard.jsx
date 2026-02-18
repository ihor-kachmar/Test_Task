import React, { useState, useEffect } from 'react';
import {
    Box, Typography, Paper, CircularProgress, Chip,
    Table, TableBody, TableCell, TableContainer, TableHead, TableRow,
    Card, CardContent, Fade,
} from '@mui/material';
import LinkIcon from '@mui/icons-material/Link';
import ReceiptLongIcon from '@mui/icons-material/ReceiptLong';
import TouchAppIcon from '@mui/icons-material/TouchApp';
import AttachMoneyIcon from '@mui/icons-material/AttachMoney';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';
import CategoryIcon from '@mui/icons-material/Category';
import { getDashboard } from '../services/api';

const StatCard = ({ icon, label, value, color, prefix = '', suffix = '' }) => (
    <Card sx={{
        background: `linear-gradient(135deg, ${color}11 0%, ${color}06 100%)`,
        border: `1px solid ${color}22`,
        transition: 'transform 0.2s, box-shadow 0.2s',
        '&:hover': { transform: 'translateY(-2px)', boxShadow: `0 8px 24px ${color}18` },
    }}>
        <CardContent sx={{ p: 2.5 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1.5 }}>
                <Typography variant="body2" color="text.secondary" sx={{ fontWeight: 500, fontSize: '0.8rem' }}>
                    {label}
                </Typography>
                <Box sx={{ p: 0.8, borderRadius: 1.5, bgcolor: `${color}18` }}>
                    {React.cloneElement(icon, { sx: { fontSize: 20, color } })}
                </Box>
            </Box>
            <Typography variant="h5" sx={{ fontWeight: 800, color }}>
                {prefix}{typeof value === 'number' ? value.toLocaleString('en-US', { minimumFractionDigits: value % 1 ? 2 : 0, maximumFractionDigits: 2 }) : value}{suffix}
            </Typography>
        </CardContent>
    </Card>
);

export default function Dashboard() {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        getDashboard()
            .then(setData)
            .catch((err) => console.error('Failed to load dashboard:', err))
            .finally(() => setLoading(false));
    }, []);

    if (loading) {
        return (
            <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '60vh' }}>
                <CircularProgress sx={{ color: 'primary.main' }} />
            </Box>
        );
    }

    const summary = data?.summary || {};
    const transactions = data?.transactions || [];

    return (
        <Box>
            {/* Header */}
            <Box sx={{ mb: 4 }}>
                <Typography variant="h4" sx={{ mb: 0.5 }}>
                    <Box component="span" sx={{ color: 'primary.main' }}>Accounting</Box> Dashboard
                </Typography>
                <Typography variant="subtitle1">
                    Track your affiliate earnings, transactions, and performance
                </Typography>
            </Box>

            {/* Stats Grid */}
            <Box sx={{
                display: 'grid',
                gridTemplateColumns: { xs: '1fr 1fr', md: 'repeat(3, 1fr)', lg: 'repeat(6, 1fr)' },
                gap: 2, mb: 4,
            }}>
                <StatCard icon={<LinkIcon />} label="Total Links" value={summary.total_links || 0} color="#FF9900" />
                <StatCard icon={<ReceiptLongIcon />} label="Transactions" value={summary.total_transactions || 0} color="#8B5CF6" />
                <StatCard icon={<TouchAppIcon />} label="Total Clicks" value={summary.total_clicks || 0} color="#06B6D4" />
                <StatCard icon={<AttachMoneyIcon />} label="Total Revenue" value={summary.total_revenue || 0} color="#3B82F6" prefix="$" />
                <StatCard icon={<TrendingUpIcon />} label="Affiliate Income" value={summary.total_income || 0} color="#10B981" prefix="$" />
                <StatCard icon={<CategoryIcon />} label="Avg Commission" value={summary.avg_commission_rate || 0} color="#F59E0B" suffix="%" />
            </Box>

            {/* Top Category */}
            {summary.top_category && (
                <Paper sx={{ p: 2, mb: 3, display: 'flex', alignItems: 'center', gap: 2, bgcolor: 'rgba(255,153,0,0.04)' }}>
                    <CategoryIcon sx={{ color: 'primary.main' }} />
                    <Box>
                        <Typography variant="body2" color="text.secondary">Top Earning Category</Typography>
                        <Typography variant="body1" sx={{ fontWeight: 700 }}>{summary.top_category}</Typography>
                    </Box>
                </Paper>
            )}

            {/* Transactions Table */}
            <Paper>
                <Box sx={{ p: 2.5, borderBottom: '1px solid rgba(255,255,255,0.06)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <Typography variant="h6" sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        Transaction History
                        <Chip label={transactions.length} size="small" color="primary" />
                    </Typography>
                </Box>

                {transactions.length === 0 ? (
                    <Box sx={{ p: 6, textAlign: 'center' }}>
                        <ReceiptLongIcon sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
                        <Typography color="text.secondary">
                            No transactions yet. Go to "Simulate Purchase" to create some!
                        </Typography>
                    </Box>
                ) : (
                    <TableContainer>
                        <Table>
                            <TableHead>
                                <TableRow>
                                    <TableCell>Transaction ID</TableCell>
                                    <TableCell>Product Name</TableCell>
                                    <TableCell align="center">Quantity</TableCell>
                                    <TableCell align="right">Item Price</TableCell>
                                    <TableCell align="center">Commission Rate</TableCell>
                                    <TableCell align="right">Affiliate Income</TableCell>
                                    <TableCell align="center">Status</TableCell>
                                </TableRow>
                            </TableHead>
                            <TableBody>
                                {transactions.map((txn, idx) => (
                                    <Fade in key={txn.transaction_id} timeout={200 + idx * 50}>
                                        <TableRow hover sx={{ '&:hover': { bgcolor: 'rgba(255,153,0,0.04)' } }}>
                                            <TableCell>
                                                <Typography variant="body2" sx={{ fontFamily: 'monospace', fontSize: '0.8rem', color: 'primary.light' }}>
                                                    {txn.transaction_id}
                                                </Typography>
                                            </TableCell>
                                            <TableCell>
                                                <Typography variant="body2" sx={{ fontWeight: 500, maxWidth: 200, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                                                    {txn.product_name}
                                                </Typography>
                                            </TableCell>
                                            <TableCell align="center">
                                                <Chip label={txn.quantity} size="small" variant="outlined" />
                                            </TableCell>
                                            <TableCell align="right">
                                                <Typography variant="body2" sx={{ fontWeight: 500 }}>
                                                    ${txn.item_price.toFixed(2)}
                                                </Typography>
                                            </TableCell>
                                            <TableCell align="center">
                                                <Chip
                                                    label={`${txn.commission_rate}%`}
                                                    size="small"
                                                    sx={{
                                                        bgcolor: 'rgba(255,153,0,0.12)',
                                                        color: '#FF9900',
                                                        fontWeight: 700,
                                                    }}
                                                />
                                            </TableCell>
                                            <TableCell align="right">
                                                <Typography variant="body2" sx={{ fontWeight: 700, color: 'success.main' }}>
                                                    ${txn.affiliate_income.toFixed(2)}
                                                </Typography>
                                            </TableCell>
                                            <TableCell align="center">
                                                <Chip
                                                    label={txn.status}
                                                    size="small"
                                                    sx={{
                                                        bgcolor: txn.status === 'confirmed'
                                                            ? 'rgba(16,185,129,0.12)'
                                                            : 'rgba(245,158,11,0.12)',
                                                        color: txn.status === 'confirmed' ? '#10B981' : '#F59E0B',
                                                        fontWeight: 600,
                                                        textTransform: 'capitalize',
                                                    }}
                                                />
                                            </TableCell>
                                        </TableRow>
                                    </Fade>
                                ))}
                            </TableBody>
                        </Table>
                    </TableContainer>
                )}

                {transactions.length > 0 && (
                    <Box sx={{
                        p: 2, borderTop: '1px solid rgba(255,255,255,0.06)',
                        display: 'flex', justifyContent: 'flex-end',
                        background: 'linear-gradient(90deg, transparent, rgba(16,185,129,0.04))',
                    }}>
                        <Typography variant="body1" sx={{ fontWeight: 800, color: 'success.main' }}>
                            Total Income: ${transactions.reduce((sum, t) => sum + t.affiliate_income, 0).toFixed(2)}
                        </Typography>
                    </Box>
                )}
            </Paper>
        </Box>
    );
}
