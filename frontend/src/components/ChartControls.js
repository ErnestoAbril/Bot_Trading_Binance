import React from 'react';
import {
  Box,
  ButtonGroup,
  Button,
  FormControl,
  Select,
  MenuItem,
  Chip,
  Typography,
} from '@mui/material';
import {
  ShowChart,
  CandlestickChart,
  BarChart,
  Timeline,
} from '@mui/icons-material';

const ChartControls = ({ 
  chartType, 
  onChartTypeChange, 
  timeframe, 
  onTimeframeChange,
  autoUpdate,
  onAutoUpdateToggle 
}) => {
  const chartTypes = [
    { value: 'line', label: 'Línea', icon: <ShowChart /> },
    { value: 'candlestick', label: 'Velas Japonesas', icon: <CandlestickChart /> },
    { value: 'bar', label: 'Barras', icon: <BarChart /> },
    { value: 'area', label: 'Área', icon: <Timeline /> },
  ];

  const timeframes = [
    { value: '1m', label: '1 Minuto' },
    { value: '5m', label: '5 Minutos' },
    { value: '15m', label: '15 Minutos' },
    { value: '1h', label: '1 Hora' },
    { value: '4h', label: '4 Horas' },
    { value: '1d', label: '1 Día' },
  ];

  return (
    <Box sx={{ 
      display: 'flex', 
      flexDirection: { xs: 'column', md: 'row' },
      flexWrap: 'wrap', 
      gap: 2, 
      alignItems: { xs: 'stretch', md: 'center' },
      mb: 3,
      p: 2,
      border: '1px solid #e0e0e0',
      borderRadius: 2,
      bgcolor: 'background.paper',
      boxShadow: 1,
      position: 'relative',
      zIndex: 1
    }}>
      {/* Tipo de Gráfico */}
      <Box sx={{ flex: 1, minWidth: 200 }}>
        <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 1 }}>
          Tipo de Gráfico
        </Typography>
        <ButtonGroup size="small" variant="outlined" sx={{ flexWrap: 'wrap' }}>
          {chartTypes.map((type) => (
            <Button
              key={type.value}
              variant={chartType === type.value ? 'contained' : 'outlined'}
              onClick={() => onChartTypeChange(type.value)}
              startIcon={type.icon}
              sx={{ 
                minWidth: 'auto', 
                px: 1.5,
                py: 0.5,
                fontSize: '0.75rem'
              }}
            >
              {type.label}
            </Button>
          ))}
        </ButtonGroup>
      </Box>

      {/* Timeframe */}
      <Box sx={{ minWidth: 140 }}>
        <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 1 }}>
          Intervalo
        </Typography>
        <FormControl size="small" fullWidth>
          <Select
            value={timeframe}
            onChange={(e) => onTimeframeChange(e.target.value)}
            sx={{ fontSize: '0.875rem' }}
          >
            {timeframes.map((tf) => (
              <MenuItem key={tf.value} value={tf.value}>
                {tf.label}
              </MenuItem>
            ))}
          </Select>
        </FormControl>
      </Box>

      {/* Auto Update Toggle */}
      <Box sx={{ minWidth: 120 }}>
        <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 1 }}>
          Actualización
        </Typography>
        <Chip
          label={autoUpdate ? "EN VIVO" : "PAUSADO"}
          color={autoUpdate ? "success" : "default"}
          variant={autoUpdate ? "filled" : "outlined"}
          onClick={onAutoUpdateToggle}
          clickable
          sx={{ 
            fontWeight: 'bold',
            cursor: 'pointer',
            width: '100%',
            height: 32
          }}
        />
      </Box>
    </Box>
  );
};

export default ChartControls;
