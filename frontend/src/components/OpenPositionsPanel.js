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
  Tooltip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button
} from '@mui/material';
import {
  TrendingUp,
  TrendingDown,
  Visibility,
  Refresh,
  Close
} from '@mui/icons-material';

const OpenPositionsPanel = ({ currentPrice }) => {
  const [positions, setPositions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [closingPosition, setClosingPosition] = useState(null);
  const [confirmDialog, setConfirmDialog] = useState({
    open: false,
    position: null
  });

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
    if (price === undefined || price === null || isNaN(price)) return '-';
    const absPrice = Math.abs(price);
    const formatted = new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0
    }).format(absPrice);
    return price < 0 ? `-${formatted}` : formatted;
  };

  const formatPercentage = (value) => {
    if (value === undefined || value === null || isNaN(value)) return '-';
    return `${parseFloat(value).toFixed(2)}%`;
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

  const closePositionManually = async (positionId) => {
    try {
      setClosingPosition(positionId);
      setConfirmDialog({ open: false, position: null });
      
      const response = await fetch(`http://localhost:8000/api/v1/trading/positions/${positionId}/close`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        }
      });
      
      const data = await response.json();
      
      if (response.ok && data.success) {
        // Calcular información de fees
        const totalFees = data.close_result?.total_fees || 0;
        const pnl = data.close_result?.pnl_usdt || 0;
        const pnlAfterFees = pnl; // Ya está descontado en el backend
        
        // Mostrar mensaje de éxito detallado
        alert(`✅ Posición cerrada exitosamente!\n\n📊 Detalles del cierre:\n• Precio de cierre: ${formatPrice(data.close_price)}\n• P&L Bruto: ${pnl >= 0 ? '+' : ''}${formatPrice(Math.abs(pnl))}\n• Total Fees: ${formatPrice(totalFees)} (spread + comisiones)\n• P&L Neto: ${pnlAfterFees >= 0 ? '+' : ''}${formatPrice(Math.abs(pnlAfterFees))}\n• Resultado: ${pnlAfterFees >= 0 ? 'Ganancia' : 'Pérdida'}\n\n💡 Los fees incluyen spread y comisiones de entrada y salida\n¡La posición ha sido cerrada manualmente!`);
        
        // Recargar posiciones inmediatamente
        await loadPositions();
      } else {
        const errorMsg = data.detail || data.message || 'Error desconocido';
        alert(`❌ Error al cerrar posición:\n\n${errorMsg}\n\nPor favor, intenta nuevamente.`);
        console.error('API Error:', data);
      }
    } catch (err) {
      console.error('Network Error closing position:', err);
      alert(`❌ Error de conexión:\n\nNo se pudo conectar con el servidor.\nVerifica que el backend esté funcionando y vuelve a intentar.`);
    } finally {
      setClosingPosition(null);
    }
  };

  const handleClosePositionClick = (position) => {
    setConfirmDialog({
      open: true,
      position: position
    });
  };

  const handleConfirmClose = () => {
    if (confirmDialog.position) {
      closePositionManually(confirmDialog.position.id);
    }
  };

  const handleCancelClose = () => {
    setConfirmDialog({ open: false, position: null });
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
                    <Typography 
                      variant="caption" 
                      color="error.main"
                      display="block"
                    >
                      ({formatPercentage(position.stop_loss_percentage)})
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
                    <Typography 
                      variant="caption" 
                      color="success.main"
                      display="block"
                    >
                      ({formatPercentage(position.take_profit_percentage)})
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
                      <Box display="flex" gap={0.5}>
                        <Tooltip title="Ver detalles">
                          <IconButton size="small" aria-label="Ver detalles de la posición">
                            <Visibility fontSize="small" />
                          </IconButton>
                        </Tooltip>
                        <Tooltip title="Cerrar posición manualmente">
                          <IconButton 
                            size="small" 
                            color="error"
                            aria-label="Cerrar posición manualmente"
                            onClick={() => handleClosePositionClick(position)}
                            disabled={closingPosition === position.id}
                          >
                            {closingPosition === position.id ? (
                              <CircularProgress size={16} />
                            ) : (
                              <Close fontSize="small" />
                            )}
                          </IconButton>
                        </Tooltip>
                      </Box>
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

      {/* Diálogo de confirmación */}
      <Dialog
        open={confirmDialog.open}
        onClose={handleCancelClose}
        aria-labelledby="confirm-close-dialog-title"
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle 
          id="confirm-close-dialog-title" 
          sx={{ 
            display: 'flex', 
            alignItems: 'center',
            justifyContent: 'center',
            color: '#000000', 
            fontWeight: 'bold',
            fontSize: '1.3rem',
            backgroundColor: '#ffecb3',
            borderBottom: '3px solid #ff9800',
            padding: '20px',
            textAlign: 'center'
          }}
        >
          🚨 Confirmar Cierre de Posición
        </DialogTitle>
        <DialogContent sx={{ pt: 3, pb: 3 }}>
          {confirmDialog.position && (
            <>
              <Typography 
                component="div" 
                sx={{ 
                  mb: 3, 
                  color: '#000000', 
                  fontWeight: 'bold', 
                  fontSize: '1.1rem',
                  textAlign: 'center',
                  padding: '16px',
                  backgroundColor: '#e3f2fd',
                  borderRadius: '8px',
                  border: '2px solid #1976d2'
                }}
              >
                ¿Estás seguro de que quieres cerrar esta posición <span style={{color: '#d32f2f'}}>manualmente</span>?
              </Typography>
              
              <Box sx={{ 
                bgcolor: '#ffffff', 
                p: 3, 
                borderRadius: 2, 
                mb: 3, 
                border: '2px solid #333333',
                boxShadow: '0 2px 8px rgba(0,0,0,0.1)'
              }}>
                <Typography 
                  variant="h6" 
                  gutterBottom 
                  sx={{ 
                    color: '#000000', 
                    fontWeight: 'bold',
                    fontSize: '1.2rem',
                    borderBottom: '2px solid #000',
                    paddingBottom: '8px',
                    marginBottom: '16px'
                  }}
                >
                  📊 Detalles de la Posición:
                </Typography>
                <Typography variant="body1" sx={{ color: '#000000', mb: 1, fontSize: '1rem', fontWeight: '500' }}>
                  • <strong style={{color: '#000'}}>Tipo:</strong> <span style={{color: '#1976d2', fontWeight: 'bold'}}>{confirmDialog.position.side.toUpperCase()}</span>
                </Typography>
                <Typography variant="body1" sx={{ color: '#000000', mb: 1, fontSize: '1rem', fontWeight: '500' }}>
                  • <strong style={{color: '#000'}}>Precio de Entrada:</strong> <span style={{color: '#000', fontWeight: 'bold'}}>{formatPrice(confirmDialog.position.entry_price)}</span>
                </Typography>
                <Typography variant="body1" sx={{ color: '#000000', mb: 1, fontSize: '1rem', fontWeight: '500' }}>
                  • <strong style={{color: '#000'}}>Stop Loss:</strong> <span style={{color: '#d32f2f', fontWeight: 'bold'}}>{formatPrice(confirmDialog.position.stop_loss)} ({confirmDialog.position.stop_loss_percentage}%)</span>
                </Typography>
                <Typography variant="body1" sx={{ color: '#000000', mb: 1, fontSize: '1rem', fontWeight: '500' }}>
                  • <strong style={{color: '#000'}}>Take Profit:</strong> <span style={{color: '#2e7d32', fontWeight: 'bold'}}>{formatPrice(confirmDialog.position.take_profit)} ({confirmDialog.position.take_profit_percentage}%)</span>
                </Typography>
                {currentPrice && (
                  <>
                    <Typography variant="body1" sx={{ color: '#000000', mb: 1, fontSize: '1rem', fontWeight: '500' }}>
                      • <strong style={{color: '#000'}}>Precio Actual:</strong> <span style={{color: '#ff9800', fontWeight: 'bold'}}>{formatPrice(currentPrice)}</span>
                    </Typography>
                    <Typography variant="body1" sx={{ color: '#000000', mb: 1, fontSize: '1rem', fontWeight: '500' }}>
                      • <strong style={{color: '#d32f2f'}}>Fees Estimados:</strong> <span style={{color: '#d32f2f', fontWeight: 'bold'}}>
                        {formatPrice((confirmDialog.position.quantity * currentPrice) * 0.0015)} (0.15%)
                      </span>
                    </Typography>
                  </>
                )}
              </Box>

              <Alert 
                severity="warning" 
                sx={{ 
                  mb: 3,
                  fontSize: '1rem',
                  fontWeight: 'bold',
                  '& .MuiAlert-message': {
                    color: '#000000'
                  }
                }}
              >
                ⚠️ <strong>Importante:</strong> La posición se cerrará inmediatamente al precio de mercado actual.
              </Alert>

              <Typography 
                variant="body1" 
                sx={{ 
                  color: '#000000', 
                  fontStyle: 'italic',
                  textAlign: 'center',
                  fontWeight: 'bold',
                  fontSize: '1.1rem',
                  backgroundColor: '#fff3cd',
                  padding: '12px',
                  borderRadius: '6px',
                  border: '1px solid #856404'
                }}
              >
                ⚠️ Esta acción no se puede deshacer.
              </Typography>
            </>
          )}
        </DialogContent>
        <DialogActions sx={{ padding: '20px', justifyContent: 'space-between', backgroundColor: '#f8f9fa' }}>
          <Button 
            onClick={handleCancelClose} 
            color="primary" 
            variant="outlined"
            size="large"
            sx={{ 
              fontWeight: 'bold',
              fontSize: '1rem',
              minWidth: '140px',
              color: '#000',
              borderColor: '#000',
              '&:hover': {
                borderColor: '#333',
                backgroundColor: '#f5f5f5'
              }
            }}
          >
            ❌ Cancelar
          </Button>
          <Button 
            onClick={handleConfirmClose} 
            color="error" 
            variant="contained"
            startIcon={<Close />}
            disabled={closingPosition === confirmDialog.position?.id}
            size="large"
            sx={{
              fontWeight: 'bold',
              fontSize: '1rem',
              minWidth: '180px',
              backgroundColor: '#d32f2f',
              '&:hover': {
                backgroundColor: '#b71c1c'
              }
            }}
          >
            {closingPosition === confirmDialog.position?.id ? (
              <CircularProgress size={20} color="inherit" />
            ) : (
              '✅ CERRAR POSICIÓN'
            )}
          </Button>
        </DialogActions>
      </Dialog>
    </Paper>
  );
};

export default OpenPositionsPanel;
