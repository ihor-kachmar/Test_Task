import React, { useState, useEffect } from 'react';
import {
    Box, Typography, Paper, Button, TextField, Alert, Snackbar,
    Card, CardContent, Chip, Divider, CircularProgress,
    Select, MenuItem, FormControl, InputLabel,
} from '@mui/material';
import ShoppingCartIcon from '@mui/icons-material/ShoppingCart';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import ArrowForwardIcon from '@mui/icons-material/ArrowForward';
import { useLocation, useNavigate } from 'react-router-dom';
import { getLinks, simulateBuy } from '../services/api';

export default function SimulateBuy() {
    const location = useLocation();
    const navigate = useNavigate();
    const [links, setLinks] = useState([]);
    const [selectedLinkId, setSelectedLinkId] = useState('');
    const [selectedLink, setSelectedLink] = useState(null);
    const [quantity, setQuantity] = useState(1);
    const [loading, setLoading] = useState(false);
    const [loadingLinks, setLoadingLinks] = useState(true);
    const [result, setResult] = useState(null);
    const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'success' });

    useEffect(() => {
        loadLinks();
    }, []);

    const loadLinks = async () => {
        try {
            const data = await getLinks();
            setLinks(data);
            // If navigated with state (from LinkGenerator)
            if (location.state?.link) {
                const passedLink = location.state.link;
                setSelectedLinkId(passedLink.id);
                setSelectedLink(passedLink);
            }
        } catch (err) {
            console.error('Failed to load links:', err);
        } finally {
            setLoadingLinks(false);
        }
    };

    const handleLinkChange = (linkId) => {
        setSelectedLinkId(linkId);
        setSelectedLink(links.find((l) => l.id === linkId) || null);
        setResult(null);
    };

    const handleSimulate = async () => {
        if (!selectedLinkId) return;
        setLoading(true);
        setResult(null);
        try {
            const txn = await simulateBuy(selectedLinkId, quantity);
            setResult(txn);
            setSnackbar({ open: true, message: 'Purchase simulated successfully!', severity: 'success' });
        } catch (err) {
            const msg = err.response?.data?.detail || 'Simulation failed';
            setSnackbar({ open: true, message: msg, severity: 'error' });
        } finally {
            setLoading(false);
        }
    };

    return (
        <Box>
            {/* Header */}
            <Box sx={{ mb: 4 }}>
                <Typography variant="h4" sx={{ mb: 0.5 }}>
                    <Box component="span" sx={{ color: 'primary.main' }}>Simulate</Box> Purchase
                </Typography>
                <Typography variant="subtitle1">
                    Simulate a buyer clicking your affiliate link and completing a purchase
                </Typography>
            </Box>

            <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', md: '1fr 1fr' }, gap: 3 }}>
                {/* Left — Configuration */}
                <Paper sx={{ p: 3 }}>
                    <Typography variant="h6" sx={{ mb: 3 }}>Purchase Configuration</Typography>

                    {loadingLinks ? (
                        <Box sx={{ textAlign: 'center', py: 4 }}>
                            <CircularProgress size={32} sx={{ color: 'primary.main' }} />
                        </Box>
                    ) : links.length === 0 ? (
                        <Box sx={{ textAlign: 'center', py: 4 }}>
                            <Typography color="text.secondary" sx={{ mb: 2 }}>No affiliate links available</Typography>
                            <Button variant="outlined" onClick={() => navigate('/')}>Generate a Link First</Button>
                        </Box>
                    ) : (
                        <>
                            <FormControl fullWidth sx={{ mb: 3 }}>
                                <InputLabel>Select Affiliate Link</InputLabel>
                                <Select
                                    value={selectedLinkId}
                                    onChange={(e) => handleLinkChange(e.target.value)}
                                    label="Select Affiliate Link"
                                >
                                    {links.map((link) => (
                                        <MenuItem key={link.id} value={link.id}>
                                            <Box>
                                                <Typography variant="body2" sx={{ fontWeight: 500 }}>
                                                    {link.product_name || link.asin}
                                                </Typography>
                                                <Typography variant="caption" color="text.secondary">
                                                    ${link.product_price?.toFixed(2)} — {link.product_category}
                                                </Typography>
                                            </Box>
                                        </MenuItem>
                                    ))}
                                </Select>
                            </FormControl>

                            <TextField
                                fullWidth
                                type="number"
                                label="Quantity"
                                value={quantity}
                                onChange={(e) => setQuantity(Math.max(1, Math.min(100, parseInt(e.target.value) || 1)))}
                                inputProps={{ min: 1, max: 100 }}
                                sx={{ mb: 3 }}
                            />

                            {selectedLink && (
                                <Card sx={{ mb: 3, bgcolor: 'rgba(255,153,0,0.04)' }}>
                                    <CardContent>
                                        <Typography variant="subtitle2" color="text.secondary" sx={{ mb: 1 }}>Product Preview</Typography>
                                        <Typography variant="body1" sx={{ fontWeight: 600, mb: 0.5 }}>{selectedLink.product_name}</Typography>
                                        <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                                            <Chip label={selectedLink.asin} size="small" variant="outlined" sx={{ fontFamily: 'monospace' }} />
                                            <Chip label={selectedLink.product_category} size="small" sx={{ bgcolor: 'rgba(255,153,0,0.12)', color: 'primary.main' }} />
                                            <Chip label={`$${selectedLink.product_price?.toFixed(2)}`} size="small" sx={{ bgcolor: 'rgba(16,185,129,0.12)', color: 'success.main', fontWeight: 700 }} />
                                        </Box>
                                    </CardContent>
                                </Card>
                            )}

                            <Button
                                variant="contained"
                                fullWidth
                                onClick={handleSimulate}
                                disabled={loading || !selectedLinkId}
                                startIcon={loading ? <CircularProgress size={20} color="inherit" /> : <ShoppingCartIcon />}
                                sx={{ height: 52 }}
                            >
                                {loading ? 'Processing...' : 'Complete Purchase'}
                            </Button>
                        </>
                    )}
                </Paper>

                {/* Right — Result */}
                <Paper sx={{ p: 3 }}>
                    <Typography variant="h6" sx={{ mb: 3 }}>Transaction Result</Typography>

                    {!result ? (
                        <Box sx={{ textAlign: 'center', py: 6 }}>
                            <ShoppingCartIcon sx={{ fontSize: 64, color: 'rgba(255,255,255,0.08)', mb: 2 }} />
                            <Typography color="text.secondary">
                                Select a link and simulate a purchase to see the transaction result
                            </Typography>
                        </Box>
                    ) : (
                        <Box>
                            <Box sx={{ textAlign: 'center', mb: 3 }}>
                                <CheckCircleIcon sx={{ fontSize: 56, color: 'success.main', mb: 1 }} />
                                <Typography variant="h6" sx={{ color: 'success.main', fontWeight: 700 }}>
                                    Purchase Confirmed!
                                </Typography>
                            </Box>

                            <Divider sx={{ my: 2 }} />

                            {[
                                { label: 'Transaction ID', value: result.transaction_id, mono: true },
                                { label: 'Product', value: result.product_name },
                                { label: 'Quantity', value: result.quantity },
                                { label: 'Item Price', value: `$${result.item_price.toFixed(2)}` },
                                { label: 'Total', value: `$${(result.item_price * result.quantity).toFixed(2)}` },
                                { label: 'Commission Rate', value: `${result.commission_rate}%` },
                            ].map((row) => (
                                <Box key={row.label} sx={{ display: 'flex', justifyContent: 'space-between', py: 1.2, borderBottom: '1px solid rgba(255,255,255,0.04)' }}>
                                    <Typography variant="body2" color="text.secondary">{row.label}</Typography>
                                    <Typography variant="body2" sx={{ fontWeight: 600, fontFamily: row.mono ? 'monospace' : 'inherit' }}>
                                        {row.value}
                                    </Typography>
                                </Box>
                            ))}

                            <Box sx={{
                                mt: 3, p: 2.5, borderRadius: 2,
                                background: 'linear-gradient(135deg, rgba(16,185,129,0.12) 0%, rgba(16,185,129,0.04) 100%)',
                                border: '1px solid rgba(16,185,129,0.2)',
                                textAlign: 'center',
                            }}>
                                <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 0.5 }}>
                                    YOUR AFFILIATE INCOME
                                </Typography>
                                <Typography variant="h4" sx={{ color: 'success.main', fontWeight: 800 }}>
                                    ${result.affiliate_income.toFixed(2)}
                                </Typography>
                            </Box>

                            <Button
                                variant="outlined"
                                fullWidth
                                sx={{ mt: 3 }}
                                onClick={() => navigate('/dashboard')}
                                endIcon={<ArrowForwardIcon />}
                            >
                                View in Dashboard
                            </Button>
                        </Box>
                    )}
                </Paper>
            </Box>

            <Snackbar
                open={snackbar.open}
                autoHideDuration={3000}
                onClose={() => setSnackbar((s) => ({ ...s, open: false }))}
                anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
            >
                <Alert severity={snackbar.severity} variant="filled" onClose={() => setSnackbar((s) => ({ ...s, open: false }))}>
                    {snackbar.message}
                </Alert>
            </Snackbar>
        </Box>
    );
}
