"""
Training script for NSL-KDD dataset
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

def load_nsl_kdd_data(data_path: str):
    """
    Load NSL-KDD dataset
    Expected CSV format with columns: duration, protocol_type, service, flag, etc.
    """
    print(f"Loading NSL-KDD data from {data_path}...")
    
    # Try to load the dataset
    try:
        df = pd.read_csv(data_path)
        print(f"Loaded {len(df)} samples with {len(df.columns)} features")
        return df
    except FileNotFoundError:
        print(f"Warning: Dataset file not found at {data_path}")
        print("Generating synthetic NSL-KDD-like data for demonstration...")
        return generate_synthetic_nsl_kdd()

def generate_synthetic_nsl_kdd(n_samples=10000):
    """Generate synthetic NSL-KDD-like data for demonstration"""
    np.random.seed(RANDOM_STATE)
    
    protocols = ['tcp', 'udp', 'icmp']
    services = ['http', 'smtp', 'ftp', 'ssh', 'telnet', 'dns']
    flags = ['SF', 'S0', 'REJ', 'RSTR', 'RSTO']
    
    data = {
        'duration': np.random.exponential(0.5, n_samples),
        'protocol_type': np.random.choice(protocols, n_samples),
        'service': np.random.choice(services, n_samples),
        'flag': np.random.choice(flags, n_samples),
        'src_bytes': np.random.lognormal(7, 2, n_samples),
        'dst_bytes': np.random.lognormal(6, 2, n_samples),
        'land': np.random.choice([0, 1], n_samples, p=[0.99, 0.01]),
        'wrong_fragment': np.random.poisson(0.1, n_samples),
        'urgent': np.random.poisson(0.01, n_samples),
        'hot': np.random.poisson(0.1, n_samples),
        'num_failed_logins': np.random.poisson(0.05, n_samples),
        'logged_in': np.random.choice([0, 1], n_samples, p=[0.3, 0.7]),
        'num_compromised': np.random.poisson(0.1, n_samples),
        'root_shell': np.random.choice([0, 1], n_samples, p=[0.95, 0.05]),
        'su_attempted': np.random.choice([0, 1], n_samples, p=[0.98, 0.02]),
        'num_root': np.random.poisson(0.1, n_samples),
        'num_file_creations': np.random.poisson(0.05, n_samples),
        'num_shells': np.random.poisson(0.01, n_samples),
        'num_access_files': np.random.poisson(0.05, n_samples),
        'num_outbound_cmds': np.random.poisson(0.01, n_samples),
        'is_host_login': np.random.choice([0, 1], n_samples, p=[0.9, 0.1]),
        'is_guest_login': np.random.choice([0, 1], n_samples, p=[0.95, 0.05]),
    }
    
    df = pd.DataFrame(data)
    
    # Add more numeric features
    for i in range(10):
        df[f'feature_{i}'] = np.random.normal(0, 1, n_samples)
    
    # Generate labels (80% normal, 20% attack)
    attack_types = ['normal', 'dos', 'probe', 'r2l', 'u2r']
    labels = np.random.choice(attack_types, n_samples, p=[0.8, 0.1, 0.05, 0.03, 0.02])
    df['label'] = labels
    
    return df

def main():
    """Main training function"""
    print("\n" + "="*60)
    print("NSL-KDD Dataset Training")
    print("="*60 + "\n")
    
    # Data path (update this to your actual dataset path)
    data_path = Path(__file__).parent.parent.parent / "data" / "KDDTrain+.csv"
    
    # Load data
    df = load_nsl_kdd_data(str(data_path))
    
    # Preprocess
    preprocessor = DataPreprocessor()
    X, y, feature_cols = preprocessor.preprocess_nsl_kdd(df)
    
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
    model_path = MODELS_DIR / f"nsl_kdd_{best_model_name}.pkl"
    trainer.save_model(best_model, best_model_name, model_path)
    
    # Save preprocessor
    preprocessor_path = MODELS_DIR / "nsl_kdd_preprocessor.pkl"
    preprocessor.save_preprocessor(preprocessor_path)
    
    print(f"\nTraining completed! Model saved to {model_path}")
    print(f"Preprocessor saved to {preprocessor_path}")

if __name__ == "__main__":
    main()

