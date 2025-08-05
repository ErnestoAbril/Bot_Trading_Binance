# 🚀 Advanced Trading Bot - Multiplataforma

## 📋 Descripción General

**Bot de Trading Avanzado, Adaptable y Multiplataforma** desarrollado con arquitectura moderna full-stack. Conecta con **Binance mainnet** para obtener datos reales de mercado, implementa estrategias de trading automatizadas con **persistencia completa de configuración**.

### � Características Principales

- ✅ **Trading Automatizado** con estrategia EMA Cross
- ✅ **Interfaz Web Moderna** con React y Material-UI  
- ✅ **Datos Reales** de Binance mainnet
- ✅ **Persistencia Total** de configuraciones
- ✅ **Paper Trading** seguro por defecto
- ✅ **Real Trading** opcional con confirmaciones
- ✅ **WebSocket** para datos en tiempo real
- ✅ **Multiplataforma** (Windows, macOS, Linux)

---

## 🏗️ Arquitectura del Sistema

```
Bot_Binance_6/
├── 🖥️  BACKEND (FastAPI + Python)
│   ├── FastAPI Server (Puerto 8000)
│   ├── Conexión Binance API
│   ├── WebSocket Real-time
│   ├── Sistema de Configuración
│   └── Trading Engine
│
├── 🌐 FRONTEND (React + Material-UI)
│   ├── React Development Server (Puerto 3000)
│   ├── Dashboard Interactivo
│   ├── Panel de Configuración
│   ├── Gráficos de Trading
│   └── Gestión de Portfolio
│
└── 💾 PERSISTENCIA
    ├── Configuración JSON
    ├── Logs del Sistema
    └── Datos de Trading
```

---

## 🛠️ Stack Tecnológico

### 🐍 Backend (Python)

| Tecnología | Versión | Propósito |
|------------|---------|-----------|
| **FastAPI** | ≥0.104.0 | Framework web moderno y rápido |
| **Uvicorn** | ≥0.24.0 | Servidor ASGI de alto rendimiento |
| **CCXT** | ≥4.2.0 | Conexión unificada con exchanges |
| **Pandas** | ≥2.0.0 | Análisis y manipulación de datos |
| **NumPy** | ≥1.24.0 | Computación numérica |
| **Pandas-TA** | ≥0.3.14b0 | Indicadores técnicos |
| **WebSockets** | ≥12.0 | Comunicación en tiempo real |
| **SQLAlchemy** | ≥2.0.0 | ORM para base de datos |
| **Matplotlib** | ≥3.6.0 | Generación de gráficos |
| **Plotly** | ≥5.0.0 | Visualizaciones interactivas |

### ⚛️ Frontend (React)

| Tecnología | Versión | Propósito |
|------------|---------|-----------|
| **React** | ^18.2.0 | Biblioteca para interfaces de usuario |
| **Material-UI** | ^5.15.0 | Componentes UI modernos |
| **Recharts** | ^2.8.0 | Gráficos para React |
| **Axios** | ^1.6.2 | Cliente HTTP |
| **Socket.IO Client** | ^4.7.4 | WebSocket cliente |
| **Lightweight Charts** | ^4.1.3 | Gráficos de trading profesionales |
| **React Router** | ^6.20.1 | Navegación SPA |
| **Date-fns** | ^2.30.0 | Manipulación de fechas |
| **Emotion** | ^11.11.0 | CSS-in-JS |

---

## 📁 Estructura Detallada del Proyecto

```
Bot_Binance_6/
│
├── 📂 backend/                     # Servidor Backend
│   ├── 📂 app/                     # Lógica de aplicación
│   ├── 📂 routers/                 # Endpoints API REST
│   │   └── configuration.py        # Gestión de configuración
│   ├── 📂 config/                  # Archivos de configuración
│   │   └── bot_configuration.json  # Configuración persistente
│   ├── 📂 data/                    # Datos de trading
│   ├── 📂 logs/                    # Logs del sistema
│   └── main.py                     # Punto de entrada del servidor
│
├── 📂 frontend/                    # Aplicación React
│   ├── 📂 public/                  # Archivos estáticos
│   ├── 📂 src/                     # Código fuente
│   │   ├── 📂 components/          # Componentes React
│   │   │   ├── ConfigurationPanel.js    # Panel de configuración
│   │   │   ├── TradingChart.js          # Gráfico de trading
│   │   │   ├── PortfolioPanel.js        # Panel de portfolio
│   │   │   ├── SignalsPanel.js          # Panel de señales
│   │   │   ├── TradesHistory.js         # Historial de trades
│   │   │   └── TradingModePanel.js      # Control de modo trading
│   │   ├── 📂 services/            # Servicios de comunicación
│   │   │   ├── api.js              # Cliente API REST
│   │   │   ├── configurationService.js  # Servicio de configuración
│   │   │   └── websocket.js        # Cliente WebSocket
│   │   ├── App.js                  # Componente principal
│   │   └── index.js                # Punto de entrada React
│   ├── package.json                # Dependencias y scripts
│   └── package-lock.json           # Lock de dependencias
│
├── 📂 config/                      # Configuración global
├── 📂 data/                        # Datos persistentes
├── 📂 logs/                        # Logs de la aplicación
├── 📂 src/                         # Código fuente adicional
├── 📂 tests/                       # Tests del sistema
├── 📂 venv/                        # Entorno virtual Python
│
├── 📄 .env                         # Variables de entorno
├── 📄 .env.example                 # Ejemplo de variables
├── 📄 requirements.txt             # Dependencias Python
├── 📄 main.py                      # Launcher principal
├── 📄 dev_server.py               # Servidor de desarrollo
├── 📄 start.bat                   # Script inicio Windows
├── 📄 start.sh                    # Script inicio Unix/Linux
├── 📄 INSTALL.md                  # Guía de instalación
├── 📄 CONFIGURACION_BINANCE.md    # Configuración Binance
└── 📄 README.md                   # Este archivo
```

---

## 🚀 Instalación y Configuración

### 📋 Prerrequisitos

- **Python** ≥ 3.8
- **Node.js** ≥ 16.0
- **npm** ≥ 8.0
- **Git** (opcional)

### 🔧 Instalación Paso a Paso

#### 1️⃣ Clonar/Descargar el Proyecto
```bash
cd C:\Users\abril\OneDrive\Desktop\Bot_Binance_6
```

#### 2️⃣ Configurar Backend (Python)
```bash
# Navegar al directorio backend
cd backend

# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Instalar dependencias
pip install -r ../requirements.txt
```

#### 3️⃣ Configurar Frontend (React)
```bash
# Navegar al directorio frontend
cd ../frontend

# Instalar dependencias
npm install
```

#### 4️⃣ Configurar Variables de Entorno
```bash
# Copiar archivo de ejemplo
cp .env.example .env

```

---

## 🏃‍♂️ Ejecución de la Aplicación

### 🖥️ Modo Desarrollo

#### Iniciar Backend (Terminal 1)
```bash
cd backend
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/macOS
python main.py
```
**Servidor ejecutándose en:** `http://localhost:8000`

#### Iniciar Frontend (Terminal 2)
```bash
cd frontend
npm start
```
**Aplicación web disponible en:** `http://localhost:3000`

### 📱 Acceso a la Aplicación

1. **Abrir navegador**: `http://localhost:3000`
2. **Dashboard principal** con datos en tiempo real
3. **Configurar bot** usando el botón ⚙️
4. **Modo Paper Trading** activado por defecto

---

## 🎛️ Funcionalidades Detalladas

### 📊 Dashboard Principal

- **Precio en Tiempo Real**: Datos actualizados de Binance
- **Gráfico de Trading**: Visualización con indicadores técnicos
- **Estado del Bot**: Modo actual (Paper/Real Trading)
- **Portfolio Virtual**: Balance inicial $10,000 USD

### ⚙️ Panel de Configuración

#### 🔄 Trading Settings
- **Símbolo**: BTC/USDT, ETH/USDT, BNB/USDT, ADA/USDT
- **Temporalidad**: 1m, 3m, 5m, 15m, 30m, 1h, 2h, 4h, 6h, 8h, 12h, 1d
- **Tipo de Cantidad**: Porcentaje o Cantidad Fija
- **Valor de Cantidad**: Cantidad a invertir por trade
- **Posiciones Máximas**: Límite de posiciones abiertas

#### 🛡️ Risk Management
- **Take Profit**: Activar/Desactivar y porcentaje
- **Stop Loss**: Activar/Desactivar y porcentaje
- **Gestión de Riesgo**: Límites por trade y diarios

#### 📈 Strategy Parameters
- **Estrategia Seleccionada**: EMA Cross (9/21)
- **EMA Corto**: Período EMA rápida
- **EMA Largo**: Período EMA lenta
- **RSI**: Configuración de indicador RSI
- **Bollinger Bands**: Bandas de Bollinger
- **MACD**: Configuración MACD

#### 🏪 Exchange Settings
- **Exchange**: Binance (configurado)
- **Modo Testnet**: Activar/Desactivar
- **Credenciales API**: Configuración segura

#### 🔧 Advanced Settings
- **Modo Manual**: Control manual de trades
- **Notificaciones**: Alertas del sistema
- **Límite Diario**: Máximo trades por día
- **Cooldown**: Tiempo entre trades
- **Paper Trading**: Modo simulación

### 📈 Sistema de Trading

#### Estrategia EMA Cross
```python
# Lógica de la estrategia
if ema_short > ema_long and prev_ema_short <= prev_ema_long:
    # Señal de COMPRA
    generate_buy_signal()
elif ema_short < ema_long and prev_ema_short >= prev_ema_long:
    # Señal de VENTA
    generate_sell_signal()
```

#### Indicadores Técnicos
- **EMA (Exponential Moving Average)**: 9 y 21 períodos
- **RSI (Relative Strength Index)**: 14 períodos
- **Bollinger Bands**: 20 períodos, 2 desviaciones
- **MACD**: 12, 26, 9 configuración estándar

---

## � API Endpoints

### 🔗 Backend REST API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/health` | Estado del servidor |
| `GET` | `/api/v1/config/configuration` | Obtener configuración |
| `PUT` | `/api/v1/config/configuration` | Actualizar configuración |
| `POST` | `/api/v1/config/configuration/reset` | Resetear configuración |
| `GET` | `/api/v1/config/configuration/export` | Exportar configuración |
| `POST` | `/api/v1/config/configuration/import` | Importar configuración |

### 📡 WebSocket Endpoints

| Evento | Descripción |
|--------|-------------|
| `market_data` | Datos de mercado en tiempo real |
| `trading_signal` | Señales de trading generadas |
| `trade_executed` | Confirmación de trades ejecutados |
| `bot_status` | Estado actual del bot |

---

## 💾 Persistencia de Datos

### 📄 Configuración (JSON)
```json
{
  "symbol": "ETHUSDT",
  "timeframe": "5m",
  "quantity_type": "percentage",
  "quantity_value": 15.0,
  "max_positions": 5,
  "take_profit_enabled": true,
  "take_profit_percentage": 3.0,
  "stop_loss_enabled": true,
  "stop_loss_percentage": 1.5,
  "strategy": "ema_cross",
  "ema_short": 12,
  "ema_long": 26,
  "exchange": "binance",
  "manual_mode": false,
  "notifications_enabled": true,
  "max_daily_trades": 15,
  "cooldown_period": 300
}
```

### � Datos de Trading
- **Historial de Trades**: Almacenado en base de datos
- **Señales Generadas**: Log de todas las señales
- **Rendimiento**: Métricas de performance
- **Logs del Sistema**: Registro completo de actividad

---

## 🔒 Seguridad

### 🛡️ Medidas Implementadas

- **API Keys Seguras**: Variables de entorno
- **Validación de Datos**: Sanitización de inputs
- **Paper Trading**: Modo seguro por defecto
- **Confirmaciones**: Alerts para trading real
- **Rate Limiting**: Control de frecuencia de requests
- **Error Handling**: Manejo robusto de errores

### 🔐 Configuración de Binance

1. **Crear API Key** en Binance
2. **Permisos Necesarios**: Solo lectura y trading
3. **IP Whitelist**: Configurar si es necesario
4. **Testnet**: Usar para pruebas iniciales

---

## 🧪 Testing y Debugging

### 🔍 Logs del Sistema

```bash
# Backend logs
tail -f backend/logs/bot.log

# Frontend logs
# Abrir DevTools del navegador (F12)
```

### 📊 Monitoreo

- **Health Check**: `http://localhost:8000/health`
- **API Docs**: `http://localhost:8000/docs`
- **WebSocket Status**: Indicado en la UI
- **Trading Performance**: Dashboard de métricas

---

## 🚀 Despliegue en Producción

### 🐳 Docker (Recomendado)

```dockerfile
# Dockerfile para backend
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 🌐 Servidor Web

```bash
# Build frontend para producción
cd frontend
npm run build

# Servir con nginx o servidor web
```

### ☁️ Cloud Deployment

- **Backend**: Deploy en VPS, AWS, DigitalOcean
- **Frontend**: Deploy en Netlify, Vercel, S3
- **Base de Datos**: PostgreSQL, MongoDB Atlas
- **Monitoring**: Grafana, DataDog

---

## 🔧 Troubleshooting

### ❗ Problemas Comunes

#### Backend no inicia
```bash
# Verificar Python y dependencias
python --version
pip list

# Reinstalar dependencias
pip install -r requirements.txt --force-reinstall
```

#### Frontend no compila
```bash
# Limpiar cache
npm cache clean --force

# Reinstalar dependencias
rm -rf node_modules package-lock.json
npm install
```

#### Conexión con Binance falla
```bash
# Verificar API keys en .env
# Verificar conectividad de red
# Revisar límites de rate en Binance
```

### 📞 Soporte

- **Logs**: Revisar archivos en `/logs/`
- **API Status**: Verificar endpoints de salud
- **Network**: Comprobar conectividad
- **Permissions**: Validar permisos de API

---

## 📈 Roadmap Futuro

### 🎯 Próximas Características

- [ ] **Múltiples Exchanges**: Coinbase, Kraken, KuCoin
- [ ] **Más Estrategias**: RSI, MACD, Bollinger Bands
- [ ] **Backtesting**: Simulación histórica
- [ ] **Mobile App**: Aplicación móvil
- [ ] **Alertas Push**: Notificaciones móviles
- [ ] **Social Trading**: Copia de estrategias
- [ ] **Machine Learning**: IA para predicciones
- [ ] **Portfolio Optimizer**: Optimización automática

### 🔄 Mejoras Continuas

- **Performance**: Optimización de algoritmos
- **UI/UX**: Mejoras en la interfaz
- **Security**: Actualizaciones de seguridad
- **Documentation**: Expansión de documentación
- **Testing**: Cobertura de tests completa

---

## 👥 Contribución

### 🤝 Cómo Contribuir

1. **Fork** del repositorio
2. **Branch** para nueva feature: `git checkout -b feature/nueva-funcionalidad`
3. **Commit** cambios: `git commit -m 'Agregar nueva funcionalidad'`
4. **Push** al branch: `git push origin feature/nueva-funcionalidad`
5. **Pull Request** para revisión

### 📝 Estándares de Código

- **Python**: PEP 8 style guide
- **JavaScript**: ESLint + Prettier
- **Git**: Conventional commits
- **Testing**: Unit tests obligatorios
- **Documentation**: Documentar APIs y funciones

---

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

---

## 🙏 Agradecimientos

- **CCXT**: Por la biblioteca de conexión con exchanges
- **FastAPI**: Por el framework web moderno
- **React**: Por la biblioteca UI
- **Material-UI**: Por los componentes de diseño
- **Binance**: Por la API de trading
- **Community**: Por el feedback y contribuciones

---

## 📞 Contacto

**Desarrollador**: [Tu Nombre]
**Email**: [tu-email@ejemplo.com]
**GitHub**: [tu-usuario-github]
**LinkedIn**: [tu-perfil-linkedin]

---

## ⚡ Estado del Proyecto

```
🟢 Backend: Totalmente Funcional
🟢 Frontend: Totalmente Funcional  
🟢 Trading Engine: Operativo
🟢 Configuración: Persistente
🟢 WebSocket: Conectado
🟢 Binance API: Integrado
🟢 Paper Trading: Activo
🟡 Real Trading: Disponible (con precaución)
```

**Última Actualización**: 4 de Agosto, 2025
**Versión**: 1.0.0-stable
**Estado**: ✅ Producción Lista

---

## 🏷️ Control de Versiones

### 📦 Versión Actual: v1.0.0-stable

Esta versión incluye todas las funcionalidades core completamente implementadas y testadas.

### 🔄 Sistema de Backup Automático

Usa el script incluido para crear backups versionados:

```powershell
# Crear backup de versión actual
.\backup-version.ps1

# Crear backup con versión específica
.\backup-version.ps1 -Version "1.1.0" -Type "beta"

# Ver ayuda completa
.\backup-version.ps1 -Help
```

### 📁 Ubicación de Versiones

Las versiones se guardan automáticamente en:
```
C:\Users\abril\OneDrive\Desktop\Bot_Binance_Versions\
├── v1.0.0-stable\     # Versión actual
├── v1.1.0-beta\       # Próximas versiones
└── v1.0.1-hotfix\     # Correcciones
```

### 🔄 Restaurar Versión

Para restaurar una versión anterior:
1. Navegar a la carpeta de la versión
2. Ejecutar `RESTORE.ps1`
3. Seguir las instrucciones automáticas

---

<div align="center">

### 🚀 ¡Tu Bot de Trading Profesional está Listo!

**Desarrollado con ❤️ usando tecnologías modernas**

[🌐 Demo Live](http://localhost:3000) | [📖 Documentación](http://localhost:8000/docs) | [🏷️ Versión v1.0.0](./VERSION_1.0.0.md)

</div>
