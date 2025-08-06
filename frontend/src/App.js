import React, { useState, useEffect } from 'react';
import {
  Box,
  Container,
  Grid,
  Paper,
  Typography,
  AppBar,
  Toolbar,
  Button,
  Switch,
  FormControlLabel,
  Alert,
  Chip,
  IconButton,
  Drawer,
  List,
  ListItem,
  ListItemText,
} from '@mui/material';
import {
  PlayArrow,
  Stop,
  Settings,
  AccountBalance,
  ShowChart,
  Menu as MenuIcon,
} from '@mui/icons-material';

import TradingChart from './components/TradingChart';
import SignalsPanel from './components/SignalsPanel';
import PortfolioPanel from './components/PortfolioPanel';
import TradesHistory from './components/TradesHistory';
import OpenPositionsPanel from './components/OpenPositionsPanel';
import ClosedPositionsPanel from './components/ClosedPositionsPanel';
import TradingModePanel from './components/TradingModePanel';
import ConfigurationPanel from './components/ConfigurationPanel';
import MarketAnalysisPanel from './components/MarketAnalysisPanel';
import configurationService from './services/configurationService';
import { apiService } from './services/api';
import { useWebSocket } from './services/websocket';

function App() {
  const [botStatus, setBotStatus] = useState({
    status: 'inactive',
    auto_trading: false,
    portfolio: null,
    statistics: null
  });
  const [currentPrice, setCurrentPrice] = useState(null);
  const [marketData, setMarketData] = useState(null);
  const [marketAnalysis, setMarketAnalysis] = useState(null);
  const [signals, setSignals] = useState([]);
  const [trades, setTrades] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [configPanelOpen, setConfigPanelOpen] = useState(false);
  const [loading, setLoading] = useState(true);
  
  // Configuration state
  const [configuration, setConfiguration] = useState({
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
  });

  // WebSocket connection for real-time data
  const { isConnected, lastMessage } = useWebSocket('ws://localhost:8000/ws');

  // Load initial data
  useEffect(() => {
    loadInitialData();
  }, []);

  // Handle WebSocket messages
  useEffect(() => {
    if (lastMessage) {
      handleWebSocketMessage(lastMessage);
    }
  }, [lastMessage]);

  const loadInitialData = async () => {
    try {
      setLoading(true);
      
      // Load bot status
      const status = await apiService.getTradingStatus();
      setBotStatus(status);

      // Load signals
      const signalsData = await apiService.getRecentSignals();
      setSignals(signalsData.signals || []);

      // Load trades
      const tradesData = await apiService.getTradesHistory();
      setTrades(tradesData.trades || []);

      // Load current price
      const priceData = await apiService.getCurrentPrice('BTCUSDT');
      setCurrentPrice(priceData.price);

      // Load initial market analysis
      try {
        const analysisResponse = await fetch('http://localhost:8000/api/v1/signals/current-analysis');
        const analysisData = await analysisResponse.json();
        setMarketAnalysis(analysisData.analysis);
        console.log('Initial market analysis loaded:', analysisData.analysis);
      } catch (analysisError) {
        console.error('Error loading initial market analysis:', analysisError);
      }

      // Load configuration
      try {
        const configData = await configurationService.getConfiguration();
        setConfiguration(configData);
        console.log('Configuration loaded:', configData);
      } catch (configError) {
        console.error('Error loading configuration:', configError);
        addAlert('Error al cargar configuración, usando valores por defecto', 'warning');
      }

    } catch (error) {
      console.error('Error loading initial data:', error);
      addAlert('Error cargando datos iniciales', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleWebSocketMessage = (message) => {
    const data = JSON.parse(message.data);
    console.log('WebSocket message received:', data);
    
    switch (data.type) {
      case 'market_data':
        setMarketData(data.data);
        setCurrentPrice(data.data.price);
        break;
      
      case 'market_analysis':
        console.log('📊 Market analysis received:', data.analysis);
        console.log('🕐 Timestamp:', new Date().toLocaleTimeString(), '- Trend:', data.analysis?.trend, '- Price:', data.analysis?.current_price);
        setMarketAnalysis(data.analysis);
        break;
      
      case 'trading_signal':
        setSignals(prev => [data.signal, ...prev.slice(0, 19)]);
        addAlert(
          `Nueva señal: ${data.signal.type} - ${data.signal.symbol}`,
          data.signal.type === 'BUY' ? 'success' : 'warning'
        );
        break;
      
      case 'trade_executed':
        setTrades(prev => [data.trade, ...prev.slice(0, 49)]);
        addAlert(
          `Trade ejecutado: ${data.trade.type} - ${data.trade.symbol}`,
          'info'
        );
        break;
      
      default:
        break;
    }
  };

  const addAlert = (message, severity = 'info') => {
    const alert = {
      id: Date.now(),
      message,
      severity,
      timestamp: new Date()
    };
    setAlerts(prev => [alert, ...prev.slice(0, 4)]);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
      setAlerts(prev => prev.filter(a => a.id !== alert.id));
    }, 5000);
  };

  const handleStartStop = async () => {
    try {
      if (botStatus.status === 'active') {
        await apiService.stopTrading();
        setBotStatus(prev => ({ ...prev, status: 'inactive' }));
        addAlert('Bot detenido', 'info');
      } else {
        await apiService.startTrading();
        setBotStatus(prev => ({ ...prev, status: 'active' }));
        addAlert('Bot iniciado', 'success');
      }
    } catch (error) {
      console.error('Error toggling bot:', error);
      addAlert('Error al cambiar estado del bot', 'error');
    }
  };

  const handleAutoTradingToggle = async () => {
    try {
      const result = await apiService.toggleAutoTrading();
      setBotStatus(prev => ({ ...prev, auto_trading: result.auto_trading }));
      addAlert(
        `Trading automático ${result.auto_trading ? 'activado' : 'desactivado'}`,
        'info'
      );
    } catch (error) {
      console.error('Error toggling auto trading:', error);
      addAlert('Error al cambiar trading automático', 'error');
    }
  };

  // Handle configuration changes
  const handleConfigurationChange = async (newConfig) => {
    try {
      // Update local state immediately for better UX
      setConfiguration(newConfig);
      
      // Save to backend
      const result = await configurationService.updateConfiguration(newConfig);
      console.log('Configuration saved:', result);
      addAlert('Configuración guardada correctamente', 'success');
      
    } catch (error) {
      console.error('Error saving configuration:', error);
      addAlert('Error al guardar configuración: ' + error.message, 'error');
      
      // Revert local state on error
      try {
        const currentConfig = await configurationService.getConfiguration();
        setConfiguration(currentConfig);
      } catch (revertError) {
        console.error('Error reverting configuration:', revertError);
      }
    }
  };

  const menuItems = [
    { text: 'Dashboard', icon: <ShowChart /> },
    { text: 'Portfolio', icon: <AccountBalance /> },
    { text: 'Configuración', icon: <Settings /> },
  ];

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="100vh">
        <Typography>Cargando Trading Bot...</Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ flexGrow: 1 }}>
      {/* App Bar */}
      <AppBar position="static" sx={{ backgroundColor: '#1976d2' }}>
        <Toolbar>
          <IconButton
            edge="start"
            color="inherit"
            aria-label="menu"
            onClick={() => setDrawerOpen(true)}
          >
            <MenuIcon />
          </IconButton>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            Advanced Trading Bot - EMA Cross Strategy
          </Typography>
          
          {/* Connection Status */}
          <Chip
            label={isConnected ? 'Conectado' : 'Desconectado'}
            color={isConnected ? 'success' : 'error'}
            size="small"
            sx={{ mr: 2 }}
          />
          
          {/* Current Price */}
          {currentPrice && (
            <Chip
              label={`BTC: $${currentPrice.toFixed(2)}`}
              color="primary"
              size="small"
              sx={{ mr: 2 }}
            />
          )}
          
          {/* Configuration Button */}
          <IconButton
            color="inherit"
            onClick={() => setConfigPanelOpen(true)}
            sx={{ mr: 1 }}
          >
            <Settings />
          </IconButton>
          
          {/* Bot Status */}
          <Chip
            label={botStatus.status === 'active' ? 'Activo' : 'Inactivo'}
            color={botStatus.status === 'active' ? 'success' : 'default'}
            size="small"
          />
        </Toolbar>
      </AppBar>

      {/* Side Drawer */}
      <Drawer
        anchor="left"
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
      >
        <Box sx={{ width: 250 }}>
          <List>
            {menuItems.map((item, index) => (
              <ListItem button key={index}>
                {item.icon}
                <ListItemText primary={item.text} sx={{ ml: 2 }} />
              </ListItem>
            ))}
          </List>
        </Box>
      </Drawer>

      <Container maxWidth="xl" sx={{ mt: 2 }}>
        {/* Alerts */}
        <Box sx={{ mb: 2 }}>
          {alerts.map(alert => (
            <Alert key={alert.id} severity={alert.severity} sx={{ mb: 1 }}>
              {alert.message}
            </Alert>
          ))}
        </Box>

        {/* Trading Mode Control Panel */}
        <TradingModePanel apiService={apiService} />

        {/* Control Panel */}
        <Paper sx={{ p: 2, mb: 3 }}>
          <Grid container spacing={2} alignItems="center">
            <Grid item>
              <Button
                variant="contained"
                color={botStatus.status === 'active' ? 'error' : 'success'}
                startIcon={botStatus.status === 'active' ? <Stop /> : <PlayArrow />}
                onClick={handleStartStop}
              >
                {botStatus.status === 'active' ? 'Detener Bot' : 'Iniciar Bot'}
              </Button>
            </Grid>
            <Grid item>
              <FormControlLabel
                control={
                  <Switch
                    checked={botStatus.auto_trading}
                    onChange={handleAutoTradingToggle}
                    disabled={botStatus.status !== 'active'}
                  />
                }
                label="Trading Automático"
              />
            </Grid>
            <Grid item xs>
              <Typography variant="body2" color="text.secondary">
                {botStatus.status === 'active' 
                  ? '🟢 Bot ejecutándose - Monitoreando señales EMA Cross'
                  : '🔴 Bot detenido - Configurar y iniciar para comenzar'
                }
              </Typography>
            </Grid>
          </Grid>
        </Paper>

        {/* Main Dashboard */}
        <Grid container spacing={3}>
          {/* Trading Chart */}
          <Grid item xs={12} lg={8}>
            <Paper sx={{ p: 2, height: 500 }}>
              <Typography variant="h6" gutterBottom>
                Gráfico de Trading - BTCUSDT
              </Typography>
              <TradingChart 
                symbol="BTCUSDT" 
                marketData={marketData}
                signals={signals}
                configuration={configuration}
              />
            </Paper>
          </Grid>

          {/* Portfolio Panel */}
          <Grid item xs={12} lg={4}>
            <PortfolioPanel 
              portfolio={botStatus.portfolio}
              statistics={botStatus.statistics}
              autoTrading={botStatus.auto_trading}
            />
          </Grid>

          {/* Signals Panel */}
          <Grid item xs={12} md={6}>
            <SignalsPanel signals={signals} />
          </Grid>

          {/* Market Analysis Panel */}
          <Grid item xs={12} md={6}>
            <MarketAnalysisPanel 
              configuration={configuration}
              marketAnalysis={marketAnalysis}
            />
          </Grid>

          {/* Open Positions */}
          <Grid item xs={12}>
            <OpenPositionsPanel currentPrice={currentPrice} />
          </Grid>

          {/* Closed Positions History */}
          <Grid item xs={12}>
            <ClosedPositionsPanel />
          </Grid>
        </Grid>
      </Container>

      {/* Configuration Panel */}
      <ConfigurationPanel 
        open={configPanelOpen}
        onClose={() => setConfigPanelOpen(false)}
        configuration={configuration}
        onConfigurationChange={handleConfigurationChange}
      />
    </Box>
  );
}

export default App;
