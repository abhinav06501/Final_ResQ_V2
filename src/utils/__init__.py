"""
Initialize utils module.
"""

import sys
from pathlib import Path

# Fix import path for different machine setups
project_root = Path(__file__).parent.parent.parent.absolute()
sys.path.insert(0, str(project_root))

from src.utils.config import config, ResQNetConfig
from src.utils.logging import get_logger, setup_logging
from src.utils.platform_utils import PlatformUtils, CrossPlatformPath

__all__ = [
    "config",
    "ResQNetConfig",
    "get_logger",
    "setup_logging",
    "PlatformUtils",
    "CrossPlatformPath"
]
