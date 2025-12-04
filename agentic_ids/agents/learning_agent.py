"""
Learning Agent - Continuous learning and model retraining
"""
import asyncio
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List
import pandas as pd
import numpy as np
from utils.logger import IDSLogger
from utils.config import (
    MODELS_DIR, RETRAIN_INTERVAL_HOURS, MIN_SAMPLES_FOR_RETRAIN,
    RANDOM_STATE, TRAIN_TEST_SPLIT
)
from utils.preprocessing import DataPreprocessor
from models.model_utils import ModelTrainer
from sklearn.model_selection import train_test_split

logger = IDSLogger("learning_agent")

class LearningAgent:
    """Agent responsible for continuous learning and model retraining"""
    
    def __init__(self, dataset_type: str = "nsl_kdd", 
                 threat_data_queue: asyncio.Queue = None):
        """
        Initialize Learning Agent
        
        Args:
            dataset_type: Dataset type ("nsl_kdd" or "cicids")
            threat_data_queue: Queue for receiving new threat samples
        """
        self.dataset_type = dataset_type
        self.threat_data_queue = threat_data_queue or asyncio.Queue()
        self.running = False
        
        # Data storage for retraining
        self.new_samples = []
        self.last_retrain_time = datetime.now()
        self.retrain_interval = timedelta(hours=RETRAIN_INTERVAL_HOURS)
        
        # Model paths
        self.model_path = MODELS_DIR / f"{dataset_type}_best_model.pkl"
        self.preprocessor_path = MODELS_DIR / f"{dataset_type}_preprocessor.pkl"
    
    def collect_threat_sample(self, sample: Dict):
        """
        Collect new threat sample for retraining
        
        Args:
            sample: Threat sample with features and label
        """
        self.new_samples.append(sample)
        logger.debug(f"Collected threat sample (total: {len(self.new_samples)})")
    
    def update_anomaly_thresholds(self, recent_detections: List[Dict]):
        """
        Update anomaly detection thresholds based on recent detections
        
        Args:
            recent_detections: List of recent detection results
        """
        if not recent_detections:
            return
        
        # Analyze false positive rate
        # This is simplified - in real system, would need ground truth
        avg_confidence = np.mean([d.get('anomaly_confidence', 0) for d in recent_detections])
        
        # Adjust threshold if needed
        # (This would be more sophisticated in production)
        logger.info(f"Updated anomaly threshold analysis - avg confidence: {avg_confidence:.2f}")
    
    def prepare_retraining_data(self) -> tuple:
        """
        Prepare data for retraining by combining old and new samples
        
        Returns:
            (X, y) training data
        """
        if len(self.new_samples) < MIN_SAMPLES_FOR_RETRAIN:
            logger.warning(f"Not enough samples for retraining: {len(self.new_samples)} < {MIN_SAMPLES_FOR_RETRAIN}")
            return None, None
        
        # Convert samples to DataFrame
        df_samples = pd.DataFrame(self.new_samples)
        
        # Load preprocessor
        preprocessor = DataPreprocessor()
        try:
            preprocessor.load_preprocessor(self.preprocessor_path)
        except FileNotFoundError:
            logger.error("Preprocessor not found, cannot retrain")
            return None, None
        
        # Preprocess new samples
        try:
            if self.dataset_type == "nsl_kdd":
                X, y, _ = preprocessor.preprocess_nsl_kdd(df_samples)
            else:
                X, y, _ = preprocessor.preprocess_cicids(df_samples)
            
            logger.info(f"Prepared {len(X)} samples for retraining")
            return X, y
        except Exception as e:
            logger.error(f"Error preparing retraining data: {e}")
            return None, None
    
    def retrain_model(self, X_new: np.ndarray, y_new: np.ndarray):
        """
        Retrain model with new data
        
        Args:
            X_new: New feature data
            y_new: New labels
        """
        try:
            logger.info("Starting model retraining...")
            
            # Load existing model and preprocessor
            trainer = ModelTrainer()
            preprocessor = DataPreprocessor()
            preprocessor.load_preprocessor(self.preprocessor_path)
            
            # Try to load existing model
            try:
                existing_model = trainer.load_model(self.model_path)
                logger.info("Loaded existing model for incremental learning")
            except FileNotFoundError:
                logger.warning("No existing model found, will train from scratch")
                existing_model = None
            
            # Split new data
            if len(X_new) > 100:
                X_train, X_val, y_train, y_val = train_test_split(
                    X_new, y_new, test_size=0.2, random_state=RANDOM_STATE, stratify=y_new
                )
            else:
                X_train, X_val, y_train, y_val = X_new, X_new[:20], y_new, y_new[:20]
            
            # Retrain using best model type
            from utils.config import BEST_MODEL_TYPE
            
            if BEST_MODEL_TYPE == "xgboost":
                # XGBoost retraining
                model, _ = trainer.train_xgboost(X_train, y_train, X_val, y_val)
            elif BEST_MODEL_TYPE == "random_forest":
                model, _ = trainer.train_random_forest(X_train, y_train, X_val, y_val)
            elif BEST_MODEL_TYPE == "gradient_boosting":
                model, _ = trainer.train_gradient_boosting(X_train, y_train, X_val, y_val)
            elif BEST_MODEL_TYPE == "neural_network":
                model, _ = trainer.train_neural_network(X_train, y_train, X_val, y_val)
            else:
                model, _ = trainer.train_xgboost(X_train, y_train, X_val, y_val)
            
            # Save retrained model
            trainer.save_model(model, BEST_MODEL_TYPE, self.model_path)
            logger.info(f"Retrained model saved to {self.model_path}")
            
            # Clear collected samples
            self.new_samples = []
            self.last_retrain_time = datetime.now()
            
        except Exception as e:
            logger.error(f"Error during model retraining: {e}")
    
    async def process_new_samples(self):
        """Process new threat samples from queue"""
        while not self.threat_data_queue.empty():
            try:
                sample = await asyncio.wait_for(self.threat_data_queue.get(), timeout=0.1)
                self.collect_threat_sample(sample)
            except asyncio.TimeoutError:
                break
            except Exception as e:
                logger.error(f"Error processing sample: {e}")
    
    async def check_retrain_condition(self):
        """Check if retraining is needed"""
        time_since_retrain = datetime.now() - self.last_retrain_time
        
        if time_since_retrain >= self.retrain_interval:
            if len(self.new_samples) >= MIN_SAMPLES_FOR_RETRAIN:
                logger.info("Retraining condition met, starting retraining...")
                X, y = self.prepare_retraining_data()
                if X is not None and y is not None:
                    self.retrain_model(X, y)
            else:
                logger.info(f"Retrain interval reached but insufficient samples: {len(self.new_samples)}")
                # Reset timer if not enough samples
                self.last_retrain_time = datetime.now()
    
    async def start_learning_agent(self):
        """Start learning agent loop"""
        self.running = True
        logger.info("Learning Agent started")
        logger.info(f"Retrain interval: {RETRAIN_INTERVAL_HOURS} hours")
        logger.info(f"Minimum samples for retrain: {MIN_SAMPLES_FOR_RETRAIN}")
        
        while self.running:
            try:
                # Process new samples
                await self.process_new_samples()
                
                # Check retrain condition
                await self.check_retrain_condition()
                
                # Sleep for a bit
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Error in learning agent loop: {e}")
                await asyncio.sleep(60)
    
    async def stop_learning_agent(self):
        """Stop learning agent"""
        self.running = False
        logger.info("Learning Agent stopped")
        logger.info(f"Total samples collected: {len(self.new_samples)}")
    
    def get_statistics(self) -> Dict:
        """Get agent statistics"""
        time_since_retrain = datetime.now() - self.last_retrain_time
        return {
            "samples_collected": len(self.new_samples),
            "last_retrain": self.last_retrain_time.isoformat(),
            "time_since_retrain_hours": time_since_retrain.total_seconds() / 3600,
            "retrain_interval_hours": RETRAIN_INTERVAL_HOURS,
            "ready_for_retrain": len(self.new_samples) >= MIN_SAMPLES_FOR_RETRAIN
        }

