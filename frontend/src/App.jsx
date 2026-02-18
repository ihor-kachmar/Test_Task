import React, { useState } from 'react';
import { Routes, Route, useNavigate, useLocation } from 'react-router-dom';
import {
    Box, Drawer, List, ListItemButton, ListItemIcon, ListItemText,
    AppBar, Toolbar, Typography, IconButton, Chip,
} from '@mui/material';
import LinkIcon from '@mui/icons-material/Link';
import PercentIcon from '@mui/icons-material/Percent';
import DashboardIcon from '@mui/icons-material/Dashboard';
import ShoppingCartIcon from '@mui/icons-material/ShoppingCart';
import MenuIcon from '@mui/icons-material/Menu';

import LinkGenerator from './views/LinkGenerator';
import CommissionRates from './views/CommissionRates';
import Dashboard from './views/Dashboard';
import SimulateBuy from './views/SimulateBuy';

const DRAWER_WIDTH = 260;

const NAV_ITEMS = [
    { path: '/', label: 'Link Generator', icon: <LinkIcon /> },
    { path: '/rates', label: 'Commission Rates', icon: <PercentIcon /> },
    { path: '/simulate', label: 'Simulate Purchase', icon: <ShoppingCartIcon /> },
    { path: '/dashboard', label: 'Dashboard', icon: <DashboardIcon /> },
];

export default function App() {
    const navigate = useNavigate();
    const location = useLocation();
    const [mobileOpen, setMobileOpen] = useState(false);

    const drawer = (
        <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
            {/* Logo */}
            <Box sx={{ p: 3, display: 'flex', alignItems: 'center', gap: 1.5 }}>
                <Box
                    sx={{
                        width: 40, height: 40, borderRadius: 2,
                        background: 'linear-gradient(135deg, #FF9900, #FFB84D)',
                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                        fontWeight: 900, fontSize: 18, color: '#000',
                    }}
                >
                    A
                </Box>
                <Box>
                    <Typography variant="subtitle2" sx={{ fontWeight: 700, color: '#F3F4F6', lineHeight: 1.2 }}>
                        Amazon Affiliate
                    </Typography>
                    <Typography variant="caption" sx={{ color: '#6B7280', fontSize: '0.7rem' }}>
                        Automation System
                    </Typography>
                </Box>
            </Box>

            {/* Navigation */}
            <List sx={{ px: 1.5, flex: 1 }}>
                {NAV_ITEMS.map((item) => {
                    const active = location.pathname === item.path;
                    return (
                        <ListItemButton
                            key={item.path}
                            onClick={() => { navigate(item.path); setMobileOpen(false); }}
                            sx={{
                                mb: 0.5, borderRadius: 2,
                                bgcolor: active ? 'rgba(255, 153, 0, 0.12)' : 'transparent',
                                color: active ? '#FF9900' : '#9CA3AF',
                                '&:hover': {
                                    bgcolor: active ? 'rgba(255, 153, 0, 0.16)' : 'rgba(255, 255, 255, 0.04)',
                                },
                                transition: 'all 0.2s ease',
                            }}
                        >
                            <ListItemIcon sx={{ color: 'inherit', minWidth: 36 }}>
                                {item.icon}
                            </ListItemIcon>
                            <ListItemText
                                primary={item.label}
                                primaryTypographyProps={{ fontSize: '0.875rem', fontWeight: active ? 600 : 400 }}
                            />
                            {active && (
                                <Box sx={{ width: 4, height: 20, borderRadius: 4, bgcolor: '#FF9900' }} />
                            )}
                        </ListItemButton>
                    );
                })}
            </List>

            {/* Footer */}
            <Box sx={{ p: 2, borderTop: '1px solid rgba(255,255,255,0.06)' }}>
                <Chip
                    label="Mock Mode"
                    size="small"
                    sx={{
                        bgcolor: 'rgba(16, 185, 129, 0.15)',
                        color: '#10B981',
                        fontWeight: 600,
                        fontSize: '0.7rem',
                    }}
                />
            </Box>
        </Box>
    );

    return (
        <Box sx={{ display: 'flex', minHeight: '100vh', bgcolor: 'background.default' }}>
            {/* Mobile AppBar */}
            <AppBar
                position="fixed"
                sx={{
                    display: { md: 'none' },
                    bgcolor: 'background.paper',
                    borderBottom: '1px solid rgba(255,255,255,0.06)',
                }}
                elevation={0}
            >
                <Toolbar>
                    <IconButton color="inherit" edge="start" onClick={() => setMobileOpen(true)}>
                        <MenuIcon />
                    </IconButton>
                    <Typography variant="h6" sx={{ ml: 1, fontWeight: 700 }}>
                        Amazon Affiliate
                    </Typography>
                </Toolbar>
            </AppBar>

            {/* Sidebar — mobile */}
            <Drawer
                variant="temporary"
                open={mobileOpen}
                onClose={() => setMobileOpen(false)}
                sx={{
                    display: { xs: 'block', md: 'none' },
                    '& .MuiDrawer-paper': {
                        width: DRAWER_WIDTH,
                        bgcolor: 'background.paper',
                        borderRight: '1px solid rgba(255,255,255,0.06)',
                    },
                }}
            >
                {drawer}
            </Drawer>

            {/* Sidebar — desktop */}
            <Drawer
                variant="permanent"
                sx={{
                    display: { xs: 'none', md: 'block' },
                    '& .MuiDrawer-paper': {
                        width: DRAWER_WIDTH,
                        bgcolor: 'background.paper',
                        borderRight: '1px solid rgba(255,255,255,0.06)',
                    },
                }}
            >
                {drawer}
            </Drawer>

            {/* Main content */}
            <Box
                component="main"
                sx={{
                    flexGrow: 1,
                    p: { xs: 2, md: 4 },
                    pt: { xs: 10, md: 4 },
                    ml: { xs: 0, md: `${DRAWER_WIDTH}px` },
                    maxWidth: 1200,
                    width: { xs: '100%', md: `calc(100% - ${DRAWER_WIDTH}px)` },
                }}
            >
                <Routes>
                    <Route path="/" element={<LinkGenerator />} />
                    <Route path="/rates" element={<CommissionRates />} />
                    <Route path="/simulate" element={<SimulateBuy />} />
                    <Route path="/dashboard" element={<Dashboard />} />
                </Routes>
            </Box>
        </Box>
    );
}
