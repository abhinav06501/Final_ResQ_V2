# How to Run ResQ-Net

## 📘 Complete Deployment Guide

**For comprehensive setup instructions for both Mac and Dell machines, including step-by-step guides and troubleshooting, see [DEPLOY_GUIDE.md](DEPLOY_GUIDE.md)**

This file contains:
- ✅ Mac setup (3 terminals)
- ✅ Dell setup (4 terminals)
- ✅ Event day checklist
- ✅ Demo flow instructions
- ✅ Troubleshooting guide
- ✅ Configuration reference
- ✅ All quick commands

---

## Quick Start (3 Steps)

### Step 1: Activate Virtual Environment
```bash
cd /Users/abhinavsrivastava/Projects/ResQ-Net
source .venv/bin/activate
```

### Step 2: Start Ollama Service (in a new terminal)
```bash
cd /Users/abhinavsrivastava/Projects/ResQ-Net
source .venv/bin/activate
ollama serve
```

### Step 3: Start the Web Application (in another new terminal)
```bash
cd /Users/abhinavsrivastava/Projects/ResQ-Net
source .venv/bin/activate
streamlit run src/frontend/app.py
```

The application will open in your browser at `http://localhost:8501`

---

## Running Methods

### Method 1: Web Interface (Recommended for Operators)

**Start the interactive Streamlit dashboard:**
```bash
cd /Users/abhinavsrivastava/Projects/ResQ-Net
source .venv/bin/activate
streamlit run src/frontend/app.py
```

**What you'll see:**
- Dashboard with resource status
- Drone footage analysis interface
- Signal monitoring interface
- Active operations list
- Agent logs viewer
- Real-time coordinator status

**Browser Access:**
- Local: http://localhost:8501
- Network: http://<your-machine-ip>:8501

---

### Method 2: Standalone Agent Demo (For Testing/Development)

**Run the agent without the web interface:**
```bash
cd /Users/abhinavsrivastava/Projects/ResQ-Net
source .venv/bin/activate
python run_agent.py
```

**Available commands:**
```bash
# Run coordinator demo
python run_agent.py --mode coordinator

# Run vision agent demo
python run_agent.py --mode vision

# Run integration test
python run_agent.py --mode integration
```

---

### Method 3: Python Script (Programmatic Usage)

**Create a script to use ResQ-Net agents directly:**

```python
from src.agents.coordinator_agent import CoordinatorAgent
from src.agents.vision_agent import VisionAgent
from src.utils.config import config

# Initialize agents
coordinator = CoordinatorAgent()
vision_agent = VisionAgent()

# Register resources
coordinator.register_resource("drone_1", "drone", 40.7128, -74.0060)
coordinator.register_resource("team_1", "rescue_team", 40.7128, -74.0060)

# Create operations
operation = coordinator.create_operation(
    operation_type="search_and_rescue",
    location_lat=40.7128,
    location_lon=-74.0060,
    priority="critical",
    description="Building collapse rescue"
)

# Assign resources
coordinator.assign_resource_to_operation(operation.operation_id, "drone_1")

# Get status
print(coordinator.get_active_operations())
print(coordinator.get_available_resources())
```

---

### Method 4: Docker (For Deployment)

**Build and run with Docker:**

```bash
# Build image
docker build -t resq-net:latest .

# Run container with docker-compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop container
docker-compose down
```

---

## Prerequisites

### 1. Check Virtual Environment is Active
```bash
which python
# Should show: /Users/abhinavsrivastava/Projects/ResQ-Net/.venv/bin/python
```

### 2. Verify Dependencies are Installed
```bash
source .venv/bin/activate
pip list | grep -E "streamlit|pydantic|requests"
```

### 3. Check Ollama is Installed
```bash
ollama --version
```

### 4. Verify API Key Configuration
```bash
# Check if .env file exists
ls -la /Users/abhinavsrivastava/Projects/ResQ-Net/.env

# Verify API key is loaded
source .venv/bin/activate
python -c "from src.utils.config import config; print(f'API Key configured: {bool(config.ollama_api_key)}')"
```

---

## Troubleshooting

### Issue: "streamlit command not found"
**Solution:**
```bash
# Make sure virtual environment is activated
source .venv/bin/activate

# Reinstall streamlit
pip install streamlit==1.28.1
```

### Issue: "ModuleNotFoundError: No module named 'src'"
**Solution:**
```bash
# Make sure you're in the project root directory
cd /Users/abhinavsrivastava/Projects/ResQ-Net

# Verify the src directory exists
ls -la src/
```

### Issue: "Connection refused" or "Ollama not available"
**Solution:**
```bash
# Start Ollama service in a separate terminal
ollama serve

# Verify Ollama is running
curl http://localhost:11434/api/tags
```

### Issue: "API Key authentication failed"
**Solution:**
```bash
# Verify .env file exists with correct API key
cat .env | grep OLLAMA_API_KEY

# Check if API key is properly loaded
source .venv/bin/activate
python -c "from src.utils.config import config; print(f'Auth enabled: {config.ollama_use_auth}'); print(f'API Key: {config.ollama_api_key[:20]}...')"
```

### Issue: Port 8501 already in use
**Solution:**
```bash
# Run on different port
streamlit run src/frontend/app.py --server.port 8502

# Or find and kill process using port 8501
lsof -i :8501
kill -9 <PID>
```

### Issue: Out of memory errors
**Solution:**
```bash
# Reduce batch size and workers in .env
BATCH_SIZE=2
NUM_WORKERS=2
MAX_MEMORY_GB=4.0

# Restart the application
```

---

## Running Tests

### Run All Tests
```bash
cd /Users/abhinavsrivastava/Projects/ResQ-Net
source .venv/bin/activate
python -m pytest tests/ -v
```

### Run Specific Test File
```bash
python -m pytest tests/test_agents.py -v
python -m pytest tests/test_integration.py -v
```

### Run with Coverage Report
```bash
python -m pytest tests/ --cov=src --cov-report=html
# Open htmlcov/index.html in browser
```

---

## Performance Tuning

### For Mac (Development)
Edit `.env`:
```env
BATCH_SIZE=2
NUM_WORKERS=2
MAX_MEMORY_GB=6.0
```

### For Dell Workstation (Production)
Edit `.env`:
```env
BATCH_SIZE=8
NUM_WORKERS=8
MAX_MEMORY_GB=14.0
```

---

## Configuration Files

### Primary Configuration: `.env`
Contains:
- `OLLAMA_API_KEY` - Authentication for Ollama
- `OLLAMA_USE_AUTH` - Enable/disable authentication
- `OLLAMA_BASE_URL` - Ollama endpoint (local or remote)
- `LLM_MODEL` - Model to use (default: llama:3.2-vision)
- Performance settings

### System Configuration: `config/` directory
- `base_config.yaml` - Default settings
- `mac_config.yaml` - Mac-specific optimizations
- `dell_config.yaml` - Dell workstation optimizations

---

## Common Use Cases

### 1. Development & Testing
```bash
# Activate environment
source .venv/bin/activate

# Run tests
pytest tests/ -v

# Start Ollama
ollama serve  # in terminal 1

# Run web interface
streamlit run src/frontend/app.py  # in terminal 2
```

### 2. Field Deployment
```bash
# On Dell Workstation
source .venv/bin/activate

# Start Ollama with remote API key
ollama serve

# Start web interface for field operators
streamlit run src/frontend/app.py --server.port 8501
```

### 3. Integration with Other Systems
```bash
# Use agents programmatically
from src.agents.coordinator_agent import CoordinatorAgent
from src.models.data_models import DroneFrame

coordinator = CoordinatorAgent()
# ... integrate with your system
```

### 4. Custom Data Analysis
```bash
# Use vision agent to analyze images
from src.agents.vision_agent import VisionAgent

vision = VisionAgent()
result = vision.analyze_image("path/to/image.jpg", "What do you see?")
print(result)
```

---

## Monitoring & Logs

### View Application Logs
```bash
# Logs are stored in ~/.resq-net/logs/
cat ~/.resq-net/logs/resq_net.log

# Follow logs in real-time
tail -f ~/.resq-net/logs/resq_net.log
```

### Enable Debug Mode
Edit `.env`:
```env
DEBUG=true
```

Then run:
```bash
streamlit run src/frontend/app.py --logger.level=debug
```

---

## Stopping the Application

### Stop Streamlit
- Press `Ctrl+C` in the Streamlit terminal

### Stop Ollama
- Press `Ctrl+C` in the Ollama terminal
- Or: `killall ollama`

### Stop Everything
```bash
# Kill all Python processes
pkill -f streamlit
pkill -f ollama
pkill -f pytest
```

---

## Next Steps

1. **Explore the Web Interface**: Navigate through Dashboard, Drone Analysis, Signal Monitor, Operations, and Agent Logs pages
2. **Run the Demo**: Use `python run_agent.py --mode coordinator` to see agents in action
3. **Analyze Sample Data**: Upload drone footage or radio signal data
4. **Customize Agents**: Modify agent logic in `src/agents/`
5. **Deploy to Dell**: Follow DEPLOYMENT.md for field deployment instructions

---

**For more detailed information, see:**
- `README.md` - Project overview
- `DEPLOYMENT.md` - Deployment guide
- `API_REFERENCE.md` - Agent APIs
- `API_KEY_INTEGRATION.md` - API key setup

