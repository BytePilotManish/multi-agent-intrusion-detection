# Virtual Environment Setup Guide

## Python Version Requirements

**Required Python Version: 3.8 - 3.11**

- **Recommended: Python 3.10 or 3.11** (best compatibility)
- **Minimum: Python 3.8**
- **Maximum: Python 3.11** (TensorFlow 2.13+ supports up to Python 3.11)

### Why These Versions?

- **scikit-learn>=1.3.0**: Requires Python 3.8+
- **pandas>=2.0.0**: Requires Python 3.8+
- **tensorflow>=2.13.0**: Supports Python 3.8-3.11
- **torch>=2.0.0**: Requires Python 3.8+
- **xgboost>=2.0.0**: Requires Python 3.8+

## Virtual Environment Setup

### Windows (PowerShell)

1. **Navigate to project directory:**
   ```powershell
   cd agentic_ids
   ```

2. **Create virtual environment:**
   ```powershell
   python -m venv venv
   ```

3. **Activate virtual environment:**
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

4. **Upgrade pip (optional but recommended):**
   ```powershell
   python -m pip install --upgrade pip
   ```

5. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

### Linux/Mac

1. **Navigate to project directory:**
   ```bash
   cd agentic_ids
   ```

2. **Create virtual environment:**
   ```bash
   python3 -m venv venv
   ```

3. **Activate virtual environment:**
   ```bash
   source venv/bin/activate
   ```

4. **Upgrade pip:**
   ```bash
   pip install --upgrade pip
   ```

5. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Verify Installation

After installation, verify all packages are installed correctly:

```python
python -c "import sklearn, pandas, numpy, xgboost, tensorflow, torch, scapy; print('All packages imported successfully!')"
```

## Using the Virtual Environment

### Activate (Windows PowerShell):
```powershell
.\venv\Scripts\Activate.ps1
```

### Activate (Windows CMD):
```cmd
venv\Scripts\activate.bat
```

### Activate (Linux/Mac):
```bash
source venv/bin/activate
```

### Deactivate:
```bash
deactivate
```

## Current Setup Status

✅ Virtual environment created: `agentic_ids/venv/`
✅ All dependencies installed successfully
✅ Python version: 3.10.9 (compatible)

## Next Steps

1. **Train models** (optional - uses synthetic data if datasets not found):
   ```powershell
   python models/train_nsl_kdd.py
   python models/train_cicids.py
   ```

2. **Run the IDS system:**
   ```powershell
   python main.py nsl_kdd
   ```

## Troubleshooting

### If you get "Execution Policy" error on Windows:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### If Python version is incompatible:
- Install Python 3.10 or 3.11 from [python.org](https://www.python.org/downloads/)
- Make sure to check "Add Python to PATH" during installation

### If packages fail to install:
- Upgrade pip: `python -m pip install --upgrade pip`
- Try installing packages individually
- Check your internet connection

