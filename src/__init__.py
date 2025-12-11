"""
Initialize package modules.
"""

__version__ = "0.1.0"
__author__ = "ResQ-Net Development Team"

# Make modules available at package level
from src.utils.config import config
from src.utils.logging import get_logger

__all__ = ["config", "get_logger"]
