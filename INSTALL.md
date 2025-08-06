# Guía de Instalación y Configuración

## 🚀 Instalación Rápida

### Requisitos Previos
- Python 3.8 o superior
- Node.js 16 o superior
- Git (opcional)

### 1. Configuración del Entorno

#### Windows
```bash
# Ejecutar script de inicio
start.bat
```

#### Linux/Mac
```bash
# Dar permisos de ejecución
chmod +x start.sh

# Ejecutar script de inicio
./start.sh
```

### 2. Configuración Manual (si prefieres)

#### Backend (Python)
```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tus credenciales

# Ejecutar backend
cd backend
python main.py
```

#### Frontend (React)
```bash
# En otra terminal
cd frontend

# Instalar dependencias
npm install

# Ejecutar frontend
npm start
```

## ⚙️ Configuración de API

### 1. Crear API Keys de Binance

#### Para Testnet (Recomendado para empezar):
1. Ve a [Binance Testnet](https://testnet.binance.vision/)
2. Inicia sesión con tu cuenta de Binance
3. Crea un nuevo API Key
4. Copia API Key y Secret Key

#### Para Mainnet (Solo para trading real):
1. Ve a [Binance API Management](https://www.binance.com/en/my/settings/api-management)
2. Crea un nuevo API Key
3. Habilita permisos de Spot Trading
4. Configura restricción de IP (recomendado)

### 2. Configurar archivo .env

```env
# Para Testnet
BINANCE_TESTNET=true
BINANCE_TESTNET_API_KEY=tu_api_key_testnet
BINANCE_TESTNET_SECRET_KEY=tu_secret_key_testnet

# Para Mainnet (cuando estés listo)
BINANCE_TESTNET=false
BINANCE_API_KEY=tu_api_key_mainnet
BINANCE_SECRET_KEY=tu_secret_key_mainnet
```

## 🎯 Uso del Bot

### 1. Acceder a la Interfaz
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Documentación API: http://localhost:8000/docs

### 2. Configuración Inicial
1. **Verificar Conexión**: El indicador debe mostrar "Conectado"
2. **Revisar Balance**: Debe mostrar tu balance de Testnet
3. **Configurar Trading**: Ajustar cantidad de trading si es necesario

### 3. Iniciar el Bot
1. Click en "Iniciar Bot"
2. Activar "Trading Automático" si deseas ejecución automática
3. Monitorear las señales EMA Cross en tiempo real

### 4. Monitoreo
- **Gráfico**: Muestra precio, EMA 9, EMA 21 y señales
- **Señales**: Panel con alertas de cruces detectados
- **Portfolio**: Balance y estadísticas en tiempo real
- **Trades**: Historial de operaciones ejecutadas

## 📊 Estrategia EMA Cross

### Funcionamiento
- **EMA 9 (rápida)** vs **EMA 21 (lenta)**
- **Señal de Compra**: EMA 9 cruza por encima de EMA 21
- **Señal de Venta**: EMA 9 cruza por debajo de EMA 21

### Parámetros Configurables
```env
EMA_FAST_PERIOD=9      # Período EMA rápida
EMA_SLOW_PERIOD=21     # Período EMA lenta  
TRADE_AMOUNT=10.0      # Cantidad en USDT por trade
DEFAULT_TIMEFRAME=1m   # Temporalidad (1m, 5m, 15m, etc.)
```

## 🔧 Solución de Problemas

### Error de Conexión API
```
❌ Error conectando con Binance: {'code': -2014, 'msg': 'API-key format invalid.'}
```
**Solución**: Verificar que las API keys estén correctamente configuradas en .env

### Error de Permisos
```
❌ Error: {'code': -2010, 'msg': 'Account has insufficient balance'}
```
**Solución**: 
- En Testnet: Solicitar fondos de prueba
- En Mainnet: Depositar fondos suficientes

### Frontend no Carga
**Solución**:
1. Verificar que el backend esté ejecutándose en puerto 8000
2. Verificar que Node.js esté instalado
3. Ejecutar `npm install` en la carpeta frontend

### Backend no Inicia
**Solución**:
1. Verificar que Python 3.8+ esté instalado
2. Activar entorno virtual
3. Ejecutar `pip install -r requirements.txt`

## 📁 Estructura de Archivos

```
Bot_Binance_6/
├── backend/           # API Backend (FastAPI)
│   ├── app/
│   │   ├── api/       # Endpoints REST
│   │   ├── core/      # Configuración
│   │   ├── services/  # Lógica de negocio
│   │   ├── strategies/# Estrategia EMA Cross
│   │   └── utils/     # Utilidades
│   └── main.py        # Servidor principal
├── frontend/          # Interface React
│   ├── src/
│   │   ├── components/# Componentes UI
│   │   └── services/  # API client
│   └── package.json
├── data/             # Datos JSON (signals, trades)
├── logs/             # Archivos de log
├── .env              # Configuración (crear desde .env.example)
└── requirements.txt  # Dependencias Python
```

## 🔐 Seguridad

### Testnet vs Mainnet
- **Siempre probar en Testnet primero**
- **Nunca compartir API keys reales**
- **Configurar restricciones de IP en Binance**

### Configuración Recomendada
- Usar permisos mínimos necesarios (solo Spot Trading)
- Configurar alertas de seguridad en Binance
- Monitorear regularmente las operaciones

## 📞 Soporte

Si encuentras problemas:
1. Revisar logs en `logs/trading_bot.log`
2. Verificar configuración en `.env`
3. Consultar documentación API en http://localhost:8000/docs
