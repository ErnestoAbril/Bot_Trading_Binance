import React from 'react';
import {
  Paper,
  Typography,
  Box,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  Alert,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  History,
  TrendingUp,
  TrendingDown,
  Visibility,
} from '@mui/icons-material';
import { format } from 'date-fns';
import { es } from 'date-fns/locale';

const TradesHistory = ({ trades }) => {
  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('es-ES', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
      maximumFractionDigits: 4
    }).format(amount || 0);
  };

  const formatTimestamp = (timestamp) => {
    try {
      return format(new Date(timestamp), 'dd/MM HH:mm:ss', { locale: es });
    } catch {
      return 'Fecha inválida';
    }
  };

  const getTradeTypeColor = (type) => {
    return type === 'BUY' ? 'success' : 'error';
  };

  const getTradeIcon = (type) => {
    return type === 'BUY' ? <TrendingUp fontSize="small" /> : <TrendingDown fontSize="small" />;
  };

  return (
    <Paper sx={{ p: 2, height: 400 }}>
      <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
        <History sx={{ mr: 1 }} />
        Historial de Trades
      </Typography>

      {trades.length === 0 ? (
        <Alert severity="info">
          No hay trades ejecutados aún. El bot comenzará a operar cuando detecte señales válidas.
        </Alert>
      ) : (
        <TableContainer sx={{ maxHeight: 320 }}>
          <Table stickyHeader size="small">
            <TableHead>
              <TableRow>
                <TableCell>Tipo</TableCell>
                <TableCell>Símbolo</TableCell>
                <TableCell align="right">Precio</TableCell>
                <TableCell align="right">Cantidad</TableCell>
                <TableCell align="right">Valor</TableCell>
                <TableCell>Fecha</TableCell>
                <TableCell align="center">Info</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {trades.slice(0, 20).map((trade, index) => (
                <TableRow
                  key={trade.id || index}
                  sx={{ '&:last-child td, &:last-child th': { border: 0 } }}
                >
                  <TableCell>
                    <Chip
                      icon={getTradeIcon(trade.type)}
                      label={trade.type}
                      color={getTradeTypeColor(trade.type)}
                      size="small"
                    />
                  </TableCell>
                  
                  <TableCell>
                    <Typography variant="body2" fontWeight="bold">
                      {trade.symbol}
                    </Typography>
                  </TableCell>
                  
                  <TableCell align="right">
                    <Typography variant="body2">
                      {formatCurrency(trade.price)}
                    </Typography>
                  </TableCell>
                  
                  <TableCell align="right">
                    <Typography variant="body2">
                      {parseFloat(trade.quantity).toFixed(6)}
                    </Typography>
                  </TableCell>
                  
                  <TableCell align="right">
                    <Typography variant="body2" fontWeight="bold">
                      {formatCurrency(trade.value_usdt)}
                    </Typography>
                  </TableCell>
                  
                  <TableCell>
                    <Typography variant="caption" color="text.secondary">
                      {formatTimestamp(trade.timestamp)}
                    </Typography>
                  </TableCell>
                  
                  <TableCell align="center">
                    <Tooltip title="Ver detalles del trade">
                      <IconButton size="small">
                        <Visibility fontSize="small" />
                      </IconButton>
                    </Tooltip>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      )}

      {trades.length > 0 && (
        <Box sx={{ mt: 2, p: 1, backgroundColor: 'background.default', borderRadius: 1 }}>
          <Typography variant="caption" color="text.secondary">
            Mostrando {Math.min(trades.length, 20)} de {trades.length} trades • 
            Último trade: {trades[0] ? formatTimestamp(trades[0].timestamp) : 'N/A'}
          </Typography>
        </Box>
      )}
    </Paper>
  );
};

export default TradesHistory;
