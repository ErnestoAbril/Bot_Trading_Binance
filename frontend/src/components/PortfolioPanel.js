import React from 'react';
import {
  Paper,
  Typography,
  Box,
  Grid,
  Card,
  CardContent,
  LinearProgress,
  Chip,
  Divider,
} from '@mui/material';
import {
  AccountBalance,
  TrendingUp,
  ShowChart,
  Assessment,
} from '@mui/icons-material';

const PortfolioPanel = ({ portfolio, statistics, autoTrading }) => {
  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('es-ES', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    }).format(amount || 0);
  };

  const formatPercentage = (value) => {
    return `${(value * 100).toFixed(2)}%`;
  };

  const getPnLColor = (pnl) => {
    if (pnl > 0) return 'success.main';
    if (pnl < 0) return 'error.main';
    return 'text.secondary';
  };

  return (
    <Paper sx={{ p: 2, height: 500 }}>
      <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
        <AccountBalance sx={{ mr: 1 }} />
        Portfolio
      </Typography>

      {!portfolio ? (
        <Box sx={{ mt: 2 }}>
          <Typography variant="body2" color="text.secondary">
            Cargando datos del portfolio...
          </Typography>
          <LinearProgress sx={{ mt: 1 }} />
        </Box>
      ) : (
        <Box>
          {/* Balance Section */}
          <Card variant="outlined" sx={{ mb: 2 }}>
            <CardContent>
              <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                Balance Total
              </Typography>
              <Typography variant="h4" color="primary">
                {formatCurrency(portfolio.total_value_usdt)}
              </Typography>
              
              <Grid container spacing={1} sx={{ mt: 1 }}>
                <Grid item xs={6}>
                  <Typography variant="caption" color="text.secondary">
                    USDT
                  </Typography>
                  <Typography variant="body2" fontWeight="bold">
                    {formatCurrency(portfolio.balances?.USDT || 0)}
                  </Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="caption" color="text.secondary">
                    BTC
                  </Typography>
                  <Typography variant="body2" fontWeight="bold">
                    {(portfolio.balances?.BTC || 0).toFixed(6)} BTC
                  </Typography>
                </Grid>
              </Grid>
            </CardContent>
          </Card>

          {/* Position Status */}
          <Card variant="outlined" sx={{ mb: 2 }}>
            <CardContent>
              <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                Estado de Posición
              </Typography>
              
              <Box display="flex" alignItems="center" gap={1} mb={1}>
                <Chip
                  label={portfolio.position ? portfolio.position.toUpperCase() : 'SIN POSICIÓN'}
                  color={portfolio.position === 'long' ? 'success' : 'default'}
                  size="small"
                />
                <Chip
                  label={autoTrading ? 'AUTO' : 'MANUAL'}
                  color={autoTrading ? 'primary' : 'secondary'}
                  size="small"
                />
              </Box>
              
              <Typography variant="body2" color="text.secondary">
                Órdenes activas: {portfolio.active_orders || 0}
              </Typography>
              
              {portfolio.current_price && (
                <Typography variant="body2" color="text.secondary">
                  Precio BTC: {formatCurrency(portfolio.current_price)}
                </Typography>
              )}
            </CardContent>
          </Card>

          {/* Trading Statistics */}
          {statistics && (
            <Card variant="outlined">
              <CardContent>
                <Typography variant="subtitle2" color="text.secondary" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
                  <Assessment sx={{ mr: 1, fontSize: 18 }} />
                  Estadísticas de Trading
                </Typography>
                
                <Grid container spacing={2}>
                  <Grid item xs={6}>
                    <Typography variant="caption" color="text.secondary">
                      Total Trades
                    </Typography>
                    <Typography variant="h6">
                      {statistics.total_trades || 0}
                    </Typography>
                  </Grid>
                  
                  <Grid item xs={6}>
                    <Typography variant="caption" color="text.secondary">
                      Win Rate
                    </Typography>
                    <Typography variant="h6" color={statistics.win_rate > 0.5 ? 'success.main' : 'error.main'}>
                      {formatPercentage(statistics.win_rate || 0)}
                    </Typography>
                  </Grid>
                  
                  <Grid item xs={12}>
                    <Divider sx={{ my: 1 }} />
                  </Grid>
                  
                  <Grid item xs={6}>
                    <Typography variant="caption" color="text.secondary">
                      Compras
                    </Typography>
                    <Typography variant="body2" color="success.main">
                      {statistics.buy_trades || 0}
                    </Typography>
                  </Grid>
                  
                  <Grid item xs={6}>
                    <Typography variant="caption" color="text.secondary">
                      Ventas
                    </Typography>
                    <Typography variant="body2" color="error.main">
                      {statistics.sell_trades || 0}
                    </Typography>
                  </Grid>
                  
                  <Grid item xs={12}>
                    <Divider sx={{ my: 1 }} />
                  </Grid>
                  
                  <Grid item xs={12}>
                    <Typography variant="caption" color="text.secondary">
                      PnL No Realizado
                    </Typography>
                    <Typography 
                      variant="h6" 
                      color={getPnLColor(statistics.unrealized_pnl)}
                    >
                      {formatCurrency(statistics.unrealized_pnl || 0)}
                    </Typography>
                    
                    {statistics.total_invested > 0 && (
                      <Typography variant="caption" color="text.secondary" display="block">
                        Invertido: {formatCurrency(statistics.total_invested)}
                      </Typography>
                    )}
                  </Grid>
                </Grid>
              </CardContent>
            </Card>
          )}
        </Box>
      )}
    </Paper>
  );
};

export default PortfolioPanel;
