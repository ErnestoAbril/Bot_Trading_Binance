import React from 'react';
import {
  Paper,
  Typography,
  Box,
  List,
  ListItem,
  ListItemText,
  Chip,
  Avatar,
  Divider,
  Alert,
} from '@mui/material';
import {
  TrendingUp,
  TrendingDown,
  Timeline,
} from '@mui/icons-material';
import { format } from 'date-fns';
import { es } from 'date-fns/locale';

const SignalsPanel = ({ signals }) => {
  const getSignalColor = (type) => {
    return type === 'BUY' ? 'success' : 'error';
  };

  const getSignalIcon = (type) => {
    return type === 'BUY' ? <TrendingUp /> : <TrendingDown />;
  };

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'success';
    if (confidence >= 0.6) return 'warning';
    return 'error';
  };

  const formatTimestamp = (timestamp) => {
    try {
      return format(new Date(timestamp), 'HH:mm:ss', { locale: es });
    } catch {
      return 'Tiempo inválido';
    }
  };

  return (
    <Paper sx={{ p: 2, height: 400 }}>
      <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
        <Timeline sx={{ mr: 1 }} />
        Señales Recientes
      </Typography>
      
      {signals.length === 0 ? (
        <Alert severity="info">
          No hay señales recientes. El bot está monitoreando el mercado...
        </Alert>
      ) : (
        <Box sx={{ maxHeight: 320, overflow: 'auto' }}>
          <List dense>
            {signals.map((signal, index) => (
              <React.Fragment key={index}>
                <ListItem alignItems="flex-start">
                  <Avatar
                    sx={{
                      bgcolor: getSignalColor(signal.type) === 'success' ? '#4caf50' : '#f44336',
                      width: 32,
                      height: 32,
                      mr: 2
                    }}
                  >
                    {getSignalIcon(signal.type)}
                  </Avatar>
                  
                  <ListItemText
                    primary={
                      <Box display="flex" alignItems="center" gap={1}>
                        <Chip
                          label={signal.type}
                          color={getSignalColor(signal.type)}
                          size="small"
                        />
                        <Typography variant="body2" color="text.secondary">
                          {signal.symbol}
                        </Typography>
                        <Typography variant="body2" fontWeight="bold">
                          ${parseFloat(signal.price).toFixed(2)}
                        </Typography>
                      </Box>
                    }
                    secondary={
                      <Box>
                        <Typography variant="caption" color="text.secondary">
                          {formatTimestamp(signal.timestamp)} • 
                          Confianza: 
                          <Chip
                            label={`${(signal.confidence * 100).toFixed(0)}%`}
                            color={getConfidenceColor(signal.confidence)}
                            size="small"
                            sx={{ ml: 0.5, height: 16 }}
                          />
                        </Typography>
                        
                        {signal.cross_type && (
                          <Typography variant="caption" display="block" color="text.secondary">
                            Cruce {signal.cross_type === 'bullish' ? 'alcista' : 'bajista'} • 
                            EMA9: ${parseFloat(signal.ema_fast).toFixed(2)} • 
                            EMA21: ${parseFloat(signal.ema_slow).toFixed(2)}
                          </Typography>
                        )}
                        
                        {signal.market_analysis && (
                          <Typography variant="caption" display="block" color="text.secondary">
                            Análisis: {signal.market_analysis.trend} • 
                            Separación: {signal.market_analysis.separation_pct?.toFixed(2)}%
                          </Typography>
                        )}
                      </Box>
                    }
                  />
                </ListItem>
                
                {index < signals.length - 1 && <Divider variant="inset" component="li" />}
              </React.Fragment>
            ))}
          </List>
        </Box>
      )}
      
      {signals.length > 0 && (
        <Box sx={{ mt: 2, p: 1, backgroundColor: 'background.default', borderRadius: 1 }}>
          <Typography variant="caption" color="text.secondary">
            Última señal: {signals[0] ? formatTimestamp(signals[0].timestamp) : 'N/A'} • 
            Total señales: {signals.length}
          </Typography>
        </Box>
      )}
    </Paper>
  );
};

export default SignalsPanel;
