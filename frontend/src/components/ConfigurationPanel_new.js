import React, { useState, useEffect } from 'react';
import {
  Box,
  Drawer,
  Typography,
  IconButton,
  Divider,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Switch,
  FormControlLabel,
  Button,
  Grid,
  Alert,
  InputAdornment
} from '@mui/material';
import {
  Settings,
  Close,
  ExpandMore,
  TrendingUp,
  Security,
  Tune,
  Save,
  RestorePageSharp as Reset,
  AttachMoney,
  CandlestickChart,
  SwapHoriz
} from '@mui/icons-material';

const ConfigurationPanel = ({ open, onClose, configuration, onConfigurationChange }) => {
  // Estados para todas las configuraciones
  const [config, setConfig] = useState(configuration || {
    // Configuración de Trading
    trading: {
      symbol: 'BTCUSDT',
      quantityType: 'percentage',
      quantityValue: 10,
      maxPositions: 3
    },
    // Risk Management
    risk: {
      takeProfitEnabled: true,
      takeProfitPercentage: 2.0,
      stopLossEnabled: true,
      stopLossPercentage: 1.0,
      maxRiskPerTrade: 5.0,
      maxDailyLoss: 10.0
    },
    // Strategy Parameters
    strategy: {
      selected: 'ema_cross',
      emaShort: 9,
      emaLong: 21,
      rsiPeriod: 14,
      rsiOverbought: 70,
      rsiOversold: 30,
      bbPeriod: 20,
      bbStdDev: 2,
      macdFast: 12,
      macdSlow: 26,
      macdSignal: 9
    },
    // Exchange Settings
    exchange: {
      selected: 'binance',
      apiKey: '',
      apiSecret: '',
      testnet: false
    },
    // Advanced Settings
    advanced: {
      manualMode: false,
      notificationsEnabled: true,
      maxDailyTrades: 10,
      cooldownPeriod: 300,
      maxRetries: 3,
      requestTimeout: 30,
      rateLimitDelay: 1000,
      logLevel: 'INFO',
      enableBacktesting: false,
      paperInitialBalance: 10000
    }
  });

  const [loading, setLoading] = useState(false);
  const [alert, setAlert] = useState({ show: false, type: 'info', message: '' });
  const [unsavedChanges, setUnsavedChanges] = useState(false);

  // Sincronizar con configuración de props
  useEffect(() => {
    if (configuration) {
      // Mapear la configuración plana a la estructura anidada del componente
      setConfig({
        trading: {
          symbol: configuration.symbol || 'BTCUSDT',
          quantityType: configuration.quantity_type || 'percentage',
          quantityValue: configuration.quantity_value || 10,
          maxPositions: configuration.max_positions || 3
        },
        risk: {
          takeProfitEnabled: configuration.take_profit_enabled !== undefined ? configuration.take_profit_enabled : true,
          takeProfitPercentage: configuration.take_profit_percentage || 2.0,
          stopLossEnabled: configuration.stop_loss_enabled !== undefined ? configuration.stop_loss_enabled : true,
          stopLossPercentage: configuration.stop_loss_percentage || 1.0,
          maxRiskPerTrade: 5.0,
          maxDailyLoss: 10.0
        },
        strategy: {
          selected: configuration.strategy || 'ema_cross',
          emaShort: configuration.ema_short || 9,
          emaLong: configuration.ema_long || 21,
          rsiPeriod: configuration.rsi_period || 14,
          rsiOverbought: configuration.rsi_overbought || 70,
          rsiOversold: configuration.rsi_oversold || 30,
          bbPeriod: 20,
          bbStdDev: 2,
          macdFast: 12,
          macdSlow: 26,
          macdSignal: 9
        },
        exchange: {
          selected: configuration.exchange || 'binance',
          apiKey: '',
          apiSecret: '',
          testnet: false
        },
        advanced: {
          manualMode: configuration.manual_mode !== undefined ? configuration.manual_mode : false,
          notificationsEnabled: configuration.notifications_enabled !== undefined ? configuration.notifications_enabled : true,
          maxDailyTrades: configuration.max_daily_trades || 10,
          cooldownPeriod: configuration.cooldown_period || 300,
          maxRetries: 3,
          requestTimeout: 30,
          rateLimitDelay: 1000,
          logLevel: 'INFO',
          enableBacktesting: false,
          paperInitialBalance: 10000
        }
      });
    }
  }, [configuration]);

  const handleConfigChange = (section, field, value) => {
    setConfig(prev => ({
      ...prev,
      [section]: {
        ...prev[section],
        [field]: value
      }
    }));
    setUnsavedChanges(true);
  };

  // Convertir configuración del componente al formato del backend
  const convertToBackendFormat = (config) => {
    return {
      symbol: config.trading.symbol,
      quantity_type: config.trading.quantityType,
      quantity_value: config.trading.quantityValue,
      max_positions: config.trading.maxPositions,
      take_profit_enabled: config.risk.takeProfitEnabled,
      take_profit_percentage: config.risk.takeProfitPercentage,
      stop_loss_enabled: config.risk.stopLossEnabled,
      stop_loss_percentage: config.risk.stopLossPercentage,
      strategy: config.strategy.selected,
      ema_short: config.strategy.emaShort,
      ema_long: config.strategy.emaLong,
      rsi_period: config.strategy.rsiPeriod,
      rsi_overbought: config.strategy.rsiOverbought,
      rsi_oversold: config.strategy.rsiOversold,
      exchange: config.exchange.selected,
      manual_mode: config.advanced.manualMode,
      notifications_enabled: config.advanced.notificationsEnabled,
      max_daily_trades: config.advanced.maxDailyTrades,
      cooldown_period: config.advanced.cooldownPeriod
    };
  };

  const handleSaveConfiguration = async () => {
    try {
      setLoading(true);
      const backendConfig = convertToBackendFormat(config);
      
      // Llamar a la función del componente padre
      if (onConfigurationChange) {
        await onConfigurationChange(backendConfig);
        setAlert({ show: true, type: 'success', message: 'Configuración guardada exitosamente' });
        setUnsavedChanges(false);
      }
    } catch (error) {
      setAlert({ show: true, type: 'error', message: 'Error al guardar configuración: ' + error.message });
    } finally {
      setLoading(false);
    }
  };

  const handleResetConfiguration = async () => {
    if (window.confirm('¿Estás seguro de que quieres resetear toda la configuración a los valores por defecto?')) {
      try {
        setLoading(true);
        
        // Crear configuración por defecto
        const defaultConfig = {
          symbol: 'BTCUSDT',
          quantity_type: 'percentage',
          quantity_value: 10.0,
          max_positions: 3,
          take_profit_enabled: true,
          take_profit_percentage: 2.0,
          stop_loss_enabled: true,
          stop_loss_percentage: 1.0,
          strategy: 'ema_cross',
          ema_short: 9,
          ema_long: 21,
          rsi_period: 14,
          rsi_overbought: 70,
          rsi_oversold: 30,
          exchange: 'binance',
          manual_mode: false,
          notifications_enabled: true,
          max_daily_trades: 10,
          cooldown_period: 300
        };

        // Llamar a la función del componente padre
        if (onConfigurationChange) {
          await onConfigurationChange(defaultConfig);
          setAlert({ show: true, type: 'success', message: 'Configuración reseteada a valores por defecto' });
          setUnsavedChanges(false);
        }
      } catch (error) {
        setAlert({ show: true, type: 'error', message: 'Error al resetear configuración: ' + error.message });
      } finally {
        setLoading(false);
      }
    }
  };

  return (
    <Drawer
      anchor="right"
      open={open}
      onClose={onClose}
      sx={{
        '& .MuiDrawer-paper': {
          width: { xs: '100%', sm: 600, md: 700 },
          maxWidth: '90vw'
        }
      }}
    >
      <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
        {/* Header */}
        <Box sx={{ 
          display: 'flex', 
          alignItems: 'center', 
          p: 2, 
          borderBottom: 1, 
          borderColor: 'divider',
          bgcolor: 'primary.main',
          color: 'primary.contrastText'
        }}>
          <Settings sx={{ mr: 2 }} />
          <Typography variant="h6" sx={{ flexGrow: 1 }}>
            Configuración del Bot
          </Typography>
          <IconButton onClick={onClose} sx={{ color: 'inherit' }}>
            <Close />
          </IconButton>
        </Box>

        {/* Content */}
        <Box sx={{ flexGrow: 1, overflow: 'auto', p: 2 }}>
          {/* Trading Settings */}
          <Accordion defaultExpanded>
            <AccordionSummary expandIcon={<ExpandMore />}>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <TrendingUp sx={{ mr: 1, color: 'success.main' }} />
                <Typography variant="h6">Configuración de Trading</Typography>
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <Grid container spacing={3}>
                <Grid item xs={12} sm={6}>
                  <FormControl fullWidth>
                    <InputLabel>Símbolo</InputLabel>
                    <Select
                      value={config.trading.symbol}
                      label="Símbolo"
                      onChange={(e) => handleConfigChange('trading', 'symbol', e.target.value)}
                    >
                      <MenuItem value="BTCUSDT">BTC/USDT</MenuItem>
                      <MenuItem value="ETHUSDT">ETH/USDT</MenuItem>
                      <MenuItem value="BNBUSDT">BNB/USDT</MenuItem>
                      <MenuItem value="ADAUSDT">ADA/USDT</MenuItem>
                    </Select>
                  </FormControl>
                </Grid>

                <Grid item xs={12} sm={6}>
                  <FormControl fullWidth>
                    <InputLabel>Tipo de Cantidad</InputLabel>
                    <Select
                      value={config.trading.quantityType}
                      label="Tipo de Cantidad"
                      onChange={(e) => handleConfigChange('trading', 'quantityType', e.target.value)}
                    >
                      <MenuItem value="percentage">Porcentaje</MenuItem>
                      <MenuItem value="fixed">Cantidad Fija</MenuItem>
                    </Select>
                  </FormControl>
                </Grid>

                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Valor de Cantidad"
                    type="number"
                    value={config.trading.quantityValue}
                    onChange={(e) => handleConfigChange('trading', 'quantityValue', parseFloat(e.target.value))}
                    InputProps={{
                      endAdornment: <InputAdornment position="end">
                        {config.trading.quantityType === 'percentage' ? '%' : 'USDT'}
                      </InputAdornment>
                    }}
                  />
                </Grid>

                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Posiciones Máximas"
                    type="number"
                    value={config.trading.maxPositions}
                    onChange={(e) => handleConfigChange('trading', 'maxPositions', parseInt(e.target.value))}
                  />
                </Grid>
              </Grid>
            </AccordionDetails>
          </Accordion>

          {/* Risk Management */}
          <Accordion>
            <AccordionSummary expandIcon={<ExpandMore />}>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Security sx={{ mr: 1, color: 'warning.main' }} />
                <Typography variant="h6">Gestión de Riesgo</Typography>
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <Grid container spacing={3}>
                <Grid item xs={12} sm={6}>
                  <FormControlLabel
                    control={
                      <Switch
                        checked={config.risk.takeProfitEnabled}
                        onChange={(e) => handleConfigChange('risk', 'takeProfitEnabled', e.target.checked)}
                      />
                    }
                    label="Activar Take Profit"
                  />
                </Grid>

                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Take Profit (%)"
                    type="number"
                    value={config.risk.takeProfitPercentage}
                    onChange={(e) => handleConfigChange('risk', 'takeProfitPercentage', parseFloat(e.target.value))}
                    disabled={!config.risk.takeProfitEnabled}
                    InputProps={{
                      endAdornment: <InputAdornment position="end">%</InputAdornment>
                    }}
                  />
                </Grid>

                <Grid item xs={12} sm={6}>
                  <FormControlLabel
                    control={
                      <Switch
                        checked={config.risk.stopLossEnabled}
                        onChange={(e) => handleConfigChange('risk', 'stopLossEnabled', e.target.checked)}
                      />
                    }
                    label="Activar Stop Loss"
                  />
                </Grid>

                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Stop Loss (%)"
                    type="number"
                    value={config.risk.stopLossPercentage}
                    onChange={(e) => handleConfigChange('risk', 'stopLossPercentage', parseFloat(e.target.value))}
                    disabled={!config.risk.stopLossEnabled}
                    InputProps={{
                      endAdornment: <InputAdornment position="end">%</InputAdornment>
                    }}
                  />
                </Grid>
              </Grid>
            </AccordionDetails>
          </Accordion>

          {/* Strategy Parameters */}
          <Accordion>
            <AccordionSummary expandIcon={<ExpandMore />}>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <CandlestickChart sx={{ mr: 1, color: 'info.main' }} />
                <Typography variant="h6">Parámetros de Estrategia</Typography>
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <Grid container spacing={3}>
                <Grid item xs={12}>
                  <FormControl fullWidth>
                    <InputLabel>Estrategia</InputLabel>
                    <Select
                      value={config.strategy.selected}
                      label="Estrategia"
                      onChange={(e) => handleConfigChange('strategy', 'selected', e.target.value)}
                    >
                      <MenuItem value="ema_cross">EMA Cross</MenuItem>
                      <MenuItem value="rsi_oversold">RSI Mean Reversion</MenuItem>
                      <MenuItem value="combined">Combined Strategy</MenuItem>
                    </Select>
                  </FormControl>
                </Grid>

                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="EMA Corto"
                    type="number"
                    value={config.strategy.emaShort}
                    onChange={(e) => handleConfigChange('strategy', 'emaShort', parseInt(e.target.value))}
                  />
                </Grid>

                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="EMA Largo"
                    type="number"
                    value={config.strategy.emaLong}
                    onChange={(e) => handleConfigChange('strategy', 'emaLong', parseInt(e.target.value))}
                  />
                </Grid>

                <Grid item xs={12} sm={4}>
                  <TextField
                    fullWidth
                    label="Período RSI"
                    type="number"
                    value={config.strategy.rsiPeriod}
                    onChange={(e) => handleConfigChange('strategy', 'rsiPeriod', parseInt(e.target.value))}
                  />
                </Grid>

                <Grid item xs={12} sm={4}>
                  <TextField
                    fullWidth
                    label="RSI Sobrecompra"
                    type="number"
                    value={config.strategy.rsiOverbought}
                    onChange={(e) => handleConfigChange('strategy', 'rsiOverbought', parseInt(e.target.value))}
                  />
                </Grid>

                <Grid item xs={12} sm={4}>
                  <TextField
                    fullWidth
                    label="RSI Sobreventa"
                    type="number"
                    value={config.strategy.rsiOversold}
                    onChange={(e) => handleConfigChange('strategy', 'rsiOversold', parseInt(e.target.value))}
                  />
                </Grid>
              </Grid>
            </AccordionDetails>
          </Accordion>

          {/* Exchange Settings */}
          <Accordion>
            <AccordionSummary expandIcon={<ExpandMore />}>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <SwapHoriz sx={{ mr: 1, color: 'secondary.main' }} />
                <Typography variant="h6">Configuración de Exchange</Typography>
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <Grid container spacing={3}>
                <Grid item xs={12}>
                  <FormControl fullWidth>
                    <InputLabel>Exchange</InputLabel>
                    <Select
                      value={config.exchange.selected}
                      label="Exchange"
                      onChange={(e) => handleConfigChange('exchange', 'selected', e.target.value)}
                    >
                      <MenuItem value="binance">Binance</MenuItem>
                    </Select>
                  </FormControl>
                </Grid>
              </Grid>
            </AccordionDetails>
          </Accordion>

          {/* Advanced Settings */}
          <Accordion>
            <AccordionSummary expandIcon={<ExpandMore />}>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Tune sx={{ mr: 1, color: 'text.secondary' }} />
                <Typography variant="h6">Configuración Avanzada</Typography>
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <Grid container spacing={3}>
                <Grid item xs={12} sm={6}>
                  <FormControlLabel
                    control={
                      <Switch
                        checked={config.advanced.manualMode}
                        onChange={(e) => handleConfigChange('advanced', 'manualMode', e.target.checked)}
                      />
                    }
                    label="Modo Manual"
                  />
                </Grid>

                <Grid item xs={12} sm={6}>
                  <FormControlLabel
                    control={
                      <Switch
                        checked={config.advanced.notificationsEnabled}
                        onChange={(e) => handleConfigChange('advanced', 'notificationsEnabled', e.target.checked)}
                      />
                    }
                    label="Notificaciones"
                  />
                </Grid>

                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Máx. Trades Diarios"
                    type="number"
                    value={config.advanced.maxDailyTrades}
                    onChange={(e) => handleConfigChange('advanced', 'maxDailyTrades', parseInt(e.target.value))}
                  />
                </Grid>

                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Período de Espera (s)"
                    type="number"
                    value={config.advanced.cooldownPeriod}
                    onChange={(e) => handleConfigChange('advanced', 'cooldownPeriod', parseInt(e.target.value))}
                  />
                </Grid>
              </Grid>
            </AccordionDetails>
          </Accordion>

          {/* Botones de Acción */}
          <Box sx={{ p: 3, borderTop: 1, borderColor: 'divider', mt: 2 }}>
            <Grid container spacing={2}>
              <Grid item xs={12}>
                {alert.show && (
                  <Alert 
                    severity={alert.type} 
                    onClose={() => setAlert({ show: false, type: 'info', message: '' })}
                    sx={{ mb: 2 }}
                  >
                    {alert.message}
                  </Alert>
                )}
              </Grid>
              
              <Grid item xs={12} sm={6}>
                <Button
                  fullWidth
                  variant="contained"
                  color="primary"
                  startIcon={<Save />}
                  onClick={handleSaveConfiguration}
                  disabled={loading || !unsavedChanges}
                  sx={{ py: 1.2 }}
                >
                  {loading ? 'Guardando...' : 'Guardar Configuración'}
                </Button>
              </Grid>
              
              <Grid item xs={12} sm={6}>
                <Button
                  fullWidth
                  variant="outlined"
                  color="secondary"
                  startIcon={<Reset />}
                  onClick={handleResetConfiguration}
                  disabled={loading}
                  sx={{ py: 1.2 }}
                >
                  Resetear
                </Button>
              </Grid>

              {unsavedChanges && (
                <Grid item xs={12}>
                  <Alert severity="warning" sx={{ mt: 1 }}>
                    <Typography variant="body2">
                      Tienes cambios sin guardar. Recuerda guardar tu configuración.
                    </Typography>
                  </Alert>
                </Grid>
              )}
            </Grid>
          </Box>
        </Box>
      </Box>
    </Drawer>
  );
};

export default ConfigurationPanel;
