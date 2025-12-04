"""
Model utilities for training and evaluation
"""
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
import xgboost as xgb
import joblib
from pathlib import Path
from utils.config import MODELS_DIR, RANDOM_STATE

class ModelTrainer:
    """Train and evaluate ML models for IDS"""
    
    def __init__(self):
        self.models = {}
        self.best_model = None
        self.best_model_name = None
        self.best_score = 0.0
    
    def train_random_forest(self, X_train, y_train, X_val, y_val):
        """Train Random Forest model"""
        print("Training Random Forest...")
        model = RandomForestClassifier(
            n_estimators=100,
            max_depth=20,
            random_state=RANDOM_STATE,
            n_jobs=-1
        )
        model.fit(X_train, y_train)
        
        y_pred = model.predict(X_val)
        metrics = self._evaluate(y_val, y_pred)
        
        self.models['random_forest'] = {
            'model': model,
            'metrics': metrics
        }
        
        if metrics['f1_score'] > self.best_score:
            self.best_score = metrics['f1_score']
            self.best_model = model
            self.best_model_name = 'random_forest'
        
        return model, metrics
    
    def train_gradient_boosting(self, X_train, y_train, X_val, y_val):
        """Train Gradient Boosting model"""
        print("Training Gradient Boosting...")
        model = GradientBoostingClassifier(
            n_estimators=100,
            max_depth=5,
            learning_rate=0.1,
            random_state=RANDOM_STATE
        )
        model.fit(X_train, y_train)
        
        y_pred = model.predict(X_val)
        metrics = self._evaluate(y_val, y_pred)
        
        self.models['gradient_boosting'] = {
            'model': model,
            'metrics': metrics
        }
        
        if metrics['f1_score'] > self.best_score:
            self.best_score = metrics['f1_score']
            self.best_model = model
            self.best_model_name = 'gradient_boosting'
        
        return model, metrics
    
    def train_xgboost(self, X_train, y_train, X_val, y_val):
        """Train XGBoost model"""
        print("Training XGBoost...")
        model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=RANDOM_STATE,
            eval_metric='logloss'
        )
        model.fit(X_train, y_train)
        
        y_pred = model.predict(X_val)
        metrics = self._evaluate(y_val, y_pred)
        
        self.models['xgboost'] = {
            'model': model,
            'metrics': metrics
        }
        
        if metrics['f1_score'] > self.best_score:
            self.best_score = metrics['f1_score']
            self.best_model = model
            self.best_model_name = 'xgboost'
        
        return model, metrics
    
    def train_neural_network(self, X_train, y_train, X_val, y_val):
        """Train Neural Network (MLP) model"""
        print("Training Neural Network...")
        model = MLPClassifier(
            hidden_layer_sizes=(100, 50),
            max_iter=500,
            random_state=RANDOM_STATE,
            learning_rate_init=0.001,
            early_stopping=True,
            validation_fraction=0.1
        )
        model.fit(X_train, y_train)
        
        y_pred = model.predict(X_val)
        metrics = self._evaluate(y_val, y_pred)
        
        self.models['neural_network'] = {
            'model': model,
            'metrics': metrics
        }
        
        if metrics['f1_score'] > self.best_score:
            self.best_score = metrics['f1_score']
            self.best_model = model
            self.best_model_name = 'neural_network'
        
        return model, metrics
    
    def train_all_models(self, X_train, y_train, X_val, y_val):
        """Train all models and select the best one"""
        print("\n" + "="*50)
        print("Training All Models")
        print("="*50 + "\n")
        
        self.train_random_forest(X_train, y_train, X_val, y_val)
        self.train_gradient_boosting(X_train, y_train, X_val, y_val)
        self.train_xgboost(X_train, y_train, X_val, y_val)
        self.train_neural_network(X_train, y_train, X_val, y_val)
        
        print("\n" + "="*50)
        print("Model Comparison")
        print("="*50)
        for model_name, model_data in self.models.items():
            metrics = model_data['metrics']
            print(f"\n{model_name.upper()}:")
            print(f"  Accuracy:  {metrics['accuracy']:.4f}")
            print(f"  Precision: {metrics['precision']:.4f}")
            print(f"  Recall:    {metrics['recall']:.4f}")
            print(f"  F1-Score:  {metrics['f1_score']:.4f}")
        
        print(f"\n{'='*50}")
        print(f"Best Model: {self.best_model_name.upper()} (F1: {self.best_score:.4f})")
        print(f"{'='*50}\n")
        
        return self.best_model, self.best_model_name
    
    def _evaluate(self, y_true, y_pred):
        """Evaluate model performance"""
        return {
            'accuracy': accuracy_score(y_true, y_pred),
            'precision': precision_score(y_true, y_pred, average='weighted', zero_division=0),
            'recall': recall_score(y_true, y_pred, average='weighted', zero_division=0),
            'f1_score': f1_score(y_true, y_pred, average='weighted', zero_division=0)
        }
    
    def save_model(self, model, model_name: str, filepath: Path):
        """Save trained model"""
        joblib.dump(model, filepath)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath: Path):
        """Load trained model"""
        return joblib.load(filepath)

