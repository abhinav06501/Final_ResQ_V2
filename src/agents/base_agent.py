"""
Base agent class for ResQ-Net.
Implements core agentic AI patterns: Perception → Reasoning → Action
"""

import sys
from pathlib import Path

# Fix import path for different machine setups
project_root = Path(__file__).parent.parent.parent.absolute()
sys.path.insert(0, str(project_root))

from abc import ABC, abstractmethod
from enum import Enum
from typing import Optional, List, Dict, Any
from datetime import datetime
import json

from src.models.data_models import AgentState, AgentStatus, AgentDecision
from src.utils.logging import get_logger

logger = get_logger(__name__)


class AgentAction(Enum):
    """Types of actions an agent can take."""
    ANALYZE = "analyze"
    PLAN = "plan"
    COORDINATE = "coordinate"
    ALERT = "alert"
    LOG = "log"
    WAIT = "wait"


class BaseAgent(ABC):
    """
    Abstract base class for all agents in ResQ-Net.
    Implements the perception-reasoning-action loop.
    """

    def __init__(self, agent_id: str, agent_type: str):
        """
        Initialize the agent.
        
        Args:
            agent_id: Unique identifier for the agent
            agent_type: Type of agent (vision, signal, coordinator, etc.)
        """
        self.agent_id = agent_id
        self.agent_type = agent_type
        self.state = AgentState.IDLE
        self.memory: List[Dict[str, Any]] = []
        self.max_memory_size = 100
        self.decision_history: List[AgentDecision] = []
        self.last_reasoning_duration = 0.0
        self.iteration_count = 0
        
        logger.info(f"Initialized {agent_type} agent: {agent_id}")

    def perceive(self, observation: Any) -> Dict[str, Any]:
        """
        Perception phase: Process raw input data.
        
        Args:
            observation: Raw input observation
        
        Returns:
            Processed observation
        """
        self.state = AgentState.PROCESSING
        logger.debug(f"Agent {self.agent_id} perceiving observation")
        
        try:
            processed = self._process_observation(observation)
            self._add_to_memory({
                "type": "observation",
                "content": processed,
                "timestamp": datetime.now().isoformat()
            })
            return processed
        except Exception as e:
            logger.error(f"Perception error: {e}")
            self.state = AgentState.ERROR
            return {}

    def reason(self, observation: Dict[str, Any]) -> AgentDecision:
        """
        Reasoning phase: Use LLM to derive decisions.
        
        Args:
            observation: Processed observation
        
        Returns:
            Agent decision with reasoning
        """
        self.state = AgentState.REASONING
        logger.debug(f"Agent {self.agent_id} reasoning about observation")
        
        import time
        start_time = time.time()
        
        try:
            decision = self._derive_decision(observation)
            self.last_reasoning_duration = time.time() - start_time
            self._add_to_memory({
                "type": "decision",
                "content": decision.model_dump(),
                "timestamp": datetime.now().isoformat()
            })
            self.decision_history.append(decision)
            return decision
        except Exception as e:
            logger.error(f"Reasoning error: {e}")
            self.state = AgentState.ERROR
            return self._create_error_decision(str(e))

    def act(self, decision: AgentDecision) -> Dict[str, Any]:
        """
        Action phase: Execute the decision.
        
        Args:
            decision: Decision to execute
        
        Returns:
            Action execution result
        """
        self.state = AgentState.ACTING
        logger.info(f"Agent {self.agent_id} executing action: {decision.recommended_action}")
        
        try:
            result = self._execute_action(decision)
            self._add_to_memory({
                "type": "action_result",
                "content": result,
                "timestamp": datetime.now().isoformat()
            })
            return result
        except Exception as e:
            logger.error(f"Action execution error: {e}")
            self.state = AgentState.ERROR
            return {"status": "error", "error": str(e)}

    def run_iteration(self, observation: Any) -> Dict[str, Any]:
        """
        Execute one complete agent loop iteration.
        
        Args:
            observation: Input observation
        
        Returns:
            Iteration result with decision and action outcome
        """
        self.iteration_count += 1
        logger.debug(f"Agent {self.agent_id} iteration {self.iteration_count}")
        
        try:
            # Perception
            processed_obs = self.perceive(observation)
            
            # Reasoning
            decision = self.reason(processed_obs)
            
            # Action
            action_result = self.act(decision)
            
            self.state = AgentState.IDLE
            
            return {
                "iteration": self.iteration_count,
                "observation": processed_obs,
                "decision": decision.model_dump(),
                "action_result": action_result,
                "status": "success"
            }
        
        except Exception as e:
            logger.error(f"Iteration error: {e}")
            self.state = AgentState.ERROR
            return {
                "iteration": self.iteration_count,
                "status": "error",
                "error": str(e)
            }

    def get_status(self) -> AgentStatus:
        """Get current agent status."""
        return AgentStatus(
            state=self.state,
            timestamp=datetime.now(),
            pending_decisions=len(self.decision_history),
            last_reasoning_duration_seconds=self.last_reasoning_duration,
            memory_usage_percent=(len(self.memory) / self.max_memory_size) * 100,
            system_health=self._assess_health(),
            metrics={
                "iteration_count": self.iteration_count,
                "memory_size": len(self.memory),
                "decisions_made": len(self.decision_history)
            }
        )

    def _add_to_memory(self, item: Dict[str, Any]) -> None:
        """Add item to agent memory with size management."""
        self.memory.append(item)
        if len(self.memory) > self.max_memory_size:
            self.memory = self.memory[-self.max_memory_size:]

    def _create_error_decision(self, error_msg: str) -> AgentDecision:
        """Create an error decision."""
        return AgentDecision(
            decision_id=f"error_{self.iteration_count}",
            timestamp=datetime.now(),
            decision_type="error_handling",
            priority="high",
            recommended_action="ESCALATE_ERROR",
            reasoning=f"Error occurred: {error_msg}",
            confidence_score=0.0,
            evidence=[error_msg]
        )

    def _assess_health(self) -> str:
        """Assess agent health based on recent performance."""
        if self.state == AgentState.ERROR:
            return "critical"
        elif len(self.decision_history) > 50:
            return "healthy"
        else:
            return "healthy"

    # Abstract methods to be implemented by subclasses

    @abstractmethod
    def _process_observation(self, observation: Any) -> Dict[str, Any]:
        """Process raw observation into structured format."""
        pass

    @abstractmethod
    def _derive_decision(self, observation: Dict[str, Any]) -> AgentDecision:
        """Use LLM to derive a decision from observation."""
        pass

    @abstractmethod
    def _execute_action(self, decision: AgentDecision) -> Dict[str, Any]:
        """Execute the decided action."""
        pass
