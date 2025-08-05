import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Switch,
  FormControlLabel,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Alert,
  Chip,
  Grid,
  IconButton,
  Tooltip
} from '@mui/material';
import {
  TrendingUp,
  Security,
  AccountBalance,
  Warning,
  Refresh,
  Info
} from '@mui/icons-material';

const TradingModePanel = ({ apiService }) => {
  const [tradingMode, setTradingMode] = useState({
    mode: 'paper_trading',
    paper_trading: true,
    real_trading: false,
    has_credentials: false,
    connected: false,
    paper_balance: { USDT: 10000, BTC: 0 }
  });
  
  const [confirmDialog, setConfirmDialog] = useState({
    open: false,
    action: '',
    title: '',
    message: ''
  });
  
  const [loading, setLoading] = useState(false);
  const [alert, setAlert] = useState({ show: false, type: 'info', message: '' });

  // Cargar estado inicial
  useEffect(() => {
    loadTradingMode();
    // Actualizar cada 30 segundos
    const interval = setInterval(loadTradingMode, 30000);
    return () => clearInterval(interval);
  }, []);

  const loadTradingMode = async () => {
    try {
      const response = await fetch('/api/v1/trading/trading-mode');
      if (response.ok) {
        const data = await response.json();
        setTradingMode(data);
      }
    } catch (error) {
      console.error('Error loading trading mode:', error);
    }
  };

  const showAlert = (type, message) => {
    setAlert({ show: true, type, message });
    setTimeout(() => setAlert({ show: false, type: 'info', message: '' }), 5000);
  };

  const handleToggleRealTrading = (enable) => {
    if (enable) {
      // Activar trading real - Requiere confirmación
      setConfirmDialog({
        open: true,
        action: 'enable_real',
        title: '⚠️ ACTIVAR TRADING REAL',
        message: `
          ADVERTENCIA IMPORTANTE:
          
          Al activar el trading real, el bot comenzará a ejecutar operaciones 
          reales con tu dinero en Binance.
          
          • Las operaciones afectarán tu balance real
          • Puedes perder dinero si el mercado se mueve en contra
          • Asegúrate de tener credenciales API configuradas
          • Revisa los límites de trading y cantidad por operación
          
          ¿Estás seguro de que quieres continuar?
        `
      });
    } else {
      // Desactivar trading real - Confirmar regreso a paper trading
      setConfirmDialog({
        open: true,
        action: 'disable_real',
        title: '📊 Cambiar a Paper Trading',
        message: `
          ¿Cambiar a modo simulación?
          
          • Las próximas operaciones serán simuladas
          • Tu dinero real no se verá afectado
          • Continuarás viendo datos reales del mercado
          • Se usará un balance virtual para las simulaciones
        `
      });
    }
  };

  const executeToggle = async () => {
    setLoading(true);
    setConfirmDialog({ ...confirmDialog, open: false });
    
    try {
      const enable = confirmDialog.action === 'enable_real';
      
      const response = await fetch('/api/v1/trading/toggle-real-trading', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ enable })
      });
      
      const result = await response.json();
      
      if (response.ok) {
        showAlert('success', result.message);
        await loadTradingMode();
      } else {
        showAlert('error', result.detail || 'Error al cambiar modo de trading');
      }
    } catch (error) {
      showAlert('error', 'Error de conexión: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  const resetPaperBalance = async () => {
    setLoading(true);
    try {
      const response = await fetch('/api/v1/trading/reset-paper-balance', {
        method: 'POST'
      });
      
      const result = await response.json();
      
      if (response.ok) {
        showAlert('success', 'Balance de paper trading reseteado');
        await loadTradingMode();
      } else {
        showAlert('error', result.detail || 'Error al resetear balance');
      }
    } catch (error) {
      showAlert('error', 'Error de conexión: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  const getModeColor = (mode) => {
    return mode === 'real_trading' ? 'error' : 'primary';
  };

  const getModeIcon = (mode) => {
    return mode === 'real_trading' ? <Warning /> : <Security />;
  };

  return (
    <Card sx={{ mb: 3 }}>
      <CardContent>
        <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
          <Typography variant="h6" component="h2">
            Control de Trading
          </Typography>
          <Box display="flex" alignItems="center" gap={1}>
            <Tooltip title="Actualizar estado">
              <IconButton onClick={loadTradingMode} size="small">
                <Refresh />
              </IconButton>
            </Tooltip>
            <Chip
              icon={getModeIcon(tradingMode.mode)}
              label={tradingMode.mode === 'real_trading' ? 'TRADING REAL' : 'PAPER TRADING'}
              color={getModeColor(tradingMode.mode)}
              variant="outlined"
            />
          </Box>
        </Box>

        {alert.show && (
          <Alert severity={alert.type} sx={{ mb: 2 }}>
            {alert.message}
          </Alert>
        )}

        <Grid container spacing={2}>
          {/* Estado de conexión */}
          <Grid item xs={12} md={6}>
            <Box display="flex" alignItems="center" gap={1} mb={2}>
              <AccountBalance color={tradingMode.connected ? 'success' : 'error'} />
              <Typography variant="body2">
                Estado: {tradingMode.connected ? '🟢 Conectado a Binance' : '🔴 Desconectado'}
              </Typography>
            </Box>
            
            <Box display="flex" alignItems="center" gap={1} mb={2}>
              <Security color={tradingMode.has_credentials ? 'success' : 'warning'} />
              <Typography variant="body2">
                Credenciales: {tradingMode.has_credentials ? '🔑 Configuradas' : '⚠️ No configuradas'}
              </Typography>
            </Box>
          </Grid>

          {/* Balance Paper Trading */}
          <Grid item xs={12} md={6}>
            <Typography variant="subtitle2" gutterBottom>
              Balance Virtual (Paper Trading)
            </Typography>
            <Typography variant="body2" color="text.secondary">
              USDT: {tradingMode.paper_balance?.USDT?.toLocaleString() || 0}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              BTC: {tradingMode.paper_balance?.BTC?.toFixed(8) || 0}
            </Typography>
            <Button
              size="small"
              variant="outlined"
              onClick={resetPaperBalance}
              disabled={loading}
              sx={{ mt: 1 }}
            >
              Resetear Balance
            </Button>
          </Grid>

          {/* Control principal */}
          <Grid item xs={12}>
            <Box sx={{ 
              p: 2, 
              border: 1, 
              borderColor: tradingMode.real_trading ? 'error.main' : 'primary.main',
              borderRadius: 1,
              bgcolor: theme => theme.palette.mode === 'dark' 
                ? (tradingMode.real_trading ? 'error.dark' : 'primary.dark')
                : (tradingMode.real_trading ? 'error.light' : 'primary.light'),
              opacity: 0.1
            }}>
              <FormControlLabel
                control={
                  <Switch
                    checked={tradingMode.real_trading}
                    onChange={(e) => handleToggleRealTrading(e.target.checked)}
                    disabled={loading}
                    color={tradingMode.real_trading ? 'error' : 'primary'}
                  />
                }
                label={
                  <Box>
                    <Typography variant="subtitle1" component="div">
                      {tradingMode.real_trading ? '🔴 TRADING REAL ACTIVO' : '📊 Paper Trading Activo'}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      {tradingMode.real_trading 
                        ? 'Las operaciones afectan tu cuenta real de Binance'
                        : 'Las operaciones son simuladas, sin riesgo real'
                      }
                    </Typography>
                  </Box>
                }
              />
            </Box>
          </Grid>

          {/* Información adicional */}
          <Grid item xs={12}>
            <Alert severity="info" icon={<Info />}>
              <Typography variant="body2">
                <strong>Importante:</strong> El bot siempre usa datos reales de Binance para el análisis. 
                El modo solo afecta si las operaciones son reales o simuladas.
              </Typography>
            </Alert>
          </Grid>
        </Grid>
      </CardContent>

      {/* Dialog de confirmación */}
      <Dialog
        open={confirmDialog.open}
        onClose={() => setConfirmDialog({ ...confirmDialog, open: false })}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle>{confirmDialog.title}</DialogTitle>
        <DialogContent>
          <Typography component="pre" sx={{ whiteSpace: 'pre-line', fontFamily: 'inherit' }}>
            {confirmDialog.message}
          </Typography>
        </DialogContent>
        <DialogActions>
          <Button 
            onClick={() => setConfirmDialog({ ...confirmDialog, open: false })}
            color="inherit"
          >
            Cancelar
          </Button>
          <Button 
            onClick={executeToggle}
            color={confirmDialog.action === 'enable_real' ? 'error' : 'primary'}
            variant="contained"
            disabled={loading}
          >
            {confirmDialog.action === 'enable_real' ? '⚠️ Activar Trading Real' : '📊 Cambiar a Paper Trading'}
          </Button>
        </DialogActions>
      </Dialog>
    </Card>
  );
};

export default TradingModePanel;
