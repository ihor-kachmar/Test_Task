import React, { useState, useEffect } from 'react';
import {
    Box, Typography, TextField, Button, Paper, Alert, Snackbar,
    Table, TableBody, TableCell, TableContainer, TableHead, TableRow,
    IconButton, Chip, Tooltip, CircularProgress, Fade,
} from '@mui/material';
import ContentCopyIcon from '@mui/icons-material/ContentCopy';
import OpenInNewIcon from '@mui/icons-material/OpenInNew';
import LinkIcon from '@mui/icons-material/Link';
import ShoppingCartIcon from '@mui/icons-material/ShoppingCart';
import { generateLink, getLinks } from '../services/api';
import { useNavigate } from 'react-router-dom';

export default function LinkGenerator() {
    const [url, setUrl] = useState('');
    const [links, setLinks] = useState([]);
    const [loading, setLoading] = useState(false);
    const [fetching, setFetching] = useState(true);
    const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'success' });
    const navigate = useNavigate();

    useEffect(() => {
        loadLinks();
    }, []);

    const loadLinks = async () => {
        try {
            const data = await getLinks();
            setLinks(data);
        } catch (err) {
            console.error('Failed to load links:', err);
        } finally {
            setFetching(false);
        }
    };

    const handleGenerate = async () => {
        if (!url.trim()) return;
        setLoading(true);
        try {
            const link = await generateLink(url.trim());
            setLinks((prev) => [link, ...prev]);
            setUrl('');
            setSnackbar({ open: true, message: `Affiliate link generated for ${link.product_name}!`, severity: 'success' });
        } catch (err) {
            const msg = err.response?.data?.detail || 'Failed to generate link';
            setSnackbar({ open: true, message: msg, severity: 'error' });
        } finally {
            setLoading(false);
        }
    };

    const copyToClipboard = (text) => {
        navigator.clipboard.writeText(text);
        setSnackbar({ open: true, message: 'Copied to clipboard!', severity: 'info' });
    };

    return (
        <Box>
            {/* Header */}
            <Box sx={{ mb: 4 }}>
                <Typography variant="h4" sx={{ mb: 0.5 }}>
                    <Box component="span" sx={{ color: 'primary.main' }}>Affiliate</Box> Link Generator
                </Typography>
                <Typography variant="subtitle1">
                    Paste an Amazon product URL or ASIN to generate a tagged affiliate link
                </Typography>
            </Box>

            {/* Input Section */}
            <Paper sx={{ p: 3, mb: 4, background: 'linear-gradient(135deg, rgba(255,153,0,0.04) 0%, rgba(17,24,39,1) 100%)' }}>
                <Box sx={{ display: 'flex', gap: 2, flexDirection: { xs: 'column', sm: 'row' } }}>
                    <TextField
                        fullWidth
                        placeholder="https://www.amazon.com/dp/B09V3KXJPB or ASIN..."
                        value={url}
                        onChange={(e) => setUrl(e.target.value)}
                        onKeyDown={(e) => e.key === 'Enter' && handleGenerate()}
                        disabled={loading}
                        InputProps={{
                            startAdornment: <LinkIcon sx={{ mr: 1, color: 'text.secondary' }} />,
                        }}
                    />
                    <Button
                        variant="contained"
                        onClick={handleGenerate}
                        disabled={loading || !url.trim()}
                        sx={{ minWidth: 180, height: 56 }}
                        startIcon={loading ? <CircularProgress size={20} color="inherit" /> : <LinkIcon />}
                    >
                        {loading ? 'Generating...' : 'Generate Link'}
                    </Button>
                </Box>
            </Paper>

            {/* Links Table */}
            <Paper>
                <Box sx={{ p: 2.5, borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
                    <Typography variant="h6" sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        Generated Links
                        <Chip label={links.length} size="small" color="primary" sx={{ ml: 1 }} />
                    </Typography>
                </Box>

                {fetching ? (
                    <Box sx={{ p: 6, textAlign: 'center' }}>
                        <CircularProgress sx={{ color: 'primary.main' }} />
                    </Box>
                ) : links.length === 0 ? (
                    <Box sx={{ p: 6, textAlign: 'center' }}>
                        <LinkIcon sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
                        <Typography color="text.secondary">No links generated yet. Paste a URL above to get started!</Typography>
                    </Box>
                ) : (
                    <TableContainer>
                        <Table>
                            <TableHead>
                                <TableRow>
                                    <TableCell>Product</TableCell>
                                    <TableCell>ASIN</TableCell>
                                    <TableCell>Category</TableCell>
                                    <TableCell align="right">Price</TableCell>
                                    <TableCell>Tagged URL</TableCell>
                                    <TableCell align="center">Actions</TableCell>
                                </TableRow>
                            </TableHead>
                            <TableBody>
                                {links.map((link, idx) => (
                                    <Fade in key={link.id} timeout={300 + idx * 100}>
                                        <TableRow hover sx={{ '&:hover': { bgcolor: 'rgba(255,153,0,0.04)' } }}>
                                            <TableCell>
                                                <Typography variant="body2" sx={{ fontWeight: 500, maxWidth: 250, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                                                    {link.product_name || 'Unknown Product'}
                                                </Typography>
                                            </TableCell>
                                            <TableCell>
                                                <Chip label={link.asin} size="small" variant="outlined" sx={{ fontFamily: 'monospace', fontSize: '0.75rem' }} />
                                            </TableCell>
                                            <TableCell>
                                                <Typography variant="body2" color="text.secondary">{link.product_category || 'N/A'}</Typography>
                                            </TableCell>
                                            <TableCell align="right">
                                                <Typography variant="body2" sx={{ fontWeight: 600, color: 'success.main' }}>
                                                    ${link.product_price?.toFixed(2) || '0.00'}
                                                </Typography>
                                            </TableCell>
                                            <TableCell>
                                                <Typography
                                                    variant="body2"
                                                    sx={{
                                                        maxWidth: 220, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap',
                                                        fontFamily: 'monospace', fontSize: '0.75rem', color: 'primary.light',
                                                    }}
                                                >
                                                    {link.tagged_url}
                                                </Typography>
                                            </TableCell>
                                            <TableCell align="center">
                                                <Box sx={{ display: 'flex', gap: 0.5, justifyContent: 'center' }}>
                                                    <Tooltip title="Copy tagged URL">
                                                        <IconButton size="small" onClick={() => copyToClipboard(link.tagged_url)} sx={{ color: 'text.secondary', '&:hover': { color: 'primary.main' } }}>
                                                            <ContentCopyIcon fontSize="small" />
                                                        </IconButton>
                                                    </Tooltip>
                                                    <Tooltip title="Open redirect link">
                                                        <IconButton size="small" component="a" href={link.tagged_url} target="_blank" rel="noopener" sx={{ color: 'text.secondary', '&:hover': { color: 'primary.main' } }}>
                                                            <OpenInNewIcon fontSize="small" />
                                                        </IconButton>
                                                    </Tooltip>
                                                    <Tooltip title="Simulate purchase">
                                                        <IconButton size="small" onClick={() => navigate('/simulate', { state: { link } })} sx={{ color: 'text.secondary', '&:hover': { color: 'success.main' } }}>
                                                            <ShoppingCartIcon fontSize="small" />
                                                        </IconButton>
                                                    </Tooltip>
                                                </Box>
                                            </TableCell>
                                        </TableRow>
                                    </Fade>
                                ))}
                            </TableBody>
                        </Table>
                    </TableContainer>
                )}
            </Paper>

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
