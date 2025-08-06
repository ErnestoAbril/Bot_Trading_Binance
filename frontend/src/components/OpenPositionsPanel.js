import React, { useState, useEffect } from 'react';
import {
  Box,
  Paper,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  CircularProgress,
  Alert,
  IconButton,
  Tooltip
} from '@mui/material';
import {
  TrendingUp,
  TrendingDown,
  Visibility,
  Refresh
} from '@mui/icons-material';
import { apiService } from '../services/api';

const OpenPositionsPanel = ({ currentPrice }) => {
  const [positions, setPositions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadPositions = async () => {
    try {
      setLoading(true);
      const response = await fetch('http://localhost:8000/api/v1/trading/positions/open');
      const data = await response.json();
      
      if (data.success) {
        setPositions(data.positions);
        setError(null);
      } else {
        setError('Error cargando posiciones');
      }
    } catch (err) {
      console.error('Error loading open positions:', err);
      setError('Error de conexión');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPositions();
    // Reload every 10 seconds
    const interval = setInterval(loadPositions, 10000);
    return () => clearInterval(interval);
  }, []);

  const formatPrice = (price) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0
    }).format(price);
  };

  const getStatusColor = (position) => {
    if (!currentPrice) return 'warning';
    
    const { side, entry_price, stop_loss, take_profit } = position;
    
    if (side === 'buy') {
      if (currentPrice <= stop_loss) return 'error'; // Close to SL
      if (currentPrice >= take_profit) return 'success'; // Close to TP
      if (currentPrice > entry_price) return 'info'; // In profit
    } else {
      if (currentPrice >= stop_loss) return 'error'; // Close to SL
      if (currentPrice <= take_profit) return 'success'; // Close to TP
      if (currentPrice < entry_price) return 'info'; // In profit
    }
    
    return 'warning'; // Waiting/neutral
  };

  const getStatusText = (position) => {
    if (!currentPrice) return 'Esperando';
    
    const { side, entry_price, stop_loss, take_profit } = position;
    
    if (side === 'buy') {
      if (currentPrice <= stop_loss) return 'SL Cerca';
      if (currentPrice >= take_profit) return 'TP Cerca';
      if (currentPrice > entry_price) return 'En Ganancia';
    } else {
      if (currentPrice >= stop_loss) return 'SL Cerca';
      if (currentPrice <= take_profit) return 'TP Cerca';
      if (currentPrice < entry_price) return 'En Ganancia';
    }
    
    return 'Esperando';
  };

  const calculateUnrealizedPnL = (position) => {
    if (!currentPrice) return { pnl: 0, percentage: 0 };
    
    const { side, entry_price, quantity } = position;
    let pnl = 0;
    
    if (side === 'buy') {
      pnl = (currentPrice - entry_price) * quantity;
    } else {
      pnl = (entry_price - currentPrice) * quantity;
    }
    
    const percentage = ((pnl / (entry_price * quantity)) * 100);
    
    return { pnl: pnl, percentage: percentage };
  };

  if (loading) {
    return (
      <Paper sx={{ p: 3 }}>
        <Box display="flex" alignItems="center" justifyContent="center" minHeight={200}>
          <CircularProgress />
          <Typography variant="body1" sx={{ ml: 2 }}>
            Cargando posiciones abiertas...
          </Typography>
        </Box>
      </Paper>
    );
  }

  if (error) {
    return (
      <Paper sx={{ p: 3 }}>
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      </Paper>
    );
  }

  return (
    <Paper sx={{ p: 3 }}>
      <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
        <Typography variant="h6" component="h3">
          📈 Posiciones Abiertas ({positions.length})
        </Typography>
        <Tooltip title="Actualizar">
          <IconButton onClick={loadPositions} size="small">
            <Refresh />
          </IconButton>
        </Tooltip>
      </Box>

      {positions.length === 0 ? (
        <Alert severity="info">
          No tienes posiciones abiertas actualmente
        </Alert>
      ) : (
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell><strong>Posición</strong></TableCell>
                <TableCell><strong>Entrada</strong></TableCell>
                <TableCell><strong>Stop Loss</strong></TableCell>
                <TableCell><strong>Take Profit</strong></TableCell>
                <TableCell><strong>P&L</strong></TableCell>
                <TableCell><strong>Estado</strong></TableCell>
                <TableCell><strong>Acciones</strong></TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {positions.map((position, index) => {
                const unrealizedPnL = calculateUnrealizedPnL(position);
                const statusColor = getStatusColor(position);
                const statusText = getStatusText(position);
                
                return (
                  <TableRow key={position.id} hover>
                    <TableCell>
                      <Box display="flex" alignItems="center">
                        {position.side === 'buy' ? (
                          <TrendingUp color="success" sx={{ mr: 1 }} />
                        ) : (
                          <TrendingDown color="error" sx={{ mr: 1 }} />
                        )}
                        <Typography variant="body2" fontWeight="bold">
                          {position.side.toUpperCase()} #{index + 1}
                        </Typography>
                      </Box>
                    </TableCell>
                    
                    <TableCell>
                      <Typography variant="body2" fontWeight="bold">
                        {formatPrice(position.entry_price)}
                      </Typography>
                    </TableCell>
                    
                    <TableCell>
                      <Typography 
                        variant="body2" 
                        color="error.main"
                        fontWeight="bold"
                      >
                        {formatPrice(position.stop_loss)}
                      </Typography>
                    </TableCell>
                    
                    <TableCell>
                      <Typography 
                        variant="body2" 
                        color="success.main"
                        fontWeight="bold"
                      >
                        {formatPrice(position.take_profit)}
                      </Typography>
                    </TableCell>
                    
                    <TableCell>
                      <Box>
                        <Typography 
                          variant="body2" 
                          color={unrealizedPnL.pnl >= 0 ? 'success.main' : 'error.main'}
                          fontWeight="bold"
                        >
                          {unrealizedPnL.pnl >= 0 ? '+' : ''}{formatPrice(unrealizedPnL.pnl)}
                        </Typography>
                        <Typography 
                          variant="caption" 
                          color={unrealizedPnL.percentage >= 0 ? 'success.main' : 'error.main'}
                        >
                          ({unrealizedPnL.percentage >= 0 ? '+' : ''}{unrealizedPnL.percentage.toFixed(2)}%)
                        </Typography>
                      </Box>
                    </TableCell>
                    
                    <TableCell>
                      <Chip 
                        label={statusText}
                        color={statusColor}
                        size="small"
                        variant="filled"
                      />
                    </TableCell>
                    
                    <TableCell>
                      <Tooltip title="Ver detalles">
                        <IconButton size="small">
                          <Visibility fontSize="small" />
                        </IconButton>
                      </Tooltip>
                    </TableCell>
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>
        </TableContainer>
      )}
      
      {currentPrice && (
        <Box mt={2} p={2} bgcolor="grey.100" borderRadius={1}>
          <Typography variant="body2" color="text.secondary">
            💰 Precio actual BTC: <strong>{formatPrice(currentPrice)}</strong>
          </Typography>
        </Box>
      )}
    </Paper>
  );
};

export default OpenPositionsPanel;
