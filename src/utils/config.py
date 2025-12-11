"""
Configuration management for ResQ-Net with platform-specific overrides.
Handles Mac and Dell system configuration differences.
"""

import os
import platform
from pathlib import Path
from typing import Optional, List, Dict, Any

from pydantic_settings import BaseSettings


class ResQNetConfig(BaseSettings):
    """Base configuration for ResQ-Net application."""

    # Application settings
    app_name: str = "ResQ-Net"
    app_version: str = "0.1.0"
    debug: bool = False

    # LLM settings
    llm_model: str = "meta/llama-3.2-11b-vision-instruct"  # NVIDIA API model identifier
    ollama_base_url: str = "https://integrate.api.nvidia.com/v1"  # NVIDIA Cloud API endpoint
    ollama_api_key: Optional[str] = None  # API key for NVIDIA authentication
    ollama_use_auth: bool = True  # Always use auth for NVIDIA API
    openai_api_key: Optional[str] = None  # API key for OpenAI (Whisper)
    ollm_timeout: int = 300  # seconds
    temperature: float = 0.3
    max_tokens: int = 2048
    top_p: float = 0.95

    # Local Models Configuration (for Dell/Hackathon)
    use_local_models: bool = False  # Set to True on Dell machine with local models
    local_llm_base_url: str = "http://localhost:11434"  # Ollama local endpoint
    local_llm_model: str = "llama-3.2-11b-vision-instruct"  # Local model name
    local_audio_model: str = "nvidia/parakeet-ctc-asr"  # Local Parakeet model name
    local_audio_model_path: Optional[str] = None  # Path to Parakeet model (if using local inference)

    # Agent settings
    max_agent_iterations: int = 20
    agent_timeout: int = 120  # seconds
    enable_agent_memory: bool = True
    memory_max_size: int = 100

    # Processing settings
    video_max_width: int = 1280
    video_max_height: int = 720
    video_sample_rate: int = 2  # Process every 2nd frame
    signal_sample_rate: int = 16000  # Hz

    # Storage settings
    data_dir: Path = Path.home() / ".resq-net" / "data"
    cache_dir: Path = Path.home() / ".resq-net" / "cache"
    logs_dir: Path = Path.home() / ".resq-net" / "logs"

    # Performance settings
    batch_size: int = 4
    num_workers: int = 4  # Will be adjusted based on platform
    max_memory_gb: float = 8.0

    # Platform detection
    platform: str = platform.system()  # "Darwin" for Mac, "Linux" for Dell/Linux

    # Streamlit settings
    streamlit_theme: str = "dark"
    streamlit_max_upload_size: int = 200  # MB

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    def __init__(self, **data):
        """Initialize configuration with platform-specific adjustments."""
        # Load API key from environment if not provided
        if "ollama_api_key" not in data and os.getenv("OLLAMA_API_KEY"):
            data["ollama_api_key"] = os.getenv("OLLAMA_API_KEY")
        
        # Load use_auth from environment if not provided
        if "ollama_use_auth" not in data and os.getenv("OLLAMA_USE_AUTH"):
            data["ollama_use_auth"] = os.getenv("OLLAMA_USE_AUTH").lower() in ("true", "1", "yes")
        
        # Load OpenAI API key from environment if not provided
        if "openai_api_key" not in data and os.getenv("OPENAI_API_KEY"):
            data["openai_api_key"] = os.getenv("OPENAI_API_KEY")
        
        # Load local models flag from environment if not provided
        if "use_local_models" not in data and os.getenv("RESQ_USE_LOCAL_MODELS"):
            data["use_local_models"] = os.getenv("RESQ_USE_LOCAL_MODELS").lower() in ("true", "1", "yes")
        
        # Load local LLM base URL from environment if not provided
        if "local_llm_base_url" not in data and os.getenv("RESQ_LOCAL_LLM_BASE_URL"):
            data["local_llm_base_url"] = os.getenv("RESQ_LOCAL_LLM_BASE_URL")
        
        # Load local audio model path from environment if not provided
        if "local_audio_model_path" not in data and os.getenv("RESQ_LOCAL_AUDIO_MODEL_PATH"):
            data["local_audio_model_path"] = os.getenv("RESQ_LOCAL_AUDIO_MODEL_PATH")
        
        super().__init__(**data)
        self._apply_platform_overrides()
        self._ensure_directories_exist()

    def _apply_platform_overrides(self) -> None:
        """Apply platform-specific configuration overrides."""
        if self.platform == "Darwin":  # macOS
            # Mac optimizations
            self.num_workers = min(2, os.cpu_count() or 1)
            self.max_memory_gb = 6.0
            self.batch_size = 2
        elif self.platform == "Linux":  # Dell Workstation (typically Linux)
            # Dell/Linux optimizations
            self.num_workers = min(8, os.cpu_count() or 4)
            self.max_memory_gb = 14.0
            self.batch_size = 4

    def _ensure_directories_exist(self) -> None:
        """Create necessary directories if they don't exist."""
        for directory in [self.data_dir, self.cache_dir, self.logs_dir]:
            directory.mkdir(parents=True, exist_ok=True)

    def get_ollama_config(self) -> dict:
        """Get Ollama-specific configuration based on local/cloud setting."""
        if self.use_local_models:
            # Use local Ollama instance (Dell machine)
            config_dict = {
                "base_url": self.local_llm_base_url,
                "model": self.local_llm_model,
                "timeout": self.ollm_timeout,
                "temperature": self.temperature,
                "num_predict": self.max_tokens,
                "top_p": self.top_p,
            }
        else:
            # Use NVIDIA Cloud API (Mac/default)
            config_dict = {
                "base_url": self.ollama_base_url,
                "model": self.llm_model,
                "timeout": self.ollm_timeout,
                "temperature": self.temperature,
                "num_predict": self.max_tokens,
                "top_p": self.top_p,
            }
            
            # Add API key if authentication is enabled
            if self.ollama_use_auth and self.ollama_api_key:
                config_dict["api_key"] = self.ollama_api_key
                config_dict["use_auth"] = True
        
        return config_dict
    
    def get_audio_model_config(self) -> dict:
        """Get audio model configuration based on local/cloud setting."""
        if self.use_local_models:
            # Use local Parakeet model (Dell machine)
            return {
                "model_type": "parakeet-ctc",
                "model_name": self.local_audio_model,
                "model_path": self.local_audio_model_path,
                "is_local": True,
            }
        else:
            # Use local Whisper (Mac/default)
            return {
                "model_type": "whisper",
                "model_name": "base",
                "is_local": True,
            }

    def is_mac(self) -> bool:
        """Check if running on macOS."""
        return self.platform == "Darwin"

    def is_linux(self) -> bool:
        """Check if running on Linux."""
        return self.platform == "Linux"

    def is_windows(self) -> bool:
        """Check if running on Windows."""
        return self.platform == "Windows"


# Global configuration instance
config = ResQNetConfig()
