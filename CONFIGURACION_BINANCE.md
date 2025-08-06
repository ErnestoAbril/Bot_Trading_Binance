# 🔐 Configuración de Credenciales Binance - MAINNET

## ⚠️ IMPORTANTE - MAINNET (PRODUCCIÓN)
Este bot está configurado para usar **Binance MAINNET** (producción), no testnet. Esto significa que operará con dinero real.

## 📋 Pasos para Configurar:

### 1. Crear API Key en Binance
1. Ve a [Binance API Management](https://www.binance.com/es/my/settings/api-management)
2. Crea una nueva API Key
3. **IMPORTANTE**: Configura los permisos necesarios:
   - ✅ **Spot & Margin Trading** (para trading)
   - ✅ **Futures** (si planeas usar futuros)
   - ✅ **Read Info** (necesario para leer balance)
   - ❌ **Withdraw** (NO recomendado por seguridad)

### 2. Configurar IP Whitelist (Recomendado)
- Añade tu IP actual a la whitelist para mayor seguridad
- Puedes encontrar tu IP en: https://whatismyipaddress.com/

### 3. Configurar las Credenciales
Edita el archivo `.env` y añade tus credenciales:

```env
# Binance MAINNET (Producción)
BINANCE_API_KEY=tu_api_key_aqui
BINANCE_SECRET_KEY=tu_secret_key_aqui

# Trading Configuration
AUTO_TRADING_ENABLED=false  # Cambiar a true cuando esté listo
DEFAULT_SYMBOL=BTCUSDT
TRADE_AMOUNT=10.0  # Cantidad en USDT por operación
```

### 4. Configuración de Trading
- **AUTO_TRADING_ENABLED=false**: El bot mostrará señales pero NO ejecutará trades automáticamente
- **AUTO_TRADING_ENABLED=true**: El bot ejecutará trades automáticamente ⚠️

### 5. ⚠️ MEDIDAS DE SEGURIDAD RECOMENDADAS:

1. **Empieza con trading manual**: Deja `AUTO_TRADING_ENABLED=false`
2. **Cantidad pequeña**: Empieza con `TRADE_AMOUNT=10.0` USDT
3. **No compartas tus keys**: Nunca compartas tu API Key y Secret
4. **IP Whitelist**: Usa siempre IP whitelist
5. **Monitorea constantemente**: El bot de trading automático requiere supervisión

### 6. Símbolos Recomendados para Empezar:
- BTCUSDT (Bitcoin)
- ETHUSDT (Ethereum)  
- BNBUSDT (Binance Coin)

## 🚀 Después de Configurar:
1. Guarda el archivo `.env`
2. Reinicia el servidor backend
3. El bot se conectará a Binance mainnet
4. Verifica el balance en el dashboard

## 📞 ¿Necesitas Ayuda?
Si tienes problemas con la configuración, verifica:
1. API Key y Secret correctos
2. Permisos de la API habilitados
3. IP en whitelist (si está configurado)
4. Balance suficiente en tu cuenta Binance

## ⚡ Comando para Reiniciar:
Después de configurar el `.env`:
```bash
# Detener el servidor actual (Ctrl+C)
# Luego ejecutar:
python backend/main.py
```
