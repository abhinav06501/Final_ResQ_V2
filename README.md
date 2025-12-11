# ResQ-Net: Autonomous Disaster Response Coordination Agent

## Overview
ResQ-Net is an autonomous coordination agent designed to operate during disaster scenarios (like hurricanes) when cloud infrastructure fails. It runs on battery-powered Dell Workstations in the field, organizing drone footage and radio signals to orchestrate life-saving rescue operations.

## Architecture
- **Agent Core**: Multi-modal reasoning agent using Nvidia Llama-3.2-11b-vision-instruct
- **Modality Processing**: Drone footage analysis, radio signal processing, and sensor data fusion
- **Coordination Engine**: Autonomous decision-making for resource allocation and response prioritization
- **Frontend**: Streamlit-based user interface for field operators
- **Backend**: Python-based agent orchestration and data processing

## Key Features
1. **Offline-First Design**: No cloud dependency - runs entirely on-device
2. **Multi-Modal Input Processing**: 
   - Drone footage analysis via vision capabilities
   - Radio signal interpretation
   - Sensor data fusion
3. **Autonomous Agent Loop**: Continuous perception, reasoning, and action
4. **Resource Optimization**: Efficient coordination in battery-constrained environments
5. **Cross-Platform Support**: Mac (for development) and Dell Workstations (for field deployment)

## Tech Stack
- **Language**: Python 3.10+
- **LLM**: Nvidia Llama-3.2-11b-vision-instruct (via Ollama)
- **Frontend**: Streamlit
- **Agent Framework**: LangChain / Custom agentic patterns
- **Computer Vision**: OpenCV, PIL
- **Processing**: NumPy, SciPy

## System Requirements

### Mac (Development)
- M1/M2/M3 chip recommended
- 16GB+ RAM
- Ollama for local LLM inference
- Python 3.10+

### Dell Workstation (Field)
- GPU capability (NVIDIA preferred)
- 16GB+ RAM
- Sufficient battery for field operations
- Ollama for local LLM inference

## Setup Instructions

### 1. Environment Setup

```bash
# Clone or initialize project
cd /Users/abhinavsrivastava/Projects/ResQ-Net

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Install Ollama

**Mac:**
```bash
# Download from ollama.ai or use Homebrew
brew install ollama
ollama pull llama2-vision
# For Llama-3.2-11b: ollama pull llama:3.2-vision
```

**Dell Workstation:**
```bash
# Download from ollama.ai
# Ensure NVIDIA CUDA is installed
ollama pull llama:3.2-vision
```

### 3. Run Application

```bash
# Start Ollama service
ollama serve

# In another terminal:
streamlit run src/frontend/app.py
```

## Project Structure
```
ResQ-Net/
├── src/
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base_agent.py          # Base agent class
│   │   ├── coordinator_agent.py    # Main coordination logic
│   │   ├── vision_agent.py         # Drone footage analysis
│   │   └── signal_agent.py         # Radio signal processing
│   ├── models/
│   │   ├── __init__.py
│   │   ├── data_models.py          # Pydantic models
│   │   └── llm_client.py           # LLM interface (Ollama)
│   ├── processors/
│   │   ├── __init__.py
│   │   ├── video_processor.py      # Drone footage processing
│   │   ├── signal_processor.py     # Radio signal processing
│   │   └── sensor_fusion.py        # Multi-modal fusion
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── logging.py              # Structured logging
│   │   ├── config.py               # Configuration management
│   │   └── platform_utils.py       # Cross-platform utilities
│   └── frontend/
│       ├── app.py                  # Main Streamlit app
│       ├── pages/
│       │   ├── dashboard.py        # Status dashboard
│       │   ├── drone_analysis.py   # Drone footage viewer
│       │   ├── signal_monitor.py   # Signal monitoring
│       │   └── agent_logs.py       # Agent decision logs
│       └── components/
│           ├── metrics.py
│           └── visualizations.py
├── tests/
│   ├── __init__.py
│   ├── test_agents.py
│   ├── test_processors.py
│   └── test_integration.py
├── config/
│   ├── base_config.yaml            # Base configuration
│   ├── mac_config.yaml             # Mac-specific overrides
│   └── dell_config.yaml            # Dell-specific overrides
├── requirements.txt
├── requirements-dev.txt
├── .gitignore
├── docker-compose.yml              # Optional containerization
└── README.md
```

## Development Workflow

### Running Tests
```bash
pytest tests/ -v
```

### Code Quality
```bash
black src/
flake8 src/
mypy src/
```

### Running Agent in Debug Mode
```bash
python -m src.agents.coordinator_agent --debug
```

## Deployment

### Mac Development
```bash
source venv/bin/activate
streamlit run src/frontend/app.py
```

### Dell Workstation Field Deployment
```bash
# Ensure Ollama service is running
systemctl start ollama  # or appropriate service manager

# Run agent backend
python -m src.agents.coordinator_agent &

# Run frontend
streamlit run src/frontend/app.py
```

## Architecture Patterns

### Agent Pattern
- **Perception**: Multi-modal input processing (drone footage, signals, sensors)
- **Reasoning**: LLM-based decision making with memory of field state
- **Action**: Resource coordination and operator recommendations

### Multi-Agent Coordination
- Vision Agent: Analyzes drone footage for hazard assessment
- Signal Agent: Processes radio communications for resource locations
- Coordinator Agent: Orchestrates actions and prioritizes interventions

## Performance Considerations

### Battery Efficiency
- Batch processing of inputs (not real-time streaming)
- Selective model inference (not every frame)
- Efficient image compression for LLM processing

### Memory Management
- Rolling buffers for sensor data
- Efficient video frame caching
- Memory-mapped file access for large datasets

## Future Enhancements
- Extended offline mode with longer autonomy
- Better battery optimization
- Advanced multi-agent communication protocols
- Integration with physical rescue systems
- Real-time drone fleet coordination

## Contributing
Guidelines for contributing to ResQ-Net development.

## License
[Specify your license]

## Support
For issues or questions, contact the development team.
# Final_ResQ
# Final_ResQ


# ResQ-Net Environment Configuration
# NVIDIA Cloud API Setup (uses meta/llama-3.2-11b-vision-instruct)

# NVIDIA API Configuration
OLLAMA_BASE_URL=https://integrate.api.nvidia.com/v1
OLLAMA_API_KEY=your-nvidia-api-key-here
OLLAMA_USE_AUTH=true

# LLM Settings
LLM_MODEL=meta/llama-3.2-11b-vision-instruct

# LLM Parameters
OLLM_TIMEOUT=300
TEMPERATURE=0.3
MAX_TOKENS=2048
TOP_P=0.95

# Agent Settings
MAX_AGENT_ITERATIONS=20
AGENT_TIMEOUT=120
ENABLE_AGENT_MEMORY=true
MEMORY_MAX_SIZE=100

# Processing Settings
VIDEO_MAX_WIDTH=1280
VIDEO_MAX_HEIGHT=720
VIDEO_SAMPLE_RATE=2
SIGNAL_SAMPLE_RATE=16000

# Storage Settings
DATA_DIR=~/.resq-net/data
CACHE_DIR=~/.resq-net/cache
LOGS_DIR=~/.resq-net/logs

# Performance Settings
BATCH_SIZE=4
NUM_WORKERS=4
MAX_MEMORY_GB=8.0

# Streamlit Settings
STREAMLIT_THEME=dark
STREAMLIT_MAX_UPLOAD_SIZE=200
