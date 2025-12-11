"""
Cross-platform utility functions for ResQ-Net.
Handles platform-specific operations and compatibility.
"""

import platform
import subprocess
from pathlib import Path
from typing import Optional, List, Dict, Any


class PlatformUtils:
    """Utilities for cross-platform compatibility."""

    @staticmethod
    def get_platform() -> str:
        """Get current platform name."""
        return platform.system()  # "Darwin", "Linux", or "Windows"

    @staticmethod
    def is_mac() -> bool:
        """Check if running on macOS."""
        return platform.system() == "Darwin"

    @staticmethod
    def is_linux() -> bool:
        """Check if running on Linux."""
        return platform.system() == "Linux"

    @staticmethod
    def is_windows() -> bool:
        """Check if running on Windows."""
        return platform.system() == "Windows"

    @staticmethod
    def get_cpu_count() -> int:
        """Get CPU core count."""
        import os
        return os.cpu_count() or 1

    @staticmethod
    def get_available_memory_gb() -> float:
        """Get available system memory in GB."""
        try:
            import psutil
            return psutil.virtual_memory().available / (1024 ** 3)
        except ImportError:
            # Fallback if psutil not available
            return 8.0  # Conservative estimate

    @staticmethod
    def check_ollama_running() -> bool:
        """Check if Ollama service is running."""
        try:
            import requests
            response = requests.get("http://localhost:11434/api/tags", timeout=2)
            return response.status_code == 200
        except Exception:
            return False

    @staticmethod
    def start_ollama() -> bool:
        """Attempt to start Ollama service (platform-specific)."""
        platform_name = platform.system()
        
        try:
            if platform_name == "Darwin":  # macOS
                # macOS Ollama is typically started via Homebrew or app
                result = subprocess.run(
                    ["pgrep", "-f", "ollama"],
                    capture_output=True,
                    timeout=5
                )
                if result.returncode != 0:
                    # Try to start via Homebrew
                    subprocess.Popen(
                        ["brew", "services", "start", "ollama"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL
                    )
                return True
            
            elif platform_name == "Linux":  # Dell/Linux
                # Start via systemd
                subprocess.run(
                    ["sudo", "systemctl", "start", "ollama"],
                    timeout=5,
                    capture_output=True
                )
                return True
            
            return False
        except Exception as e:
            print(f"Failed to start Ollama: {e}")
            return False

    @staticmethod
    def get_temp_dir() -> Path:
        """Get platform-appropriate temporary directory."""
        import tempfile
        return Path(tempfile.gettempdir())

    @staticmethod
    def get_home_dir() -> Path:
        """Get home directory path."""
        return Path.home()

    @staticmethod
    def optimize_for_battery() -> Dict[str, Any]:
        """Get optimization recommendations for battery-constrained systems."""
        return {
            "enable_gpu": True,  # Use GPU when available
            "batch_processing": True,  # Process in batches, not streaming
            "reduce_logging": True,  # Minimize I/O
            "optimize_memory": True,  # Keep memory footprint low
            "adaptive_quality": True,  # Reduce quality if needed
        }


class CrossPlatformPath:
    """Handle cross-platform path operations."""

    @staticmethod
    def normalize_path(path: str | Path) -> Path:
        """Normalize a path for the current platform."""
        return Path(path).expanduser().resolve()

    @staticmethod
    def get_config_dir() -> Path:
        """Get platform-appropriate config directory."""
        home = Path.home()
        
        if PlatformUtils.is_mac():
            return home / "Library" / "Application Support" / "ResQ-Net"
        elif PlatformUtils.is_linux():
            xdg_config = os.environ.get("XDG_CONFIG_HOME")
            if xdg_config:
                return Path(xdg_config) / "resq-net"
            return home / ".config" / "resq-net"
        else:  # Windows
            appdata = os.environ.get("APPDATA")
            if appdata:
                return Path(appdata) / "ResQ-Net"
            return home / "AppData" / "Roaming" / "ResQ-Net"


import os
