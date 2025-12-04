"""
Configuration file for the Intelligent Multi-Agent Intrusion Detection System
"""
import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models" / "saved_models"
LOGS_DIR = BASE_DIR / "logs"

# Create directories if they don't exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
MODELS_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

# Agent communication settings
AGENT_HOST = "localhost"
AGENT_PORT = 8888
MESSAGE_QUEUE_SIZE = 1000

# Detection settings
DETECTION_THRESHOLD = 0.7
THREAT_SCORE_WEIGHTS = {
    "anomaly_score": 0.4,
    "signature_score": 0.3,
    "severity": 0.3
}

# Model settings
MODEL_TYPES = ["random_forest", "gradient_boosting", "xgboost", "neural_network"]
BEST_MODEL_TYPE = "xgboost"  # Default best model

# Training settings
TRAIN_TEST_SPLIT = 0.2
RANDOM_STATE = 42
CROSS_VALIDATION_FOLDS = 5

# RL settings
RL_LEARNING_RATE = 0.1
RL_DISCOUNT_FACTOR = 0.95
RL_EXPLORATION_RATE = 0.2
RL_EXPLORATION_DECAY = 0.995
RL_MIN_EXPLORATION = 0.01

# Reward values
REWARDS = {
    "attack_mitigated": 10,
    "false_positive": -5,
    "attack_not_mitigated": -10,
    "correct_allow": 2
}

# Response actions
RESPONSE_ACTIONS = [
    "BLOCK_IP",
    "ALLOW",
    "ISOLATE_NODE",
    "FLAG_SUSPICIOUS",
    "SEND_ALERT"
]

# Learning agent settings
RETRAIN_INTERVAL_HOURS = 24
MIN_SAMPLES_FOR_RETRAIN = 100

# Logging settings
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Network settings (for packet capture simulation)
SIMULATE_PACKETS = True  # Set to False to use real scapy capture
PACKET_CAPTURE_INTERVAL = 1.0  # seconds

