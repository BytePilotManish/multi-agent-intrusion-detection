# IDS Security Operations Center - Frontend Dashboard

A premium, futuristic Security Operations Center (SOC) dashboard for the Intelligent Multi-Agent Intrusion Detection System.

![Dashboard Preview](https://via.placeholder.com/800x400/0E1117/00E5FF?text=IDS+SOC+Dashboard)

## 🎨 Design Features

- **Dark Cyber-Security Theme**: Premium dark mode with neon accents
- **Glassmorphism UI**: Modern frosted glass effects
- **Real-time Updates**: WebSocket integration for live threat monitoring
- **Smooth Animations**: Polished transitions and hover effects
- **Responsive Design**: Works on all screen sizes

## 🚀 Tech Stack

- **React 18**: Modern React with hooks
- **Vite**: Fast build tool and dev server
- **Tailwind CSS**: Utility-first CSS framework
- **Recharts**: Beautiful, responsive charts
- **React Router**: Client-side routing
- **Axios**: HTTP client for API calls
- **Lucide Icons**: Beautiful icon library
- **WebSockets**: Real-time communication

## 📦 Installation

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start development server:**
   ```bash
   npm run dev
   ```

4. **Open in browser:**
   ```
   http://localhost:3000
   ```

## 🔌 Backend Integration

### API Configuration

The frontend expects the backend API to be running on:
```
http://localhost:8000
```

### WebSocket Endpoint

Real-time updates are received via WebSocket:
```
ws://localhost:8000/ws/events
```

### Required API Endpoints

The frontend integrates with these backend endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/auth/login` | POST | User authentication |
| `/api/threats/latest` | GET | Get latest threats |
| `/api/alerts` | GET | Get all alerts |
| `/api/agents/status` | GET | Get agent status |
| `/api/logs` | GET | Get system logs |
| `/api/settings` | GET | Get settings |
| `/api/settings/update` | POST | Update settings |

## 📄 Pages Overview

### 1. Dashboard (`/`)

The main monitoring screen featuring:
- **Live Traffic Graph**: Real-time network traffic visualization
- **Threat Severity Gauge**: Circular gauge showing current threat level
- **Recent Threat Timeline**: Chronological list of detected threats
- **Top High-Risk IPs Table**: Sortable table of suspicious IPs
- **System Overview Cards**: Key metrics at a glance

### 2. Alerts (`/alerts`)

Comprehensive alert management:
- **Filterable Alert Table**: Filter by severity, date, IP
- **Real-time Updates**: New alerts appear automatically
- **Export Functionality**: Download alerts as CSV/JSON
- **Color-coded Severity**: Visual severity indicators

### 3. Agents (`/agents`)

Agent status monitoring:
- **Agent Status Cards**: Individual cards for each agent
- **Health Indicators**: Online/offline status with visual indicators
- **Performance Metrics**: Packets processed, performance scores
- **System Overview**: Aggregate statistics

### 4. Logs (`/logs`)

System log viewer:
- **JSON Syntax Highlighting**: Formatted log display
- **Auto-scroll Toggle**: Automatic scrolling to latest logs
- **Search Functionality**: Filter logs by keyword
- **Copy to Clipboard**: Easy log copying

### 5. Settings (`/settings`)

System configuration:
- **Detection Threshold**: Adjustable sensitivity slider
- **Auto Retraining**: Toggle for model retraining
- **Action Policy**: Conservative/Balanced/Aggressive
- **Log Retention**: Configure log storage period

### 6. Login (`/login`)

Authentication page:
- **Secure Login Form**: Username/password authentication
- **JWT Token Storage**: Secure token management
- **Demo Credentials**: Built-in test account

## 🔄 WebSocket Integration

The frontend uses WebSockets for real-time updates:

```javascript
// WebSocket message format
{
  "type": "THREAT_DETECTED",
  "severity": 8,
  "ip": "192.168.1.50",
  "model_confidence": 0.97,
  "timestamp": "2025-11-15T12:05:22"
}
```

### WebSocket Events

- **THREAT_DETECTED**: New threat detected
- **ALERT**: New alert generated
- **AGENT_UPDATE**: Agent status change
- **SYSTEM_UPDATE**: System-wide changes

## 🎨 Color Scheme

The UI uses a consistent cyber-security color palette:

- **Background Dark**: `#0E1117`
- **Card Dark**: `#1A1F25`
- **Cyan Accent**: `#00E5FF`
- **Gray**: `#3A3F47`
- **Green**: `#00FF88` (success/online)
- **Red**: `#FF006E` (danger/critical)
- **Yellow**: `#FFBE0B` (warning)

## 🛠️ Development

### Project Structure

```
frontend/
├── src/
│   ├── components/      # Reusable UI components
│   ├── pages/          # Page components
│   ├── hooks/          # Custom React hooks
│   ├── context/        # React context providers
│   ├── utils/          # Utility functions
│   ├── App.jsx         # Main app component
│   └── index.jsx       # Entry point
├── public/             # Static assets
├── package.json        # Dependencies
├── tailwind.config.js  # Tailwind configuration
└── vite.config.js      # Vite configuration
```

### Building for Production

```bash
npm run build
```

The built files will be in the `dist/` directory.

### Preview Production Build

```bash
npm run preview
```

## 🔐 Authentication

The frontend uses JWT tokens stored in localStorage:

- **Login**: POST to `/api/auth/login` with credentials
- **Token Storage**: Stored in `localStorage` as `token`
- **Auto-logout**: Redirects to login if token is invalid

### Demo Credentials

- **Username**: `admin`
- **Password**: `admin`

## 📱 Responsive Design

The dashboard is fully responsive:
- **Desktop**: Full feature set with sidebar
- **Tablet**: Collapsible sidebar
- **Mobile**: Stacked layout with mobile menu

## 🎯 Features

✅ Real-time threat monitoring  
✅ WebSocket live updates  
✅ Interactive charts and graphs  
✅ Filterable alert system  
✅ Agent status monitoring  
✅ System log viewer  
✅ Configurable settings  
✅ Secure authentication  
✅ Responsive design  
✅ Dark theme with neon accents  

## 🐛 Troubleshooting

### WebSocket Connection Issues

If WebSocket fails to connect:
1. Ensure backend is running on port 8000
2. Check WebSocket endpoint: `ws://localhost:8000/ws/events`
3. Verify CORS settings on backend

### API Connection Issues

If API calls fail:
1. Verify backend is running: `http://localhost:8000`
2. Check browser console for CORS errors
3. Ensure API endpoints match backend routes

### Build Errors

If build fails:
1. Clear node_modules: `rm -rf node_modules`
2. Reinstall: `npm install`
3. Clear cache: `npm run build -- --force`

## 📝 License

This project is part of the Intelligent Multi-Agent IDS System.

---

**Built with ❤️ for cybersecurity professionals**

