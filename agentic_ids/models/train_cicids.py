"""
Training script for CICIDS2017 dataset
"""
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from utils.preprocessing import DataPreprocessor
from models.model_utils import ModelTrainer
from utils.config import MODELS_DIR, TRAIN_TEST_SPLIT, RANDOM_STATE
from sklearn.model_selection import train_test_split

def load_cicids_data(data_path: str):
    """
    Load CICIDS2017 dataset
    Expected CSV format with Label column
    """
    print(f"Loading CICIDS2017 data from {data_path}...")
    
    try:
        # Try to load the dataset
        df = pd.read_csv(data_path, low_memory=False)
        print(f"Loaded {len(df)} samples with {len(df.columns)} features")
        return df
    except FileNotFoundError:
        print(f"Warning: Dataset file not found at {data_path}")
        print("Generating synthetic CICIDS2017-like data for demonstration...")
        return generate_synthetic_cicids()

def generate_synthetic_cicids(n_samples=10000):
    """Generate synthetic CICIDS2017-like data for demonstration"""
    np.random.seed(RANDOM_STATE)
    
    data = {
        'Destination Port': np.random.randint(1, 65535, n_samples),
        'Flow Duration': np.random.exponential(1000, n_samples),
        'Total Fwd Packets': np.random.poisson(10, n_samples),
        'Total Backward Packets': np.random.poisson(8, n_samples),
        'Total Length of Fwd Packets': np.random.lognormal(8, 2, n_samples),
        'Total Length of Bwd Packets': np.random.lognormal(7, 2, n_samples),
        'Fwd Packet Length Max': np.random.lognormal(6, 1.5, n_samples),
        'Fwd Packet Length Min': np.random.exponential(50, n_samples),
        'Fwd Packet Length Mean': np.random.lognormal(6, 1, n_samples),
        'Fwd Packet Length Std': np.random.exponential(100, n_samples),
        'Bwd Packet Length Max': np.random.lognormal(5, 1.5, n_samples),
        'Bwd Packet Length Min': np.random.exponential(40, n_samples),
        'Bwd Packet Length Mean': np.random.lognormal(5, 1, n_samples),
        'Bwd Packet Length Std': np.random.exponential(90, n_samples),
        'Flow Bytes/s': np.random.lognormal(10, 2, n_samples),
        'Flow Packets/s': np.random.lognormal(5, 1.5, n_samples),
        'Flow IAT Mean': np.random.exponential(100, n_samples),
        'Flow IAT Std': np.random.exponential(200, n_samples),
        'Flow IAT Max': np.random.exponential(500, n_samples),
        'Flow IAT Min': np.random.exponential(10, n_samples),
        'Fwd IAT Total': np.random.exponential(1000, n_samples),
        'Fwd IAT Mean': np.random.exponential(100, n_samples),
        'Fwd IAT Std': np.random.exponential(200, n_samples),
        'Fwd IAT Max': np.random.exponential(500, n_samples),
        'Fwd IAT Min': np.random.exponential(10, n_samples),
        'Bwd IAT Total': np.random.exponential(800, n_samples),
        'Bwd IAT Mean': np.random.exponential(90, n_samples),
        'Bwd IAT Std': np.random.exponential(180, n_samples),
        'Bwd IAT Max': np.random.exponential(400, n_samples),
        'Bwd IAT Min': np.random.exponential(8, n_samples),
    }
    
    df = pd.DataFrame(data)
    
    # Add more numeric features
    for i in range(20):
        df[f'Feature_{i}'] = np.random.normal(0, 1, n_samples)
    
    # Generate labels (75% BENIGN, 25% attack)
    labels = np.random.choice(['BENIGN', 'ATTACK'], n_samples, p=[0.75, 0.25])
    df['Label'] = labels
    
    return df

def main():
    """Main training function"""
    print("\n" + "="*60)
    print("CICIDS2017 Dataset Training")
    print("="*60 + "\n")
    
    # Data path (update this to your actual dataset path)
    data_path = Path(__file__).parent.parent.parent / "data" / "CICIDS2017.csv"
    
    # Load data
    df = load_cicids_data(str(data_path))
    
    # Preprocess
    preprocessor = DataPreprocessor()
    X, y, feature_cols = preprocessor.preprocess_cicids(df)
    
    print(f"\nPreprocessed data shape: {X.shape}")
    print(f"Number of features: {len(feature_cols)}")
    print(f"Class distribution: {np.bincount(y)}")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TRAIN_TEST_SPLIT, random_state=RANDOM_STATE, stratify=y
    )
    
    # Further split for validation
    X_train, X_val, y_train, y_val = train_test_split(
        X_train, y_train, test_size=0.2, random_state=RANDOM_STATE, stratify=y_train
    )
    
    print(f"\nTraining set: {X_train.shape[0]} samples")
    print(f"Validation set: {X_val.shape[0]} samples")
    print(f"Test set: {X_test.shape[0]} samples")
    
    # Train models
    trainer = ModelTrainer()
    best_model, best_model_name = trainer.train_all_models(X_train, y_train, X_val, y_val)
    
    # Final evaluation on test set
    print("\n" + "="*50)
    print("Final Test Set Evaluation")
    print("="*50)
    y_test_pred = best_model.predict(X_test)
    from sklearn.metrics import classification_report
    print(classification_report(y_test, y_test_pred))
    
    # Save best model
    model_path = MODELS_DIR / f"cicids_{best_model_name}.pkl"
    trainer.save_model(best_model, best_model_name, model_path)
    
    # Save preprocessor
    preprocessor_path = MODELS_DIR / "cicids_preprocessor.pkl"
    preprocessor.save_preprocessor(preprocessor_path)
    
    print(f"\nTraining completed! Model saved to {model_path}")
    print(f"Preprocessor saved to {preprocessor_path}")

if __name__ == "__main__":
    main()

