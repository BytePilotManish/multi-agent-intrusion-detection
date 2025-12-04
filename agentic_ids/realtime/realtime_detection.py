"""
Real-time detection engine for IDS
"""
import numpy as np
from pathlib import Path
from typing import Dict, Optional
from utils.config import MODELS_DIR, BEST_MODEL_TYPE, DETECTION_THRESHOLD, THREAT_SCORE_WEIGHTS
from utils.preprocessing import DataPreprocessor
from models.model_utils import ModelTrainer
from utils.logger import IDSLogger

logger = IDSLogger("realtime_detection")

class RealtimeDetectionEngine:
    """Real-time intrusion detection engine"""
    
    def __init__(self, dataset_type: str = "nsl_kdd"):
        """
        Initialize detection engine
        
        Args:
            dataset_type: "nsl_kdd" or "cicids"
        """
        self.dataset_type = dataset_type
        self.model = None
        self.preprocessor = None
        self.detection_threshold = DETECTION_THRESHOLD
        self.threat_score_weights = THREAT_SCORE_WEIGHTS
        
        # Load model and preprocessor
        self._load_model()
    
    def _load_model(self):
        """Load trained model and preprocessor"""
        try:
            # Load preprocessor
            preprocessor_path = MODELS_DIR / f"{self.dataset_type}_preprocessor.pkl"
            if not preprocessor_path.exists():
                logger.warning(f"Preprocessor not found at {preprocessor_path}, using default")
                self.preprocessor = DataPreprocessor()
            else:
                self.preprocessor = DataPreprocessor()
                self.preprocessor.load_preprocessor(preprocessor_path)
            
            # Load model
            model_path = MODELS_DIR / f"{self.dataset_type}_{BEST_MODEL_TYPE}.pkl"
            if not model_path.exists():
                logger.warning(f"Model not found at {model_path}, trying alternative models...")
                # Try other models
                for model_type in ["xgboost", "random_forest", "gradient_boosting", "neural_network"]:
                    alt_path = MODELS_DIR / f"{self.dataset_type}_{model_type}.pkl"
                    if alt_path.exists():
                        model_path = alt_path
                        break
                
                if not model_path.exists():
                    raise FileNotFoundError(f"No trained model found for {self.dataset_type}")
            
            trainer = ModelTrainer()
            self.model = trainer.load_model(model_path)
            logger.info(f"Loaded model from {model_path}")
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
    
    def extract_features(self, packet: Dict) -> Dict:
        """
        Extract features from packet
        
        Args:
            packet: Packet data dictionary
        
        Returns:
            Feature dictionary
        """
        # Use packet data directly or extract from packet structure
        features = {}
        
        # Map packet fields to feature names
        feature_mapping = {
            'duration': 'duration',
            'protocol_type': 'protocol_type',
            'service': 'service',
            'flag': 'flag',
            'src_bytes': 'src_bytes',
            'dst_bytes': 'dst_bytes',
            'land': 'land',
            'wrong_fragment': 'wrong_fragment',
            'urgent': 'urgent',
            'hot': 'hot',
            'num_failed_logins': 'num_failed_logins',
            'logged_in': 'logged_in',
            'num_compromised': 'num_compromised',
            'root_shell': 'root_shell',
            'su_attempted': 'su_attempted',
            'num_root': 'num_root',
            'num_file_creations': 'num_file_creations',
            'num_shells': 'num_shells',
            'num_access_files': 'num_access_files',
            'num_outbound_cmds': 'num_outbound_cmds',
            'is_host_login': 'is_host_login',
            'is_guest_login': 'is_guest_login',
        }
        
        for feature_name, packet_key in feature_mapping.items():
            features[feature_name] = packet.get(packet_key, 0.0)
        
        # Add additional features
        for i in range(10):
            features[f'feature_{i}'] = packet.get(f'feature_{i}', 0.0)
        
        return features
    
    def detect_anomaly(self, features: Dict) -> tuple:
        """
        Detect anomaly using ML model
        
        Args:
            features: Feature dictionary
        
        Returns:
            (is_anomaly, confidence_score, prediction)
        """
        try:
            # Preprocess features
            feature_array = self.preprocessor.preprocess_realtime_features(features)
            
            # Predict
            prediction = self.model.predict(feature_array)[0]
            prediction_proba = self.model.predict_proba(feature_array)[0]
            
            # Get confidence (probability of attack class)
            if len(prediction_proba) > 1:
                confidence = max(prediction_proba)
            else:
                confidence = prediction_proba[0] if prediction == 1 else 1 - prediction_proba[0]
            
            is_anomaly = prediction == 1 or confidence >= self.detection_threshold
            
            return is_anomaly, confidence, prediction
            
        except Exception as e:
            logger.error(f"Error in anomaly detection: {e}")
            return False, 0.0, 0
    
    def detect_signature(self, packet: Dict) -> tuple:
        """
        Signature-based detection (rule-based)
        
        Args:
            packet: Packet data dictionary
        
        Returns:
            (is_signature_match, severity_score)
        """
        severity = 0.0
        is_match = False
        
        # Rule 1: Multiple failed logins
        if packet.get('num_failed_logins', 0) > 3:
            severity += 0.3
            is_match = True
        
        # Rule 2: Root shell access
        if packet.get('root_shell', 0) == 1:
            severity += 0.5
            is_match = True
        
        # Rule 3: Unusual traffic volume
        src_bytes = packet.get('src_bytes', 0)
        if src_bytes > 100000:
            severity += 0.2
            is_match = True
        
        # Rule 4: Suspicious protocol/service combination
        protocol = packet.get('protocol_type', 0)
        service = packet.get('service', 0)
        if protocol == 2 and service not in [0, 1]:  # ICMP with unusual service
            severity += 0.2
            is_match = True
        
        # Rule 5: Guest login attempts
        if packet.get('is_guest_login', 0) == 1:
            severity += 0.1
            is_match = True
        
        severity = min(severity, 1.0)  # Cap at 1.0
        
        return is_match, severity
    
    def calculate_threat_score(self, anomaly_score: float, signature_score: float, 
                              severity: float) -> float:
        """
        Calculate overall threat score
        
        Args:
            anomaly_score: ML model confidence
            signature_score: Signature detection score
            severity: Severity level
        
        Returns:
            Threat score (0-10)
        """
        threat_score = (
            anomaly_score * self.threat_score_weights['anomaly_score'] +
            signature_score * self.threat_score_weights['signature_score'] +
            severity * self.threat_score_weights['severity']
        ) * 10  # Scale to 0-10
        
        return min(max(threat_score, 0.0), 10.0)
    
    def analyze_packet(self, packet: Dict) -> Dict:
        """
        Analyze packet and return detection results
        
        Args:
            packet: Packet data dictionary
        
        Returns:
            Detection result dictionary
        """
        # Extract features
        features = self.extract_features(packet)
        
        # Anomaly detection
        is_anomaly, anomaly_confidence, prediction = self.detect_anomaly(features)
        
        # Signature detection
        is_signature, severity = self.detect_signature(packet)
        
        # Calculate threat score
        threat_score = self.calculate_threat_score(
            anomaly_confidence,
            1.0 if is_signature else 0.0,
            severity
        )
        
        # Determine if threat detected
        threat_detected = is_anomaly or (is_signature and severity > 0.5) or threat_score >= 7.0
        
        result = {
            'threat_detected': threat_detected,
            'threat_score': threat_score,
            'anomaly_detected': is_anomaly,
            'anomaly_confidence': anomaly_confidence,
            'signature_detected': is_signature,
            'severity': severity,
            'prediction': int(prediction),
            'src_ip': packet.get('src_ip', 'unknown'),
            'dst_ip': packet.get('dst_ip', 'unknown'),
            'timestamp': packet.get('timestamp', ''),
            'features': features
        }
        
        return result

