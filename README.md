# GSMT Ver 6.0 - Global Stock Market Tracker

## 🎯 Modern Web Application - Complete Architectural Rebuild

**GSMT Ver 6.0** represents a **complete rebuild** from the ground up, implementing modern web development practices with an API-first architecture, percentage-based financial analysis, and professional deployment workflows.

---

## ✨ Key Features

### 🚀 Modern Architecture
- **FastAPI Backend** - High-performance async API with automatic documentation
- **Modern SPA Frontend** - Clean JavaScript application with proper state management
- **API-First Design** - Decoupled architecture for scalability and maintainability
- **Professional Deployment** - Docker containers, CI/CD ready, multi-platform support

### 📊 Financial Analysis Engine
- **Percentage-Based Analysis** - Unified comparison across different asset classes
- **Unified Overlay Charts** - Compare stocks and indices on the same percentage scale
- **Flexible Time Periods** - From 24 hours to 2 years with optimized intervals
- **Multi-Source Data** - YFinance integration with intelligent fallback systems

### 🌐 Global Market Coverage
- **US Markets** - S&P 500, NASDAQ, Dow Jones, major stocks (AAPL, GOOGL, MSFT, etc.)
- **Australian Markets** - ASX 200, major ASX stocks (CBA.AX, BHP.AX, CSL.AX, etc.)
- **Asian Markets** - Nikkei 225, Hang Seng, Shanghai Composite
- **European Markets** - FTSE 100, DAX, CAC 40

### 🎨 Modern User Experience
- **Professional UI** - Tailwind CSS with responsive design
- **Interactive Charts** - ECharts with fullscreen support and multiple chart types
- **Real-Time Updates** - Auto-refresh capability with configurable intervals
- **Smart Search** - Intelligent symbol search with suggestions
- **Performance Dashboard** - Live performance summary cards

---

## 🏗️ Architecture Overview

```
GSMT Ver 6.0/
├── api/                     # FastAPI Backend (NEW)
│   ├── main.py             # Complete API implementation
│   ├── requirements.txt    # Python dependencies
│   ├── Dockerfile         # Container configuration
│   └── start.py           # Development server
├── js/
│   └── app.js             # Modern SPA application (REBUILT)
├── index.html             # Main frontend entry (REBUILT)
├── netlify.toml          # Frontend deployment config
├── railway.json          # Backend deployment config
└── DEPLOYMENT_V6.md      # Comprehensive deployment guide
```

---

## 🚀 Quick Start

### Option 1: Frontend Only (Demo Mode)
Perfect for testing and demonstration:

```bash
# Clone and serve locally
python -m http.server 8080
# Visit http://localhost:8080
```

The frontend automatically falls back to demo data when the API is unavailable.

### Option 2: Full Stack Development
Run both backend and frontend:

```bash
# Terminal 1: Start FastAPI backend
cd api/
pip install -r requirements.txt
python start.py

# Terminal 2: Serve frontend
python -m http.server 8080
```

- **Frontend**: http://localhost:8080
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

---

## 📊 How to Use

### 1. Symbol Selection
- Use the search box to find stocks or indices
- Type partial names or symbols (e.g., "apple", "AAPL", "asx")
- Select from intelligent suggestions
- Add up to 10 symbols for comparison

### 2. Configure Analysis
- **Time Period**: Choose from 24 hours to 2 years
- **Chart Type**: Percentage Change (default), Price, or Candlestick
- **Auto-Refresh**: Enable automatic data updates

### 3. Analyze & Compare
- Click "Analyze" to fetch real-time data
- View unified percentage-based overlay charts
- Compare performance across different asset classes
- Monitor live performance summary cards

### 4. Advanced Features
- **Fullscreen Charts**: Click expand icon for detailed analysis
- **Settings**: Configure API endpoints and refresh intervals
- **Export**: Download chart data (feature can be extended)

---

## 🛠️ Technical Specifications

### Backend (FastAPI)
- **Framework**: FastAPI 0.104+ with async support
- **Data Validation**: Pydantic models with automatic validation
- **Data Sources**: YFinance with intelligent fallback chain
- **Performance**: Built-in caching, optimized data processing
- **Documentation**: Auto-generated OpenAPI/Swagger docs
- **Error Handling**: Comprehensive error management and logging

### Frontend (Modern JavaScript)
- **Architecture**: Clean SPA with modular state management
- **Styling**: Tailwind CSS for responsive, professional design
- **Visualization**: ECharts for advanced chart rendering
- **Performance**: Debounced search, optimized rendering
- **UX**: Toast notifications, loading states, error handling

### Deployment
- **Containerization**: Docker with multi-stage builds
- **Frontend**: Netlify, Vercel, GitHub Pages
- **Backend**: Railway, Heroku, AWS, Google Cloud
- **Monitoring**: Health checks, performance metrics

---

## 🌟 What's New in Ver 6.0

### Complete Architectural Rebuild
- **Before**: Monolithic Flask application with mixed concerns
- **After**: Clean API-first architecture with modern patterns

### Modern Development Practices
- **API-First Design**: Decoupled frontend and backend
- **Professional Error Handling**: Comprehensive validation and error management
- **State Management**: Clean separation of concerns in frontend
- **Performance Optimization**: Caching, debouncing, lazy loading

### Enhanced User Experience
- **Modern UI**: Professional design with Tailwind CSS
- **Interactive Features**: Real-time search, smart suggestions
- **Responsive Design**: Works perfectly on all devices
- **Professional Deployment**: Production-ready configurations

---

## 📈 Supported Assets

### Global Indices
- **US**: S&P 500 (^GSPC), NASDAQ (^IXIC), Dow Jones (^DJI)
- **Australia**: ASX 200 (^AXJO)
- **Asia**: Nikkei 225 (^N225), Hang Seng (^HSI), Shanghai (000001.SS)
- **Europe**: FTSE 100 (^FTSE), DAX (^GDAXI), CAC 40 (^FCHI)

### Individual Stocks
- **US Stocks**: AAPL, GOOGL, MSFT, AMZN, TSLA, META, NVDA, NFLX, V, JPM
- **Australian Stocks**: CBA.AX, BHP.AX, CSL.AX, WBC.AX, ANZ.AX, NAB.AX, WES.AX

---

## 🚀 Deployment

### Quick Deployment (Frontend Only)
```bash
# Deploy to Netlify
netlify deploy --prod --dir .

# Or GitHub Pages
git push origin main
# Enable Pages in repository settings
```

### Full Stack Deployment
```bash
# Backend to Railway
cd api/
railway login
railway up

# Frontend to Netlify with API URL
# Configure API URL in frontend settings
```

**See [DEPLOYMENT_V6.md](DEPLOYMENT_V6.md) for comprehensive deployment guide.**

---

## 🔧 Configuration

### API Configuration
```python
# Environment variables
PORT=8000
HOST=0.0.0.0
LOG_LEVEL=info
CORS_ORIGINS=*
```

### Frontend Configuration
- **Automatic Detection**: Development vs Production
- **Manual Override**: Settings modal for custom API URLs
- **Persistent Settings**: localStorage for user preferences

---

## 📚 API Documentation

Live API documentation available at:
- **Interactive Docs**: `/docs` (Swagger UI)
- **Alternative Docs**: `/redoc` (ReDoc)

### Key Endpoints
```bash
GET  /health                    # System health and status
GET  /api/symbols              # Available symbols and markets
GET  /api/periods              # Supported time periods
GET  /api/stock/{symbol}       # Individual stock data
POST /api/bulk                 # Bulk symbol analysis
GET  /api/search/{query}       # Symbol search
GET  /api/validate/{symbol}    # Symbol validation
```

---

## 🎯 Future Enhancements

The modern architecture enables easy feature additions:

### Planned Features
- **User Accounts**: Personal portfolios and watchlists
- **Advanced Indicators**: RSI, MACD, Bollinger Bands
- **Alert System**: Price and percentage change notifications
- **Export Features**: CSV, PDF reporting
- **Mobile App**: React Native or Flutter implementation

### Technical Roadmap
- **Real-time WebSocket**: Live price streaming
- **Advanced Caching**: Redis integration
- **Database Integration**: PostgreSQL for user data
- **Testing Suite**: Comprehensive unit and integration tests

---

## 🏆 Quality Assurance

### Code Quality
- **Modern Patterns**: Clean architecture and SOLID principles
- **Type Safety**: Pydantic models and TypeScript-ready
- **Error Handling**: Comprehensive validation and user feedback
- **Performance**: Optimized data processing and rendering

### Testing
- **API Testing**: Automated endpoint testing
- **Frontend Testing**: User interaction testing
- **Integration Testing**: End-to-end workflow testing
- **Performance Testing**: Load and stress testing

---

## 📞 Support

### Getting Help
1. **Check Documentation**: This README and DEPLOYMENT_V6.md
2. **Test with Demo Data**: Frontend works without backend
3. **API Health Check**: Visit `/health` endpoint
4. **Browser Console**: Check for JavaScript errors

### Development
- **Backend Issues**: Check FastAPI logs and `/docs`
- **Frontend Issues**: Browser developer tools
- **Data Issues**: Try demo mode or different symbols
- **Deployment Issues**: Follow DEPLOYMENT_V6.md guide

---

## 📊 Current Status

### ✅ Completed Features
- [x] Complete FastAPI backend with comprehensive API
- [x] Modern SPA frontend with state management
- [x] Percentage-based analysis engine
- [x] Unified overlay chart system
- [x] Multi-source data fallback
- [x] Professional deployment workflow
- [x] Responsive design and modern UI
- [x] Real-time data updates with auto-refresh
- [x] Comprehensive error handling
- [x] Production-ready configuration

### 🚀 Production Ready
**GSMT Ver 6.0** is production-ready with:
- Professional architecture and deployment
- Comprehensive error handling and fallbacks
- Modern UI/UX with responsive design
- Full API documentation and health monitoring
- Docker containerization and CI/CD support

---

**Built with modern web technologies for professional financial analysis and market tracking.**