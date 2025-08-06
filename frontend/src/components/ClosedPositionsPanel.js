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
  CheckCircle,
  Cancel,
  Visibility,
  Refresh
} from '@mui/icons-material';

const ClosedPositionsPanel = () => {
  const [positions, setPositions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [summary, setSummary] = useState(null);

  const loadClosedPositions = async () => {
    try {
      setLoading(true);
      const response = await fetch('http://localhost:8000/api/v1/trading/positions/closed');
      const data = await response.json();
      
      if (data.success) {
        setPositions(data.positions);
        setSummary(data.summary);
        setError(null);
      } else {
        setError('Error cargando posiciones cerradas');
      }
    } catch (err) {
      console.error('Error loading closed positions:', err);
      setError('Error de conexión');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadClosedPositions();
    // Reload every 30 seconds (less frequent than open positions)
    const interval = setInterval(loadClosedPositions, 30000);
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

  const formatDateTime = (dateTime) => {
    if (!dateTime) return 'N/A';
    return new Date(dateTime).toLocaleString('es-ES', {
      day: '2-digit',
      month: '2-digit',
      year: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getResultIcon = (status, pnl) => {
    if (status === 'profit_taken' || pnl > 0) {
      return <CheckCircle color="success" sx={{ mr: 1 }} />;
    } else if (status === 'stopped' || pnl < 0) {
      return <Cancel color="error" sx={{ mr: 1 }} />;
    }
    return null;
  };

  const getStatusText = (status) => {
    switch (status) {
      case 'profit_taken':
        return 'Take Profit';
      case 'stopped':
        return 'Stop Loss';
      case 'closed':
        return 'Cerrado Manual';
      default:
        return status;
    }
  };

  const getStatusColor = (status, pnl) => {
    if (status === 'profit_taken' || pnl > 0) {
      return 'success';
    } else if (status === 'stopped' || pnl < 0) {
      return 'error';
    }
    return 'default';
  };

  if (loading) {
    return (
      <Paper sx={{ p: 3 }}>
        <Box display="flex" alignItems="center" justifyContent="center" minHeight={200}>
          <CircularProgress />
          <Typography variant="body1" sx={{ ml: 2 }}>
            Cargando historial...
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
          📊 Historial de Trades ({positions.length})
        </Typography>
        <Tooltip title="Actualizar">
          <IconButton onClick={loadClosedPositions} size="small">
            <Refresh />
          </IconButton>
        </Tooltip>
      </Box>

      {/* Summary Stats */}
      {summary && (
        <Box mb={3} p={2} bgcolor="grey.50" borderRadius={1}>
          <Box display="flex" gap={4}>
            <Typography variant="body2">
              <strong>Total PnL:</strong> 
              <span style={{ 
                color: summary.total_pnl_usdt >= 0 ? 'green' : 'red',
                marginLeft: '8px'
              }}>
                {formatPrice(summary.total_pnl_usdt)}
              </span>
            </Typography>
            <Typography variant="body2">
              <strong>Ganadores:</strong> {summary.winning_trades}
            </Typography>
            <Typography variant="body2">
              <strong>Perdedores:</strong> {summary.losing_trades}
            </Typography>
            <Typography variant="body2">
              <strong>Win Rate:</strong> {summary.win_rate}%
            </Typography>
          </Box>
        </Box>
      )}

      {positions.length === 0 ? (
        <Alert severity="info">
          Aún no tienes trades completados. Los trades aparecerán aquí cuando se ejecuten Stop Loss o Take Profit.
        </Alert>
      ) : (
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell><strong>Posición</strong></TableCell>
                <TableCell><strong>Entrada</strong></TableCell>
                <TableCell><strong>Salida</strong></TableCell>
                <TableCell><strong>Resultado</strong></TableCell>
                <TableCell><strong>P&L</strong></TableCell>
                <TableCell><strong>Estado</strong></TableCell>
                <TableCell><strong>Fecha Cierre</strong></TableCell>
                <TableCell><strong>Acciones</strong></TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {positions.map((position, index) => {
                const isProfit = position.pnl_usdt > 0;
                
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
                      <Typography variant="body2" fontWeight="bold">
                        {formatPrice(position.exit_price)}
                      </Typography>
                    </TableCell>
                    
                    <TableCell>
                      <Box display="flex" alignItems="center">
                        {getResultIcon(position.status, position.pnl_usdt)}
                        <Typography variant="body2">
                          {isProfit ? 'Ganancia' : 'Pérdida'}
                        </Typography>
                      </Box>
                    </TableCell>
                    
                    <TableCell>
                      <Box>
                        <Typography 
                          variant="body2" 
                          color={isProfit ? 'success.main' : 'error.main'}
                          fontWeight="bold"
                        >
                          {isProfit ? '+' : ''}{formatPrice(position.pnl_usdt)}
                        </Typography>
                        <Typography 
                          variant="caption" 
                          color={isProfit ? 'success.main' : 'error.main'}
                        >
                          ({isProfit ? '+' : ''}{position.pnl_percentage.toFixed(2)}%)
                        </Typography>
                      </Box>
                    </TableCell>
                    
                    <TableCell>
                      <Chip 
                        label={getStatusText(position.status)}
                        color={getStatusColor(position.status, position.pnl_usdt)}
                        size="small"
                        variant="filled"
                      />
                    </TableCell>
                    
                    <TableCell>
                      <Typography variant="body2" color="text.secondary">
                        {formatDateTime(position.exit_time)}
                      </Typography>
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
    </Paper>
  );
};

export default ClosedPositionsPanel;
