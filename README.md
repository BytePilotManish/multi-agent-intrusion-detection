# 🛡️ Intelligent Multi-Agent Intrusion Detection System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![React](https://img.shields.io/badge/React-18-blue.svg)](https://reactjs.org/)

A comprehensive **Intrusion Detection System (IDS)** featuring a multi-agent architecture that uses **Artificial Intelligence**, **Machine Learning**, and **Reinforcement Learning** for real-time network threat detection with automated response capabilities and a modern web dashboard.

## 📋 Description

This project implements an intelligent cybersecurity solution that combines:

- **🤖 Multi-Agent System**: Four specialized AI agents (Detection, Coordinator, Response, Learning) working collaboratively
- **🧠 Machine Learning**: Multiple ML models (Random Forest, XGBoost, Neural Networks, Gradient Boosting) trained on NSL-KDD and CICIDS2017 datasets
- **🎯 Reinforcement Learning**: Q-Learning algorithm for optimal response action selection
- **⚡ Real-Time Detection**: Continuous network traffic monitoring and analysis
- **🌐 Web Dashboard**: React-based frontend for monitoring, alert management, and system control
- **🔄 Continuous Learning**: Adaptive model retraining and threshold adjustment

## 🚀 Key Features

### Backend Capabilities
- **Real-time Packet Analysis**: Captures and analyzes network packets using Scapy
- **Multi-Model Detection**: Combines ML predictions, anomaly detection, and signature-based rules
- **Automated Response**: RL-optimized actions (IP blocking, node isolation, alerts)
- **Adaptive Learning**: Continuous model retraining with new threat samples
- **RESTful API**: FastAPI backend with WebSocket support for real-time updates
- **Database Integration**: SQLite database for persistent threat and alert storage

### Frontend Features
- **Live Dashboard**: Real-time threat monitoring with charts and metrics
- **Alert Management**: Filterable alert table with export functionality
- **Agent Status**: Monitor health and performance of all agents
- **System Logs**: JSON-formatted log viewer with search capabilities
- **User Management**: Role-based access control (Admin, Analyst, Viewer)
- **Settings Configuration**: Adjustable detection thresholds and policies

## 🛠️ Technologies Used

### Backend
- **Python 3.8+** - Core programming language
- **FastAPI** - Modern, fast web framework for building APIs
- **SQLite** - Lightweight database for data persistence
- **Scikit-learn** - Machine learning library
- **XGBoost** - Gradient boosting framework
- **TensorFlow/PyTorch** - Deep learning frameworks
- **Scapy** - Network packet manipulation library
- **Asyncio** - Asynchronous programming support
- **NumPy & Pandas** - Data processing and analysis
- **Pydantic** - Data validation using Python type annotations

### Frontend
- **React 18** - Modern UI library
- **Vite** - Next-generation frontend build tool
- **Tailwind CSS** - Utility-first CSS framework
- **Recharts** - Composable charting library
- **Axios** - HTTP client for API requests
- **React Router** - Declarative routing for React
- **WebSockets** - Real-time bidirectional communication

### Machine Learning & AI
- **Random Forest** - Ensemble learning algorithm
- **Gradient Boosting** - Boosting ensemble method
- **XGBoost** - Optimized gradient boosting
- **Neural Networks** - Deep learning models
- **Q-Learning** - Reinforcement learning algorithm
- **Anomaly Detection** - Statistical outlier detection

### DevOps & Tools
- **Git** - Version control
- **GitHub** - Code repository and collaboration
- **JSON** - Data interchange format
- **JWT** - Token-based authentication

## 📁 Project Structure

```
project_agent/
├── agentic_ids/          # Backend Python application
│   ├── agents/           # Multi-agent system
│   │   ├── detection_agent.py
│   │   ├── coordinator_agent.py
│   │   ├── response_agent.py
│   │   └── learning_agent.py
│   ├── models/           # ML model training
│   ├── rl/              # Reinforcement Learning
│   ├── realtime/        # Real-time detection
│   ├── utils/           # Utilities and config
│   ├── api_server.py    # FastAPI REST API
│   └── main.py          # Standalone entry point
│
└── frontend/            # React frontend application
    ├── src/
    │   ├── components/  # UI components
    │   ├── pages/       # Page components
    │   ├── hooks/       # Custom React hooks
    │   └── context/     # React context
    └── package.json
```

## 🏃 Quick Start

### Prerequisites
- Python 3.8 or higher
- Node.js 16+ and npm
- Git

### Backend Setup

```bash
# Navigate to backend directory
cd agentic_ids

# Create virtual environment (Windows)
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Train models (optional - uses synthetic data if datasets not found)
python models/train_nsl_kdd.py

# Start API server
python api_server.py
```

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### Access Points
- **Frontend**: http://localhost:3000 (or 5173)
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 🎯 System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                     │
│  Dashboard | Alerts | Agents | Logs | Settings | Users │
└──────────────────────┬──────────────────────────────────┘
                       │ REST API + WebSocket
┌──────────────────────▼──────────────────────────────────┐
│              FastAPI Backend Server                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │ Detection    │  │ Coordinator │  │ Response     │ │
│  │ Agent        │→ │ Agent       │→ │ Agent        │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
│         │                  │                  │         │
│         └──────────────────┴──────────────────┘         │
│                          │                              │
│                   ┌──────▼──────┐                       │
│                   │  Learning  │                       │
│                   │   Agent    │                       │
│                   └────────────┘                       │
└──────────────────────┬──────────────────────────────────┘
                       │
         ┌─────────────┴─────────────┐
         │                           │
    ┌────▼────┐              ┌───────▼──────┐
    │ SQLite  │              │ ML Models   │
    │Database │              │ (PKL files) │
    └─────────┘              └─────────────┘
```

## 📊 Datasets

- **NSL-KDD**: Network intrusion detection dataset with 41 features
- **CICIDS2017**: Canadian Institute for Cybersecurity dataset with 80+ flow-based features

## 🔐 Security Features

- Password hashing (SHA-256 with salt)
- JWT-like token authentication
- Role-based access control
- SQL injection prevention
- CORS configuration
- Input validation

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the [issues page](https://github.com/BytePilotManish/multi-agent-intrusion-detection/issues).

## 👤 Author

**BytePilotManish**

- GitHub: [@BytePilotManish](https://github.com/BytePilotManish)
- Repository: [multi-agent-intrusion-detection](https://github.com/BytePilotManish/multi-agent-intrusion-detection)

## 🙏 Acknowledgments

- NSL-KDD Dataset: [University of New Brunswick](https://www.unb.ca/cic/datasets/nsl.html)
- CICIDS2017 Dataset: [Canadian Institute for Cybersecurity](https://www.unb.ca/cic/datasets/ids-2017.html)
- FastAPI Documentation
- React Community

---

⭐ If you find this project helpful, please consider giving it a star!

