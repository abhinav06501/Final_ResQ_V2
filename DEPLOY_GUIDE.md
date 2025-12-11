# ResQ-Net Complete Deployment & Quick Start Guide

## 🎯 Quick Navigation
- **Mac Users**: Jump to [Section 2: Mac Setup & Run](#section-2-mac-setup--run)
- **Dell Hackathon Users**: Jump to [Section 3: Dell Setup & Run](#section-3-dell-hackathon-setup--run)
- **Event Day**: Jump to [Section 4: Event Day Checklist](#section-4-event-day-checklist)
- **Troubleshooting**: Jump to [Section 5: Troubleshooting](#section-5-troubleshooting)

---

## Section 1: Project Overview

### What is ResQ-Net?
ResQ-Net is an emergency response coordination AI system that combines:
- **Vision Analysis**: AI-powered image analysis for emergency scenes
- **Audio Transcription**: Speech-to-text for survivor calls and distress signals
- **Decision Making**: Integrated assessment for rescue operation planning
- **Resource Coordination**: AI-powered resource allocation and prioritization

### Architecture
```
ResQ-Net uses two deployment modes:

MAC MODE (Cloud APIs):
  User Input → Streamlit UI → NVIDIA Cloud LLM → Whisper (local audio) → Output

DELL MODE (Local Models):
  User Input → Streamlit UI → Ollama (local LLM) → Parakeet-CTC (local audio) → Output
```

### Key Technologies
- Python 3.13.3
- Streamlit (Web UI)
- NVIDIA Llama 3.2 11B Vision (Cloud or Local via Ollama)
- OpenAI Whisper (Mac audio)
- NVIDIA Parakeet-CTC-ASR (Dell audio)
- Pydantic (Configuration management)

---

## Section 2: Mac Setup & Run

### ✅ Prerequisites Check
Run this to verify your Mac is ready:
```bash
cd /Users/abhinavsrivastava/Projects/ResQ-Net
bash verify_ready.sh
```

Expected output: "All checks passed! You're ready for the hackathon!" ✓

### 📦 One-Time Setup (First Time Only)

#### Step 1: Activate Virtual Environment
```bash
cd /Users/abhinavsrivastava/Projects/ResQ-Net
source .venv/bin/activate
```

#### Step 2: Verify Dependencies
```bash
pip list | grep -E "streamlit|pydantic|requests|numpy"
```

#### Step 3: Verify Configuration
The default configuration uses **Cloud APIs** (Mac mode). No changes needed!

To verify:
```bash
cat src/utils/config.py | grep "use_local_models"
# Should show: use_local_models: bool = False
```

### 🚀 Running on Mac (Every Time)

#### Terminal 1: Start Ollama Service
```bash
cd /Users/abhinavsrivastava/Projects/ResQ-Net
source .venv/bin/activate
ollama serve
```

Wait for: `Listening on 127.0.0.1:11434`

#### Terminal 2: Start ResQ-Net Application
```bash
cd /Users/abhinavsrivastava/Projects/ResQ-Net
source .venv/bin/activate
python -m streamlit run src/frontend/app.py
```

Wait for: `You can now view your Streamlit app in your browser at http://localhost:8501`

#### Terminal 3: Open in Browser
```bash
# Automatically opens, or manually navigate to:
http://localhost:8501
```

### 📱 Using ResQ-Net on Mac

1. **Upload Image**: Drag & drop an emergency scene photo (JPG/PNG)
2. **Upload Audio**: Drag & drop an audio file (WAV/MP3)
3. **View Analysis**: See findings and integrated assessment
4. **Check Results**: Image analysis, transcription, and rescue plan

**Expected Performance**:
- Image analysis: 10-20 seconds (first call slower due to cloud API initialization)
- Audio transcription: 5-10 seconds (Whisper local model)
- Integrated assessment: 2-3 seconds

---

## Section 3: Dell Hackathon Setup & Run

### ✅ Pre-Event Setup (Do This the Day Before)

#### Step 1: Clone/Pull ResQ-Net
```bash
cd /Users/abhinavsrivastava/Projects/ResQ-Net
git pull origin main
```

#### Step 2: Install Ollama (If Not Already Done)
```bash
# Download from: https://ollama.ai
# Or if using Homebrew:
brew install ollama
```

Verify:
```bash
ollama --version
```

#### Step 3: Download Vision Model from NVIDIA Build
Models will be downloaded from build.nvidia.com and integrated into the application.

**Option A - Download Pre-built Model from NVIDIA Build** (Recommended):
```bash
# Visit: https://build.nvidia.com
# Download: llama-3.2-11b-vision-instruct model
# Save to: ~/nvidia-models/llama-3.2-11b-vision-instruct
mkdir -p ~/nvidia-models
cd ~/nvidia-models
# Download the model from build.nvidia.com
```

**Option B - Using Ollama with NVIDIA Registry**:
If Ollama is configured with NVIDIA registry, you can pull:
```bash
ollama pull nvidia/llama-3.2-11b-vision-instruct
```

This takes ~5-10 minutes. You should see download progress indicating successful retrieval.

#### Step 4: Download Audio Model from NVIDIA Build
The Parakeet-CTC-ASR audio transcription model will be downloaded from build.nvidia.com.

**Option A - Download Pre-built Model from NVIDIA Build** (Recommended):
```bash
# Visit: https://build.nvidia.com
# Download: parakeet-ctc-asr model
# Save to: ~/nvidia-models/parakeet-ctc-asr
cd ~/nvidia-models
# Download the model from build.nvidia.com
# Verify download:
ls -la ~/nvidia-models/parakeet-ctc-asr
```

**Option B - From Hugging Face (Alternative)**:
```bash
cd ~
git clone https://huggingface.co/nvidia/parakeet-ctc-asr
cd parakeet-ctc-asr
# Note this path for next step
```

**Option C - If already available locally**, note the path.

#### Step 5: Configure ResQ-Net for Local Models

Edit `src/utils/config.py`:
```bash
nano src/utils/config.py
```

Find line ~33 and change:
```python
# BEFORE:
use_local_models: bool = False

# AFTER:
use_local_models: bool = True
```

Also update the model paths (around line 35-40) to point to your downloaded models from build.nvidia.com:
```python
local_llm_base_url: str = "http://localhost:11434"  # Ollama endpoint
local_llm_model: str = "llama-3.2-11b-vision-instruct"  # Model name
local_audio_model: str = "nvidia/parakeet-ctc-asr"  # Model name
local_audio_model_path: Optional[str] = "/path/to/parakeet-ctc-asr"  # Path to Parakeet model from build.nvidia.com
```

**Important**: Update `local_audio_model_path` with your actual path:
- If from build.nvidia.com: `/path/to/nvidia-models/parakeet-ctc-asr`
- If from Hugging Face: `~/parakeet-ctc-asr`

Example:
```python
local_audio_model_path: Optional[str] = "~/nvidia-models/parakeet-ctc-asr"
```

Save: Press `Ctrl+X`, then `Y`, then `Enter`

#### Step 6: Verify All Tests Pass
```bash
source .venv/bin/activate
pytest tests/ -q
```

Expected: `12 passed`

#### Step 7: Test Configuration
```bash
python -c "from src.utils.config import config; print('✓ Config loaded'); print(f'Local mode: {config.use_local_models}'); print(f'LLM Config: {config.get_ollama_config()}')"
```

Expected output:
```
✓ Config loaded
Local mode: True
LLM Config: {'base_url': 'http://localhost:11434', 'model': 'llama-3.2-11b-vision-instruct'}
```

### 🚀 Running on Dell (Every Time)

#### Terminal 1: Start Ollama Service
```bash
cd /Users/abhinavsrivastava/Projects/ResQ-Net
source .venv/bin/activate
ollama serve
```

Wait for: `Listening on 127.0.0.1:11434`

#### Terminal 2: Verify Models Available
```bash
curl http://localhost:11434/api/tags
```

Should return JSON with `llama-3.2-11b-vision-instruct` in the list.

#### Terminal 3: Start ResQ-Net Application
```bash
cd /Users/abhinavsrivastava/Projects/ResQ-Net
source .venv/bin/activate
python -m streamlit run src/frontend/app.py
```

Wait for: `You can now view your Streamlit app in your browser at http://localhost:8501`

#### Terminal 4: Open in Browser
```bash
# Navigate to:
http://localhost:8501
```

### 📱 Using ResQ-Net on Dell

Same as Mac:
1. **Upload Image**: Drag & drop an emergency scene photo
2. **Upload Audio**: Drag & drop an audio file
3. **View Analysis**: See findings powered by local LLMs
4. **Check Results**: Image analysis, transcription, and rescue plan

**Expected Performance**:
- Image analysis: 10-20 seconds (first call slower due to model load)
- Audio transcription: 5-10 seconds (Parakeet local model)
- Integrated assessment: 2-3 seconds

---

## Section 4: Event Day Checklist

### 📋 Day Before (Setup)

#### On Mac
- [ ] Pull latest code: `git pull origin main`
- [ ] Run tests: `pytest tests/ -q` → Should show 12/12 passing
- [ ] Test Streamlit: `streamlit run src/frontend/app.py`
- [ ] Test with sample image (verify cloud API)
- [ ] Test with sample audio (verify Whisper)
- [ ] Close application
- [ ] Verify `use_local_models = False` in config.py

#### On Dell
- [ ] Pull latest code: `git pull origin main`
- [ ] Verify Ollama installed: `ollama --version`
- [ ] Verify model downloaded: `ollama list`
- [ ] Verify Parakeet path in config.py
- [ ] Run tests: `pytest tests/ -q` → Should show 12/12 passing
- [ ] Test Streamlit: `streamlit run src/frontend/app.py`
- [ ] Test with sample image (verify local LLM)
- [ ] Test with sample audio (verify Parakeet)
- [ ] Close application
- [ ] Verify `use_local_models = True` in config.py

### 🎬 Event Day (2 Hours Before Demo)

#### On Dell Machine (Terminal 1)
```bash
cd /Users/abhinavsrivastava/Projects/ResQ-Net
source .venv/bin/activate
ollama serve
```
✓ Wait for: "Listening on 127.0.0.1:11434"
✓ Keep open during event

#### On Dell Machine (Terminal 2)
```bash
cd /Users/abhinavsrivastava/Projects/ResQ-Net
source .venv/bin/activate
python -m streamlit run src/frontend/app.py
```
✓ Wait for: "You can now view your Streamlit app"
✓ Note the URL (http://localhost:8501)
✓ Keep open during event

#### Browser Setup (Terminal 3)
```bash
# Verify Ollama is responsive
curl http://localhost:11434/api/tags
```
✓ Should return JSON with model information

#### Pre-Demo Checks (5 minutes before)
- [ ] Ollama running (Terminal 1)
- [ ] Streamlit running (Terminal 2)
- [ ] Browser at http://localhost:8501
- [ ] Page loads without errors
- [ ] Upload areas visible
- [ ] Sample image file ready
- [ ] Sample audio file ready

### 🎯 Demo Flow (15 minutes total)

#### Introduction (1 min)
- Explain ResQ-Net purpose
- Explain multi-modal capability
- Show "Same code, different hardware" insight

#### Image Analysis Demo (3 min)
```
1. Point to upload area
2. Drag and drop image file
3. Wait for analysis (10-20 sec)
4. Explain findings (hazards, resources, priority)
5. Highlight analysis quality
```

#### Audio Transcription Demo (3 min)
```
1. Clear previous results
2. Point to audio upload area
3. Drag and drop audio file
4. Wait for transcription (5-10 sec)
5. Read transcribed text
6. Highlight extracted information
```

#### Integrated Assessment Demo (3 min)
```
1. Show combined results
2. Highlight rescue operation plan
3. Point out resource recommendations
4. Emphasize decision-making capability
```

#### Technical Highlight (2 min)
- Show config.py with `use_local_models: bool = True`
- Explain same codebase runs on Mac with cloud APIs
- Emphasize flexibility and production-readiness

#### Q&A (2-3 min)
- Be ready to discuss differences between Mac and Dell
- Explain model performance trade-offs
- Discuss scaling to other emergency types

---

## Section 5: Troubleshooting

### On Mac

#### ❌ "NVIDIA API Key not found"
**Solution**: 
```bash
# Check if key is set
echo $OLLAMA_API_KEY

# If empty, set it:
export OLLAMA_API_KEY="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"

# Or add to .env file:
echo 'OLLAMA_API_KEY=nvapi-...' >> .env
source .env
```

#### ❌ "Ollama not responding"
**Solution**:
```bash
# Restart Ollama (Terminal 1)
# Kill: Ctrl+C
ollama serve

# Wait 10 seconds
# Check connection in another terminal:
curl http://localhost:11434/api/tags
```

#### ❌ "Streamlit page won't load"
**Solution**:
```bash
# Restart Streamlit (Terminal 2)
# Kill: Ctrl+C
# Wait 5 seconds
python -m streamlit run src/frontend/app.py

# Refresh browser: Cmd+R
```

#### ❌ "Image upload fails"
**Solution**:
- Check Terminal 1 logs for Ollama errors
- Check Terminal 2 logs for Streamlit errors
- Verify image format (JPG/PNG supported)
- Try different image file

#### ❌ "Whisper transcription too slow"
**Note**: First run may be slow (model load). Subsequent runs are faster.

---

### On Dell

#### ❌ "Connection refused to localhost:11434"
**Solution**:
```bash
# Ollama not running! In Terminal 1:
ollama serve

# Wait 10 seconds
# Test in Terminal 3:
curl http://localhost:11434/api/tags
```

#### ❌ "Model not found" error
**Solution**:
```bash
# Download missing model:
ollama pull llama-3.2-11b-vision-instruct

# Verify it's there:
ollama list
```

#### ❌ "Audio model path not found"
**Solution**:
```bash
# Check path in config.py
nano src/utils/config.py

# Find and verify:
local_audio_model_path: Optional[str] = "/correct/path/to/parakeet-ctc-asr"

# Test path exists:
ls -la /path/to/parakeet-ctc-asr
```

#### ❌ "use_local_models flag not working"
**Solution**:
```bash
# Verify config.py has been saved correctly:
cat src/utils/config.py | grep "use_local_models"

# Should show: use_local_models: bool = True

# Test configuration loads:
python -c "from src.utils.config import config; print(config.use_local_models)"
```

#### ❌ "Streamlit freezes during analysis"
**Solution**:
```bash
# Kill and restart (Terminal 2):
# Ctrl+C
python -m streamlit run src/frontend/app.py

# Check Ollama is still running (Terminal 1)
```

#### ❌ "Very slow first call (normal behavior)"
**Note**: First model load is slow but worth it for performance. Explain to judges:
- First call: ~20 seconds (model initialization)
- Subsequent calls: ~5-10 seconds (cached model)
- Trade-off: Local processing = privacy + no cloud dependency

---

## Section 6: Configuration Reference

### Configuration File Location
```
src/utils/config.py (Lines 25-45)
```

### Key Configuration Fields

#### Mode Selection
```python
use_local_models: bool = False  # False = Mac (cloud), True = Dell (local)
```

#### Cloud Mode (Mac)
```python
ollama_base_url: str = "https://integrate.api.nvidia.com/v1"
llm_model: str = "meta/llama-3.2-11b-vision-instruct"
ollama_api_key: str = "nvapi-..."  # NVIDIA API key
```

#### Local Mode (Dell) - Models from build.nvidia.com
```python
local_llm_base_url: str = "http://localhost:11434"  # Ollama endpoint for LLM
local_llm_model: str = "llama-3.2-11b-vision-instruct"  # Model from build.nvidia.com
local_audio_model: str = "nvidia/parakeet-ctc-asr"  # Model name
local_audio_model_path: Optional[str] = "~/nvidia-models/parakeet-ctc-asr"  # Path to Parakeet from build.nvidia.com
```

### Environment Variables
```bash
RESQ_USE_LOCAL_MODELS=true          # Enable local models
RESQ_LOCAL_LLM_BASE_URL=...         # Local Ollama endpoint
RESQ_LOCAL_AUDIO_MODEL_PATH=...     # Path to Parakeet model
OLLAMA_API_KEY=nvapi-...            # NVIDIA Cloud API key
```

### Dynamic Configuration Methods
```python
# In Python code:
from src.utils.config import config

# Get LLM config (returns cloud or local based on flag)
llm_config = config.get_ollama_config()

# Get audio model config (returns Whisper or Parakeet based on flag)
audio_config = config.get_audio_model_config()
```

---

## Section 7: File Structure

```
ResQ-Net/
├── README.md                          # Project overview
├── DEPLOY_GUIDE.md                    # This file
├── requirements.txt                   # Python dependencies
├── verify_ready.sh                    # Pre-hackathon verification script
├── src/
│   ├── frontend/
│   │   └── app.py                    # Streamlit web interface
│   ├── agents/
│   │   ├── base_agent.py
│   │   ├── coordinator_agent.py
│   │   └── vision_agent.py
│   ├── models/
│   │   ├── llm_client.py             # LLM client (uses dynamic config)
│   │   └── data_models.py
│   └── utils/
│       ├── config.py                 # Configuration system (key file!)
│       └── logging.py
└── tests/
    ├── test_agents.py
    └── test_integration.py
```

---

## Section 8: Success Metrics

### By End of Event, You Should Be Able To:
- ✅ Run ResQ-Net on Mac with cloud APIs (no config changes needed)
- ✅ Run ResQ-Net on Dell with local models (one config line changed)
- ✅ Upload images and analyze with both environments
- ✅ Upload audio and transcribe with both environments
- ✅ Generate integrated emergency response plans
- ✅ Switch between modes without code changes (only config flag)
- ✅ All 12 tests passing on both machines
- ✅ Deliver smooth 12-15 minute demo to judges

---

## Section 9: Quick Commands Reference

### Mac (All-In-One)
```bash
# Terminal 1
cd /Users/abhinavsrivastava/Projects/ResQ-Net
source .venv/bin/activate && ollama serve

# Terminal 2
cd /Users/abhinavsrivastava/Projects/ResQ-Net
source .venv/bin/activate && python -m streamlit run src/frontend/app.py

# Terminal 3 (open browser)
open http://localhost:8501
```

### Dell (All-In-One)
```bash
# Terminal 1
cd /Users/abhinavsrivastava/Projects/ResQ-Net
source .venv/bin/activate && ollama serve

# Terminal 2
cd /Users/abhinavsrivastava/Projects/ResQ-Net
source .venv/bin/activate && python -m streamlit run src/frontend/app.py

# Terminal 3 (verify Ollama)
curl http://localhost:11434/api/tags

# Terminal 4 (open browser)
open http://localhost:8501
```

### Verification
```bash
# Run all checks
bash verify_ready.sh

# Run tests
pytest tests/ -q

# Check config
python -c "from src.utils.config import config; print(f'Mode: {\"Local\" if config.use_local_models else \"Cloud\"}')"

# Check Ollama
ollama list
curl http://localhost:11434/api/tags
```

---

## 🎉 Final Notes

### You've Built Something Impressive!
ResQ-Net demonstrates:
- Advanced AI capabilities (vision + language)
- Multi-modal data processing (images + audio)
- AI-powered decision making
- Production-ready architecture
- Multi-environment flexibility

### Key Architectural Achievement
**Same codebase runs on Mac (cloud APIs) and Dell (local models) with just ONE configuration flag change!**

This shows:
- ✅ Software maturity
- ✅ Deployment flexibility
- ✅ Cloud-native thinking
- ✅ Edge computing capability

### Demo Tips
1. Keep it focused - don't overcomplicate
2. Explain the problem clearly first
3. Show image analysis, then audio, then integration
4. Highlight the multi-environment capability
5. Be ready for questions about scaling and deployment

### Resources
- **NVIDIA Build**: https://build.nvidia.com (Download models from here for Dell)
- **Ollama**: https://ollama.ai (Local model serving)
- **NVIDIA APIs**: https://cloud.nvidia.com (Cloud APIs for Mac)
- **Streamlit Docs**: https://docs.streamlit.io
- **Whisper Docs**: https://github.com/openai/whisper (Mac audio)
- **Parakeet**: https://github.com/NVIDIA/NeMo (Dell audio)

---

**You're ready! Good luck at AI Summit NY! 🚀🏆**

*Last Updated: Pre-Hackathon Preparation*
*Status: Ready to Deploy*
