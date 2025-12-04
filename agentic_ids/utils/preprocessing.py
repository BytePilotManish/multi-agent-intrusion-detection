"""
Data preprocessing utilities for NSL-KDD and CICIDS2017 datasets
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler, MinMaxScaler
from sklearn.model_selection import train_test_split
import joblib
from pathlib import Path
from utils.config import MODELS_DIR

class DataPreprocessor:
    """Handles preprocessing for IDS datasets"""
    
    def __init__(self):
        self.label_encoders = {}
        self.scaler = StandardScaler()
        self.feature_names = None
    
    def preprocess_nsl_kdd(self, df: pd.DataFrame):
        """
        Preprocess NSL-KDD dataset
        Expected columns: duration, protocol_type, service, flag, src_bytes, dst_bytes, etc.
        """
        df = df.copy()
        
        # Encode categorical features
        categorical_cols = ['protocol_type', 'service', 'flag']
        for col in categorical_cols:
            if col in df.columns:
                if col not in self.label_encoders:
                    self.label_encoders[col] = LabelEncoder()
                    df[col] = self.label_encoders[col].fit_transform(df[col].astype(str))
                else:
                    df[col] = self.label_encoders[col].transform(df[col].astype(str))
        
        # Handle target variable (attack type or normal)
        if 'label' in df.columns:
            if 'label_encoder' not in self.label_encoders:
                self.label_encoders['label'] = LabelEncoder()
            df['label_encoded'] = self.label_encoders['label'].fit_transform(df['label'])
            y = df['label_encoded'].values
        elif 'attack_type' in df.columns:
            if 'label_encoder' not in self.label_encoders:
                self.label_encoders['label'] = LabelEncoder()
            df['label_encoded'] = self.label_encoders['label'].fit_transform(df['attack_type'])
            y = df['label_encoded'].values
        else:
            # Binary classification: normal vs attack
            if 'class' in df.columns:
                y = (df['class'] != 'normal').astype(int).values
            else:
                raise ValueError("No label column found")
        
        # Select feature columns (exclude label columns)
        exclude_cols = ['label', 'attack_type', 'class', 'label_encoded', 'difficulty']
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        X = df[feature_cols].select_dtypes(include=[np.number]).fillna(0)
        
        self.feature_names = X.columns.tolist()
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        return X_scaled, y, feature_cols
    
    def preprocess_cicids(self, df: pd.DataFrame):
        """
        Preprocess CICIDS2017 dataset
        """
        df = df.copy()
        
        # CICIDS2017 typically has 'Label' column
        if 'Label' in df.columns:
            # Binary: Normal vs Attack
            y = (df['Label'] != 'BENIGN').astype(int).values
        elif 'label' in df.columns:
            y = (df['label'] != 'BENIGN').astype(int).values
        else:
            raise ValueError("No label column found in CICIDS dataset")
        
        # Select numeric features
        exclude_cols = ['Label', 'label', 'Timestamp', 'timestamp']
        feature_cols = [col for col in df.columns 
                       if col not in exclude_cols and df[col].dtype in [np.int64, np.float64]]
        
        X = df[feature_cols].fillna(0)
        self.feature_names = X.columns.tolist()
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        return X_scaled, y, feature_cols
    
    def preprocess_realtime_features(self, features: dict):
        """
        Preprocess features from real-time packet capture
        Convert dict to array matching training features
        """
        if self.feature_names is None:
            raise ValueError("Preprocessor not fitted. Train models first.")
        
        # Create feature vector
        feature_vector = []
        for feature_name in self.feature_names:
            if feature_name in features:
                feature_vector.append(features[feature_name])
            else:
                feature_vector.append(0.0)
        
        feature_array = np.array(feature_vector).reshape(1, -1)
        feature_scaled = self.scaler.transform(feature_array)
        
        return feature_scaled
    
    def save_preprocessor(self, filepath: Path):
        """Save preprocessor state"""
        joblib.dump({
            'label_encoders': self.label_encoders,
            'scaler': self.scaler,
            'feature_names': self.feature_names
        }, filepath)
    
    def load_preprocessor(self, filepath: Path):
        """Load preprocessor state"""
        data = joblib.load(filepath)
        self.label_encoders = data['label_encoders']
        self.scaler = data['scaler']
        self.feature_names = data['feature_names']

