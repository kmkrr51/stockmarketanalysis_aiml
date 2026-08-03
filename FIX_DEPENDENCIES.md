# Fix Dependency Build Errors (Windows)

**Problem:** Building statsmodels from source requires a C compiler  
**Error:** `subprocess-exited-with-error` when installing statsmodels

---

## 🔧 Solution 1: Use Pre-compiled Wheels (EASIEST ✅)

### Step 1: Upgrade pip, setuptools, and wheel
```powershell
python -m pip install --upgrade pip setuptools wheel
```

### Step 2: Use a pre-compiled version of statsmodels
```powershell
# Use version 0.14.0+ which has pre-built wheels for Windows
pip install statsmodels==0.14.0
```

### Step 3: Update requirements.txt
```txt
statsmodels==0.14.0  # Changed from 0.13.5 (has pre-built Windows wheels)
```

---

## 🛠️ Solution 2: Install Visual C++ Build Tools (If needed)

If pre-compiled wheels don't work, install the C compiler:

### Option A: Visual C++ Build Tools (Lightweight, 4 GB)
1. Download: https://visualstudio.microsoft.com/downloads/
2. Select: "Visual Studio Build Tools 2022"
3. Install with: **"Desktop development with C++"**
4. After install, restart PowerShell/CMD
5. Try installing statsmodels again

### Option B: Visual Studio Community (Full IDE, 8 GB)
1. Download: https://visualstudio.microsoft.com/vs/community/
2. Install with: **"Desktop development with C++"**
3. After install, restart PowerShell/CMD
4. Try installing statsmodels again

---

## 📝 Updated requirements.txt (Windows-Optimized)

```txt
# Core Framework
fastapi==0.104.1
uvicorn==0.24.0
pydantic==2.5.0
pydantic-settings==2.1.0
python-dotenv==1.0.0

# Database
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
alembic==1.13.0

# Caching & Task Queue
redis==5.0.1
celery==5.3.4

# Data Processing
pandas==2.1.3
numpy==1.26.2          # PINNED: <2.0.0 for thinc compatibility
packaging==23.2        # PINNED: <24.0 for langchain-core

# ML Libraries
scikit-learn==1.3.2
statsmodels==0.14.0    # CHANGED: 0.14.0 has Windows pre-built wheels
xgboost==2.0.3
lightgbm==4.0.0

# TensorFlow & Neural Networks
tensorflow==2.14.0
keras==2.14.0

# Utilities
requests==2.31.0
aiofiles==23.2.1
python-multipart==0.0.6
pytz==2023.3
python-dateutil==2.8.2
yfinance==0.2.32

# Security & Authentication
python-jose==3.3.0
passlib==1.7.4
PyJWT==2.8.1

# Logging & Monitoring
python-json-logger==2.0.7
websockets==12.0

# Testing
pytest==7.4.3
pytest-asyncio==0.21.1
pytest-cov==4.1.0

# Optional: Technical Analysis (remove ta-lib if build fails)
# ta-lib==0.4.28       # Commented out - complex Windows build
```

---

## ✅ Step-by-Step Installation

### Method 1: Clean Install (RECOMMENDED)

```powershell
# 1. Remove old virtual environment
rmdir /s venv

# 2. Create new virtual environment
python -m venv venv

# 3. Activate it
venv\Scripts\activate

# 4. Upgrade pip/setuptools/wheel
python -m pip install --upgrade pip setuptools wheel

# 5. Install from requirements
pip install -r requirements.txt

# 6. Verify
pip check
```

### Method 2: Fix Existing Environment

```powershell
# 1. Activate your venv
venv\Scripts\activate

# 2. Uninstall problematic packages
pip uninstall -y statsmodels numpy packaging

# 3. Clear cache
pip cache purge

# 4. Upgrade pip/setuptools
python -m pip install --upgrade pip setuptools wheel

# 5. Install one by one (in order)
pip install numpy==1.26.2
pip install packaging==23.2
pip install statsmodels==0.14.0

# 6. Install rest of requirements
pip install -r requirements.txt

# 7. Verify no conflicts
pip check
```

---

## 🚨 If statsmodels Still Fails

### Option 1: Skip statsmodels (if not using ARIMA)

If you're not using ARIMA models, you can skip statsmodels:

```txt
# Remove this line from requirements.txt:
# statsmodels==0.14.0

# Your ML models will still work:
# - Linear Regression (scikit-learn)
# - Random Forest (scikit-learn)
# - XGBoost
# - LSTM/GRU (TensorFlow)
```

### Option 2: Use conda instead of pip

```powershell
# Install Anaconda or Miniconda
# Then use conda to install (pre-built binaries):

conda create -n stock-pred python=3.10
conda activate stock-pred
conda install statsmodels=0.14.0
conda install -r requirements.txt
```

### Option 3: Use pre-built wheel manually

```powershell
# Download pre-built wheel from:
# https://www.lfd.uci.edu/~gohlke/pythonlibs/#statsmodels

# Download: statsmodels-0.14.0-cp310-cp310-win_amd64.whl
# Then install:
pip install statsmodels-0.14.0-cp310-cp310-win_amd64.whl
```

---

## 🔍 Troubleshooting

### Check if build tools are installed
```powershell
# Check for Visual C++ Compiler
where cl.exe

# If not found, install Visual C++ Build Tools (see Solution 2 above)
```

### Check Python version
```powershell
python --version  # Should be 3.10+
```

### Check if wheel is available
```powershell
# This will try to download pre-built wheel first
pip install --only-binary :all: statsmodels==0.14.0
```

### See actual error details
```powershell
# Install with verbose output
pip install -vvv statsmodels==0.14.0
```

---

## 📦 Alternative: Use Simpler Requirements (Minimal)

If you just want to get started quickly without complex packages:

```txt
# Minimal requirements (for prototyping)
fastapi==0.104.1
uvicorn==0.24.0
pydantic==2.5.0
pandas==2.1.3
numpy==1.26.2
scikit-learn==1.3.2
xgboost==2.0.3
requests==2.31.0
python-dotenv==1.0.0
```

Then add more packages as needed later.

---

## ✨ Recommended Path Forward

1. **Try Solution 1 first** (pre-compiled wheel)
   ```powershell
   pip install statsmodels==0.14.0
   ```

2. **If that works**, use the updated requirements.txt with statsmodels==0.14.0

3. **If that fails**, either:
   - Install Visual C++ Build Tools (Solution 2)
   - Skip statsmodels and remove from requirements.txt
   - Use Anaconda/Miniconda (pre-built binaries)

---

## 📞 Quick Reference Commands

```powershell
# Start fresh
rmdir /s venv
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
pip check

# Clean install statsmodels only
pip uninstall statsmodels
pip cache purge
pip install statsmodels==0.14.0

# Verify installation
python -c "import statsmodels; print(statsmodels.__version__)"
```

---

**Choose Solution 1 first (pre-compiled wheel) - it's the easiest!**

Let me know if you hit any other issues! 🚀
