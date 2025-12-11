"""
Initialize agents module.
"""

import sys
from pathlib import Path

# Fix import path for different machine setups
project_root = Path(__file__).parent.parent.parent.absolute()
sys.path.insert(0, str(project_root))

from src.agents.base_agent import BaseAgent, AgentAction
from src.agents.vision_agent import VisionAgent
from src.agents.coordinator_agent import CoordinatorAgent

__all__ = ["BaseAgent", "AgentAction", "VisionAgent", "CoordinatorAgent"]
