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
} from '@mui/material';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
} from 'recharts';
import { apiService } from '../services/api';

const TradingChart = ({ symbol, marketData, signals, configuration }) => {
  const [chartData, setChartData] = useState([]);
  const [emaData, setEmaData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadChartData();
    
    // Actualización simple cada 5 segundos - solo último punto de precio
    const priceInterval = setInterval(async () => {
      try {
        console.log('Actualizando precio...');
        const response = await fetch(`http://localhost:8000/api/v1/market/price/BTCUSDT`);
        const data = await response.json();
        
        console.log('Precio recibido:', data);
        
        if (data.price) {
          setChartData(prevData => {
            if (prevData.length === 0) return prevData;
            
            const newData = [...prevData];
            const currentTime = new Date();
            
            // Para nuevos puntos en tiempo real, mantener las EMAs del último punto
            // hasta que el backend proporcione los valores EMA actualizados correctos
            const lastPoint = newData[newData.length - 1];
            
            // Agregar nuevo punto con precio actual - las EMAs reales vienen del backend
            const newPoint = {
              time: currentTime.toLocaleTimeString(),
              price: parseFloat(data.price),
              // Mantener las EMAs del último punto hasta la próxima actualización del backend
              ema_fast: lastPoint?.ema_fast || 0,
              ema_slow: lastPoint?.ema_slow || 0,
              timestamp: data.timestamp
            };
            
            // Mantener solo los últimos 50 puntos para rendimiento
            if (newData.length >= 50) {
              newData.shift(); // Remover el primer elemento
            }
            
            newData.push(newPoint);
            console.log('Datos actualizados, total puntos:', newData.length, 'Precio:', parseFloat(data.price));
            return newData;
          });
        }
      } catch (error) {
        console.log('Error actualizando precio:', error);
      }
    }, 5000);

    // Actualización de EMAs cada 30 segundos - datos completos del backend
    const emaInterval = setInterval(async () => {
      try {
        console.log('Actualizando EMAs del backend...');
        await loadChartData(); // Recarga las EMAs correctas del backend
      } catch (error) {
        console.log('Error actualizando EMAs:', error);
      }
    }, 30000);
    
    return () => {
      clearInterval(priceInterval);
      clearInterval(emaInterval);
    };
  }, [symbol]);

  const loadChartData = async () => {
    try {
      setLoading(true);
      
      // Get EMA analysis data
      const analysis = await apiService.getEmaAnalysis(symbol);
      
      if (analysis.ema_data) {
        const { prices, ema_fast, ema_slow, timestamps } = analysis.ema_data;
        
        const formattedData = prices.map((price, index) => ({
          time: new Date(timestamps[index]).toLocaleTimeString(),
          price: parseFloat(price),
          ema_fast: ema_fast[index] ? parseFloat(ema_fast[index]) : null,
          ema_slow: ema_slow[index] ? parseFloat(ema_slow[index]) : null,
          timestamp: timestamps[index]
        }));
        
        setChartData(formattedData);
        setEmaData(analysis);
      }
    } catch (error) {
      console.error('Error loading chart data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getSignalMarkers = () => {
    return signals.slice(0, 5).map(signal => {
      const signalTime = new Date(signal.kline_timestamp).toLocaleTimeString();
      return {
        x: signalTime,
        color: signal.type === 'BUY' ? '#4caf50' : '#f44336',
        label: signal.type
      };
    });
  };

  if (loading) {
    return (
      <Box>
        <Typography variant="body2" color="text.secondary" gutterBottom>
          Cargando datos del gráfico...
        </Typography>
        <LinearProgress />
      </Box>
    );
  }

  return (
    <Box>
      {/* Chart Info */}
      <Grid container spacing={2} sx={{ mb: 2 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card variant="outlined">
            <CardContent sx={{ p: 1 }}>
              <Typography variant="caption" color="text.secondary">
                Precio Actual
              </Typography>
              <Typography variant="h6">
                ${marketData?.price?.toFixed(2) || chartData[chartData.length - 1]?.price?.toFixed(2) || '---'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card variant="outlined">
            <CardContent sx={{ p: 1 }}>
              <Typography variant="caption" color="text.secondary">
                EMA {configuration?.ema_short || 9}
              </Typography>
              <Typography variant="h6" color="primary">
                ${marketData?.ema_fast?.toFixed(2) || chartData[chartData.length - 1]?.ema_fast?.toFixed(2) || '---'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card variant="outlined">
            <CardContent sx={{ p: 1 }}>
              <Typography variant="caption" color="text.secondary">
                EMA {configuration?.ema_long || 21}
              </Typography>
              <Typography variant="h6" color="secondary">
                ${marketData?.ema_slow?.toFixed(2) || chartData[chartData.length - 1]?.ema_slow?.toFixed(2) || '---'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card variant="outlined">
            <CardContent sx={{ p: 1 }}>
              <Typography variant="caption" color="text.secondary">
                Tendencia
              </Typography>
              <Chip
                label={
                  emaData?.market_analysis?.trend === 'bullish' ? 'Alcista' :
                  emaData?.market_analysis?.trend === 'bearish' ? 'Bajista' : 'Neutral'
                }
                color={
                  emaData?.market_analysis?.trend === 'bullish' ? 'success' :
                  emaData?.market_analysis?.trend === 'bearish' ? 'error' : 'default'
                }
                size="small"
              />
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Chart */}
      <ResponsiveContainer width="100%" height={350}>
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis 
            dataKey="time" 
            tick={{ fontSize: 12 }}
            domain={['dataMin', 'dataMax']}
            type="category"
          />
          <YAxis 
            domain={['auto', 'auto']}
            tick={{ fontSize: 12 }}
          />
          <Tooltip 
            formatter={(value, name) => [
              `$${parseFloat(value).toFixed(2)}`,
              name === 'price' ? 'Precio' : 
              name === 'ema_fast' ? `EMA ${configuration?.ema_short || 9}` : `EMA ${configuration?.ema_long || 21}`
            ]}
            labelFormatter={(label) => `Tiempo: ${label}`}
          />
          
          {/* Price Line */}
          <Line
            type="monotone"
            dataKey="price"
            stroke="#8884d8"
            strokeWidth={2}
            dot={false}
            name="Precio"
          />
          
          {/* EMA Fast Line */}
          <Line
            type="monotone"
            dataKey="ema_fast"
            stroke="#1976d2"
            strokeWidth={1.5}
            dot={false}
            name={`EMA ${configuration?.ema_short || 9}`}
          />
          
          {/* EMA Slow Line */}
          <Line
            type="monotone"
            dataKey="ema_slow"
            stroke="#dc004e"
            strokeWidth={1.5}
            dot={false}
            name={`EMA ${configuration?.ema_long || 21}`}
          />
          
          {/* Signal markers */}
          {signals.slice(0, 3).map((signal, index) => (
            <ReferenceLine
              key={index}
              x={new Date(signal.kline_timestamp).toLocaleTimeString()}
              stroke={signal.type === 'BUY' ? '#4caf50' : '#f44336'}
              strokeDasharray="5 5"
              label={{
                value: signal.type,
                position: 'top'
              }}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>

      {/* Market Analysis Summary */}
      {emaData?.market_analysis && (
        <Box sx={{ mt: 2, p: 1, backgroundColor: 'background.paper', borderRadius: 1 }}>
          <Typography variant="body2" color="text.secondary">
            Análisis de Mercado: {emaData.market_analysis.condition === 'analyzed' ? 
              `Separación EMAs: ${emaData.market_analysis.separation_pct.toFixed(2)}% | 
               Precio sobre EMA9: ${emaData.market_analysis.price_above_fast ? 'Sí' : 'No'} | 
               Precio sobre EMA21: ${emaData.market_analysis.price_above_slow ? 'Sí' : 'No'}` :
              'Datos insuficientes para análisis'
            }
          </Typography>
        </Box>
      )}
    </Box>
  );
};

export default TradingChart;
