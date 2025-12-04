# Intelligent Multi-Agent Intrusion Detection System

A comprehensive Python-based Intrusion Detection System (IDS) using Agentic AI, Machine Learning, and Reinforcement Learning.

## 📋 Project Overview

This system implements a multi-agent architecture for real-time network intrusion detection with the following key features:

- **Multi-Agent Architecture**: Four specialized agents working together
- **Machine Learning Models**: Trained on NSL-KDD and CICIDS2017 datasets
- **Real-Time Detection**: Continuous network traffic analysis
- **Automated Response**: RL-based action selection
- **Continuous Learning**: Adaptive model retraining

## 🏗️ System Architecture

```
┌─────────────────┐
│ Detection Agent │  → Analyzes network traffic in real-time
└────────┬───────┘
           │
           ▼
┌─────────────────┐
│Coordinator Agent│  → Global analysis, prioritization, action selection
└────────┬───────┘
           │
           ▼
┌─────────────────┐
│ Response Agent  │  → Executes response actions (block IP, isolate, etc.)
└─────────────────┘

┌─────────────────┐
│ Learning Agent  │  → Continuous model retraining and adaptation
└─────────────────┘
```

### Agent Responsibilities

#### 1. Detection Agent
- Captures and analyzes network packets in real-time
- Uses ML models (Random Forest, XGBoost, Neural Network, Gradient Boosting)
- Performs both anomaly detection and signature-based detection
- Calculates threat scores for each event
- Sends detection results to Coordinator Agent

#### 2. Coordinator Agent
- Receives outputs from Detection Agent
- Performs global analysis and threat prioritization
- Adjusts detection thresholds dynamically
- Uses Reinforcement Learning to select best response action
- Sends commands to Response Agent

#### 3. Response Agent
- Executes automated response actions:
  - `BLOCK_IP`: Block malicious IP addresses
  - `ISOLATE_NODE`: Isolate network nodes
  - `FLAG_SUSPICIOUS`: Flag suspicious activity
  - `SEND_ALERT`: Generate alerts
  - `ALLOW`: Allow traffic (no action)
- Uses RL to improve action selection
- Maintains logs of all actions taken

#### 4. Learning Agent
- Collects new threat samples
- Retrains ML models periodically (every N hours)
- Updates anomaly detection thresholds
- Implements adaptive learning pipeline

## 📁 Project Structure

```
agentic_ids/
├── agents/
│   ├── detection_agent.py      # Real-time threat detection
│   ├── response_agent.py       # Automated response actions
│   ├── coordinator_agent.py   # Orchestration and decision-making
│   └── learning_agent.py       # Continuous learning system
├── models/
│   ├── train_nsl_kdd.py       # NSL-KDD dataset training
│   ├── train_cicids.py        # CICIDS2017 dataset training
│   └── model_utils.py          # Model training utilities
├── rl/
│   ├── qlearning.py           # Q-Learning implementation
│   └── reward_policy.py       # Reward mechanism
├── realtime/
│   ├── packet_capture.py      # Network packet capture
│   └── realtime_detection.py  # Real-time detection engine
├── utils/
│   ├── preprocessing.py       # Data preprocessing
│   ├── logger.py              # Logging system
│   └── config.py              # Configuration
├── main.py                    # System entry point
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. **Clone or navigate to the project directory:**
   ```bash
   cd agentic_ids
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Create necessary directories:**
   ```bash
   mkdir -p data models/saved_models logs
   ```

## 📊 Training Models

### Training on NSL-KDD Dataset

1. **Place your NSL-KDD dataset** in the `data/` directory as `KDDTrain+.csv`

2. **Run training script:**
   ```bash
   python models/train_nsl_kdd.py
   ```

   If the dataset is not found, the script will generate synthetic data for demonstration.

### Training on CICIDS2017 Dataset

1. **Place your CICIDS2017 dataset** in the `data/` directory as `CICIDS2017.csv`

2. **Run training script:**
   ```bash
   python models/train_cicids.py
   ```

   If the dataset is not found, the script will generate synthetic data for demonstration.

### Model Evaluation

The training scripts will:
- Train multiple models (Random Forest, Gradient Boosting, XGBoost, Neural Network)
- Evaluate on validation set (accuracy, precision, recall, F1-score)
- Select the best performing model
- Save the model and preprocessor to `models/saved_models/`

## 🎯 Running the Real-Time IDS

### Start the System

```bash
python main.py [nsl_kdd|cicids]
```

**Arguments:**
- `nsl_kdd` (default): Use NSL-KDD trained models
- `cicids`: Use CICIDS2017 trained models

### System Operation

Once started, the system will:

1. **Detection Agent** continuously captures and analyzes network packets
2. **Coordinator Agent** receives threats and selects response actions
3. **Response Agent** executes actions (block IPs, send alerts, etc.)
4. **Learning Agent** collects samples for future retraining

### Stopping the System

Press `Ctrl+C` to gracefully shutdown all agents. The system will:
- Save RL Q-table
- Print statistics
- Close all connections

## 🔄 Agent Workflow

### Detection Workflow

1. **Packet Capture**: Detection Agent captures network packets (simulated or real)
2. **Feature Extraction**: Extract features matching training data format
3. **ML Prediction**: Run packet through trained ML model
4. **Anomaly Detection**: Calculate anomaly confidence score
5. **Signature Detection**: Apply rule-based signature matching
6. **Threat Scoring**: Combine scores into overall threat score (0-10)
7. **Event Generation**: Send threat event to Coordinator Agent

### Response Workflow

1. **Event Reception**: Coordinator receives threat event from Detection Agent
2. **Global Analysis**: Analyze threat in context of historical data
3. **Prioritization**: Calculate priority based on threat score and frequency
4. **Action Selection**: Use RL agent to select best response action
5. **Command Dispatch**: Send action command to Response Agent
6. **Action Execution**: Response Agent executes action (block, isolate, alert, etc.)
7. **Feedback Loop**: Outcome feedback updates RL policy

### Learning Workflow

1. **Sample Collection**: Learning Agent collects new threat samples
2. **Retrain Check**: Every N hours, check if enough samples collected
3. **Data Preparation**: Combine new samples with existing data
4. **Model Retraining**: Retrain ML model on updated dataset
5. **Model Deployment**: Save updated model for Detection Agent

## 🤖 Reinforcement Learning Decision-Making

### Q-Learning Implementation

The system uses Q-Learning to optimize response action selection:

**State Representation:**
- Threat score (normalized 0-1)
- Severity level
- Priority score
- Threat frequency
- Anomaly confidence
- Signature detection flag

**Actions:**
- `BLOCK_IP`: Block the source IP
- `ALLOW`: Allow traffic (no action)
- `ISOLATE_NODE`: Isolate the network node
- `FLAG_SUSPICIOUS`: Flag as suspicious
- `SEND_ALERT`: Send alert notification

**Reward Structure:**
- `+10`: Attack successfully mitigated
- `-5`: False positive (blocked legitimate traffic)
- `-10`: Attack not mitigated
- `+2`: Correctly allowed legitimate traffic

**Learning Process:**
1. Agent selects action using epsilon-greedy policy
2. Action is executed
3. Outcome is observed (attack mitigated, false positive, etc.)
4. Reward is calculated
5. Q-value is updated: `Q(s,a) = Q(s,a) + α[r + γ*max(Q(s',a')) - Q(s,a)]`
6. Exploration rate decays over time

The Q-table is saved to `models/saved_models/q_table.json` and loaded on system startup.

## 📝 Configuration

Edit `utils/config.py` to customize:

- **Detection Settings**: Thresholds, threat score weights
- **RL Settings**: Learning rate, discount factor, exploration rate
- **Training Settings**: Train/test split, cross-validation folds
- **Learning Settings**: Retrain interval, minimum samples
- **Network Settings**: Packet capture interval, simulation mode

## 📈 Monitoring and Logs

### Log Files

All agents write logs to `logs/` directory:

- `detection_agent_YYYYMMDD.log`: Detection Agent logs
- `response_agent_YYYYMMDD.log`: Response Agent logs
- `coordinator_agent_YYYYMMDD.log`: Coordinator Agent logs
- `learning_agent_YYYYMMDD.log`: Learning Agent logs
- `*_json_YYYYMMDD.log`: Structured JSON logs

### Action Logs

Response actions are logged to:
- `logs/response_actions.json`: All response actions in JSON format

### Statistics

The system prints statistics on shutdown:
- Packets analyzed
- Threats detected
- Actions taken
- Blocked IPs
- Model retraining status

## 🔧 Troubleshooting

### Model Not Found Error

**Problem**: `FileNotFoundError: No trained model found`

**Solution**: 
1. Run training scripts first: `python models/train_nsl_kdd.py`
2. Ensure models are saved in `models/saved_models/`

### Scapy Import Error

**Problem**: Scapy not available for real packet capture

**Solution**: 
- Install scapy: `pip install scapy`
- Or use simulation mode (default): Set `SIMULATE_PACKETS = True` in `config.py`

### Insufficient Samples for Retraining

**Problem**: Learning Agent cannot retrain due to insufficient samples

**Solution**: 
- Reduce `MIN_SAMPLES_FOR_RETRAIN` in `config.py`
- Or wait for more threat samples to be collected

## 🎓 Dataset Information

### NSL-KDD Dataset

- **Source**: [NSL-KDD Dataset](https://www.unb.ca/cic/datasets/nsl.html)
- **Features**: 41 features including protocol, service, flag, bytes, etc.
- **Classes**: Normal, DoS, Probe, R2L, U2R

### CICIDS2017 Dataset

- **Source**: [CICIDS2017 Dataset](https://www.unb.ca/cic/datasets/ids-2017.html)
- **Features**: 80+ flow-based features
- **Classes**: BENIGN, various attack types

## 📚 References

- NSL-KDD Dataset: https://www.unb.ca/cic/datasets/nsl.html
- CICIDS2017 Dataset: https://www.unb.ca/cic/datasets/ids-2017.html
- Scapy Documentation: https://scapy.readthedocs.io/
- XGBoost Documentation: https://xgboost.readthedocs.io/

## 📄 License

This project is provided as-is for educational and research purposes.

## 🤝 Contributing

This is a complete implementation following the specified requirements. To extend:

1. Add new detection models in `models/model_utils.py`
2. Implement new response actions in `agents/response_agent.py`
3. Enhance RL algorithms in `rl/qlearning.py`
4. Add new datasets in `models/train_*.py`

---
