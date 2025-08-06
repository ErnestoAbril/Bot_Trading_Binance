import React, { useState, useEffect } from 'react';
import {
  Paper,
  Typography,
  Box,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  Alert,
  IconButton,
  Tooltip,
  LinearProgress,
  Grid,
  Card,
  CardContent,
} from '@mui/material';
import {
  AccountBalance,
  TrendingUp,
  TrendingDown,
  Visibility,
  Schedule,
  PriceCheck,
  Stop,
} from '@mui/icons-material';
import { format } from 'date-fns';
import { es } from 'date-fns/locale';

const OpenPositions = ({ positions, currentPrice }) => {
  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('es-ES', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    }).format(amount || 0);
  };

  const formatTimestamp = (timestamp) => {
    try {
      return format(new Date(timestamp), 'dd/MM HH:mm', { locale: es });
    } catch {
      return 'Fecha inválida';
    }
  };

  const getTradeTypeColor = (side) => {
    return side === 'buy' ? 'success' : 'error';
  };

  const getTradeIcon = (side) => {
    return side === 'buy' ? <TrendingUp fontSize="small" /> : <TrendingDown fontSize="small" />;
  };

  // Calcular PnL actual si tenemos precio actual
  const calculateCurrentPnL = (position, currentPrice) => {
    if (!currentPrice) return { pnl: 0, percentage: 0 };
    
    const entryPrice = position.entry_price;
    const quantity = position.quantity;
    
    if (position.side === 'buy') {
      const pnl = (currentPrice - entryPrice) * quantity;
      const percentage = ((currentPrice - entryPrice) / entryPrice) * 100;
      return { pnl, percentage };
    } else {
      const pnl = (entryPrice - currentPrice) * quantity;
      const percentage = ((entryPrice - currentPrice) / entryPrice) * 100;
      return { pnl, percentage };
    }
  };

  // Calcular distancia a SL/TP
  const calculateDistanceToLevels = (position, currentPrice) => {
    if (!currentPrice) return { slDistance: 0, tpDistance: 0 };
    
    const entryPrice = position.entry_price;
    const slPrice = position.stop_loss;
    const tpPrice = position.take_profit;
    
    if (position.side === 'buy') {
      const slDistance = ((currentPrice - slPrice) / (entryPrice - slPrice)) * 100;
      const tpDistance = ((tpPrice - currentPrice) / (tpPrice - entryPrice)) * 100;
      return { slDistance: Math.max(0, Math.min(100, slDistance)), tpDistance: Math.max(0, Math.min(100, tpDistance)) };
    } else {
      const slDistance = ((slPrice - currentPrice) / (slPrice - entryPrice)) * 100;
      const tpDistance = ((currentPrice - tpPrice) / (entryPrice - tpPrice)) * 100;
      return { slDistance: Math.max(0, Math.min(100, slDistance)), tpDistance: Math.max(0, Math.min(100, tpDistance)) };
    }
  };

  // Calcular resumen
  const summary = positions.reduce((acc, pos) => {
    acc.totalInvested += pos.quantity * pos.entry_price;
    acc.totalFees += pos.fees_paid;
    if (currentPrice) {
      const { pnl } = calculateCurrentPnL(pos, currentPrice);
      acc.unrealizedPnL += pnl;
    }
    return acc;
  }, { totalInvested: 0, totalFees: 0, unrealizedPnL: 0 });

  return (
    <Paper sx={{ p: 2 }}>
      <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
        <AccountBalance sx={{ mr: 1, color: 'primary.main' }} />
        Posiciones Abiertas
        <Chip 
          label={positions.length} 
          color="primary" 
          size="small" 
          sx={{ ml: 1 }}
        />
      </Typography>

      {/* Resumen de posiciones */}
      <Grid container spacing={2} sx={{ mb: 2 }}>
        <Grid item xs={12} md={3}>
          <Card variant="outlined">
            <CardContent sx={{ py: 1.5 }}>
              <Typography variant="caption" color="text.secondary">Total Invertido</Typography>
              <Typography variant="h6" color="primary">
                {formatCurrency(summary.totalInvested)}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={3}>
          <Card variant="outlined">
            <CardContent sx={{ py: 1.5 }}>
              <Typography variant="caption" color="text.secondary">PnL No Realizado</Typography>
              <Typography 
                variant="h6" 
                color={summary.unrealizedPnL >= 0 ? 'success.main' : 'error.main'}
              >
                {formatCurrency(summary.unrealizedPnL)}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={3}>
          <Card variant="outlined">
            <CardContent sx={{ py: 1.5 }}>
              <Typography variant="caption" color="text.secondary">Comisiones Pagadas</Typography>
              <Typography variant="h6">
                {formatCurrency(summary.totalFees)}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={3}>
          <Card variant="outlined">
            <CardContent sx={{ py: 1.5 }}>
              <Typography variant="caption" color="text.secondary">Precio Actual BTC</Typography>
              <Typography variant="h6" color="info.main">
                {currentPrice ? formatCurrency(currentPrice) : 'N/A'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {positions.length === 0 ? (
        <Alert severity="info">
          No hay posiciones abiertas actualmente. El bot abrirá posiciones cuando detecte señales válidas.
        </Alert>
      ) : (
        <TableContainer sx={{ maxHeight: 500 }}>
          <Table stickyHeader size="small">
            <TableHead>
              <TableRow>
                <TableCell>Posición</TableCell>
                <TableCell align="right">Entrada</TableCell>
                <TableCell align="right">Cantidad</TableCell>
                <TableCell align="right">Valor</TableCell>
                <TableCell align="center">SL/TP Progress</TableCell>
                <TableCell align="right">PnL Actual</TableCell>
                <TableCell>Tiempo</TableCell>
                <TableCell align="center">Acciones</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {positions.map((position) => {
                const currentPnL = calculateCurrentPnL(position, currentPrice);
                const distances = calculateDistanceToLevels(position, currentPrice);
                
                return (
                  <TableRow key={position.id}>
                    <TableCell>
                      <Box sx={{ display: 'flex', alignItems: 'center' }}>
                        <Chip
                          icon={getTradeIcon(position.side)}
                          label={position.side.toUpperCase()}
                          color={getTradeTypeColor(position.side)}
                          size="small"
                        />
                        <Typography variant="body2" sx={{ ml: 1 }}>
                          {position.symbol}
                        </Typography>
                      </Box>
                    </TableCell>

                    <TableCell align="right">
                      <Typography variant="body2" fontWeight="bold">
                        {formatCurrency(position.entry_price)}
                      </Typography>
                    </TableCell>

                    <TableCell align="right">
                      <Typography variant="body2">
                        {parseFloat(position.quantity).toFixed(6)}
                      </Typography>
                    </TableCell>

                    <TableCell align="right">
                      <Typography variant="body2" fontWeight="bold">
                        {formatCurrency(position.quantity * position.entry_price)}
                      </Typography>
                    </TableCell>

                    <TableCell align="center">
                      <Box sx={{ width: '100%', minWidth: 100 }}>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
                          <Typography variant="caption" color="error">SL</Typography>
                          <Typography variant="caption" color="success">TP</Typography>
                        </Box>
                        <LinearProgress
                          variant="determinate"
                          value={50} // Punto medio como referencia
                          sx={{
                            height: 8,
                            borderRadius: 1,
                            bgcolor: 'grey.300',
                            '& .MuiLinearProgress-bar': {
                              bgcolor: currentPnL.pnl >= 0 ? 'success.main' : 'error.main'
                            }
                          }}
                        />
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 0.5 }}>
                          <Typography variant="caption" color="text.secondary">
                            {formatCurrency(position.stop_loss)}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            {formatCurrency(position.take_profit)}
                          </Typography>
                        </Box>
                      </Box>
                    </TableCell>

                    <TableCell align="right">
                      <Typography 
                        variant="body2" 
                        fontWeight="bold"
                        color={currentPnL.pnl >= 0 ? 'success.main' : 'error.main'}
                      >
                        {formatCurrency(currentPnL.pnl)}
                      </Typography>
                      <Typography 
                        variant="caption" 
                        color={currentPnL.percentage >= 0 ? 'success.main' : 'error.main'}
                      >
                        ({currentPnL.percentage > 0 ? '+' : ''}{currentPnL.percentage.toFixed(2)}%)
                      </Typography>
                    </TableCell>

                    <TableCell>
                      <Typography variant="caption" color="text.secondary">
                        {formatTimestamp(position.entry_time)}
                      </Typography>
                    </TableCell>

                    <TableCell align="center">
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
    </Paper>
  );
};

export default OpenPositions;
