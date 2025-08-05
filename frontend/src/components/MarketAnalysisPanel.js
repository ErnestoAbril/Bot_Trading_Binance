import React, { useState, useEffect } from 'react';
import {
  Paper,
  Typography,
  Box,
  Grid,
  Card,
  CardContent,
  Chip,
  LinearProgress,
  IconButton,
  Tooltip,
  Divider,
} from '@mui/material';
import {
  TrendingUp,
  TrendingDown,
  TrendingFlat,
  Refresh,
  Analytics,
  Timeline,
} from '@mui/icons-material';

const MarketAnalysisPanel = ({ configuration, marketAnalysis }) => {
  const [lastUpdate, setLastUpdate] = useState(null);
  const [updateCount, setUpdateCount] = useState(0);

  // Update timestamp when new analysis arrives
  useEffect(() => {
    if (marketAnalysis) {
      setLastUpdate(new Date().toLocaleTimeString());
      setUpdateCount(prev => prev + 1);
      console.log('📊 Market Analysis Panel - Nueva actualización recibida:', {
        timestamp: new Date().toISOString(),
        trend: marketAnalysis.trend,
        price: marketAnalysis.current_price,
        updateCount: updateCount + 1
      });
    }
  }, [marketAnalysis, updateCount]);

  const getTrendIcon = (trend) => {
    switch (trend) {
      case 'bullish':
        return <TrendingUp color="success" />;
      case 'bearish':
        return <TrendingDown color="error" />;
      default:
        return <TrendingFlat color="action" />;
    }
  };

  const getTrendColor = (trend) => {
    switch (trend) {
      case 'bullish':
        return 'success';
      case 'bearish':
        return 'error';
      default:
        return 'default';
    }
  };

  const formatPercentage = (value) => {
    return value ? `${value.toFixed(2)}%` : 'N/A';
  };

  const formatPrice = (value) => {
    return value ? `$${value.toFixed(2)}` : 'N/A';
  };

  if (!marketAnalysis) {
    return (
      <Paper sx={{ p: 2 }}>
        <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
          <Typography variant="h6" display="flex" alignItems="center">
            <Analytics sx={{ mr: 1 }} />
            Análisis de Mercado
          </Typography>
        </Box>
        <LinearProgress />
        <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
          Cargando análisis...
        </Typography>
      </Paper>
    );
  }

  return (
    <Paper sx={{ p: 2 }}>
      <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
        <Typography variant="h6" display="flex" alignItems="center">
          <Analytics sx={{ mr: 1 }} />
          Análisis de Mercado
        </Typography>
        <Box display="flex" alignItems="center">
          {lastUpdate && (
            <Typography variant="caption" color="text.secondary" sx={{ mr: 1 }}>
              {lastUpdate} (#{updateCount})
            </Typography>
          )}
          <Tooltip title="Actualización automática via WebSocket">
            <IconButton size="small" disabled>
              <Refresh />
            </IconButton>
          </Tooltip>
        </Box>
      </Box>

      {marketAnalysis ? (
        <>
          {/* Trend Overview */}
          <Card variant="outlined" sx={{ mb: 2 }}>
            <CardContent sx={{ p: 2 }}>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box display="flex" alignItems="center">
                  {getTrendIcon(marketAnalysis.trend)}
                  <Typography variant="h6" sx={{ ml: 1 }}>
                    Tendencia: 
                  </Typography>
                  <Chip
                    label={
                      marketAnalysis.trend === 'bullish' ? 'Alcista' :
                      marketAnalysis.trend === 'bearish' ? 'Bajista' : 'Neutral'
                    }
                    color={getTrendColor(marketAnalysis.trend)}
                    size="small"
                    sx={{ ml: 1 }}
                  />
                </Box>
                <Typography variant="body2" color="text.secondary">
                  {marketAnalysis.symbol || 'BTCUSDT'} • {marketAnalysis.timeframe || '1m'}
                </Typography>
              </Box>
            </CardContent>
          </Card>

          {/* Detailed Analysis */}
          <Grid container spacing={2}>
            {/* Price Information */}
            <Grid item xs={12} md={6}>
              <Card variant="outlined">
                <CardContent sx={{ p: 2 }}>
                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    Información de Precio
                  </Typography>
                  <Box sx={{ mb: 1 }}>
                    <Typography variant="body2">
                      <strong>Precio Actual:</strong> {formatPrice(marketAnalysis.price)}
                    </Typography>
                  </Box>
                  <Box sx={{ mb: 1 }}>
                    <Typography variant="body2">
                      <strong>EMA {configuration?.ema_short || 9}:</strong> {formatPrice(marketAnalysis.ema_fast)}
                    </Typography>
                  </Box>
                  <Box>
                    <Typography variant="body2">
                      <strong>EMA {configuration?.ema_long || 21}:</strong> {formatPrice(marketAnalysis.ema_slow)}
                    </Typography>
                  </Box>
                </CardContent>
              </Card>
            </Grid>

            {/* Technical Indicators */}
            <Grid item xs={12} md={6}>
              <Card variant="outlined">
                <CardContent sx={{ p: 2 }}>
                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    Indicadores Técnicos
                  </Typography>
                  <Box sx={{ mb: 1 }}>
                    <Typography variant="body2">
                      <strong>Separación EMAs:</strong> {formatPercentage(marketAnalysis.separation_pct)}
                    </Typography>
                  </Box>
                  <Box sx={{ mb: 1 }}>
                    <Typography variant="body2">
                      <strong>Precio {'>'}  EMA Rápida:</strong> 
                      <Chip 
                        label={marketAnalysis.price_above_fast ? 'Sí' : 'No'}
                        color={marketAnalysis.price_above_fast ? 'success' : 'error'}
                        size="small"
                        sx={{ ml: 1, height: 20 }}
                      />
                    </Typography>
                  </Box>
                  <Box>
                    <Typography variant="body2">
                      <strong>Precio {'>'} EMA Lenta:</strong> 
                      <Chip 
                        label={marketAnalysis.price_above_slow ? 'Sí' : 'No'}
                        color={marketAnalysis.price_above_slow ? 'success' : 'error'}
                        size="small"
                        sx={{ ml: 1, height: 20 }}
                      />
                    </Typography>
                  </Box>
                </CardContent>
              </Card>
            </Grid>

            {/* EMA Slopes */}
            {(marketAnalysis.fast_slope !== undefined && marketAnalysis.slow_slope !== undefined) && (
              <Grid item xs={12}>
                <Card variant="outlined">
                  <CardContent sx={{ p: 2 }}>
                    <Typography variant="subtitle2" color="text.secondary" gutterBottom display="flex" alignItems="center">
                      <Timeline sx={{ mr: 1, fontSize: 16 }} />
                      Momentum de EMAs
                    </Typography>
                    <Grid container spacing={2}>
                      <Grid item xs={6}>
                        <Box display="flex" alignItems="center">
                          <Typography variant="body2">
                            <strong>EMA Rápida:</strong>
                          </Typography>
                          <Chip
                            label={marketAnalysis.fast_slope > 0 ? '↗ Subiendo' : marketAnalysis.fast_slope < 0 ? '↘ Bajando' : '→ Plana'}
                            color={marketAnalysis.fast_slope > 0 ? 'success' : marketAnalysis.fast_slope < 0 ? 'error' : 'default'}
                            size="small"
                            sx={{ ml: 1, height: 20 }}
                          />
                        </Box>
                      </Grid>
                      <Grid item xs={6}>
                        <Box display="flex" alignItems="center">
                          <Typography variant="body2">
                            <strong>EMA Lenta:</strong>
                          </Typography>
                          <Chip
                            label={marketAnalysis.slow_slope > 0 ? '↗ Subiendo' : marketAnalysis.slow_slope < 0 ? '↘ Bajando' : '→ Plana'}
                            color={marketAnalysis.slow_slope > 0 ? 'success' : marketAnalysis.slow_slope < 0 ? 'error' : 'default'}
                            size="small"
                            sx={{ ml: 1, height: 20 }}
                          />
                        </Box>
                      </Grid>
                    </Grid>
                  </CardContent>
                </Card>
              </Grid>
            )}
          </Grid>

          <Divider sx={{ my: 2 }} />

          {/* Analysis Summary */}
          <Box sx={{ p: 1, backgroundColor: 'background.default', borderRadius: 1 }}>
            <Typography variant="caption" color="text.secondary">
              <strong>Resumen:</strong> El mercado muestra una tendencia {
                marketAnalysis.trend === 'bullish' ? 'alcista' :
                marketAnalysis.trend === 'bearish' ? 'bajista' : 'neutral'
              } con una separación de EMAs del {formatPercentage(marketAnalysis.separation_pct)}. 
              {marketAnalysis.price_above_fast && marketAnalysis.price_above_slow ? 
                ' El precio está por encima de ambas EMAs, indicando fortaleza.' :
                !marketAnalysis.price_above_fast && !marketAnalysis.price_above_slow ?
                ' El precio está por debajo de ambas EMAs, indicando debilidad.' :
                ' El precio está en zona mixta entre las EMAs.'
              }
            </Typography>
          </Box>
        </>
      ) : (
        <Box textAlign="center" py={3}>
          <Typography variant="body2" color="text.secondary">
            No hay datos de análisis disponibles
          </Typography>
          <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 1 }}>
            El análisis se actualizará automáticamente
          </Typography>
        </Box>
      )}
    </Paper>
  );
};

export default MarketAnalysisPanel;
