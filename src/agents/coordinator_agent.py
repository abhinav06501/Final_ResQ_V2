"""
Coordinator Agent for ResQ-Net.
Orchestrates decisions from multiple agents and prioritizes rescue operations.
"""

import sys
from pathlib import Path

# Fix import path for different machine setups
project_root = Path(__file__).parent.parent.parent.absolute()
sys.path.insert(0, str(project_root))

from typing import Dict, Any, List
from datetime import datetime

from src.agents.base_agent import BaseAgent, AgentAction
from src.models.data_models import (
    AgentDecision, PriorityLevel, RescueOperation, ResourceLocation
)
from src.models.llm_client import get_llm_client
from src.utils.logging import get_logger

logger = get_logger(__name__)


class CoordinatorAgent(BaseAgent):
    """
    Central coordination agent that orchestrates rescue operations.
    Receives input from multiple specialized agents and makes overall decisions.
    """

    def __init__(self, agent_id: str = "coordinator_1"):
        """Initialize coordinator agent."""
        super().__init__(agent_id, "coordinator")
        self.llm_client = get_llm_client()
        self.active_operations: Dict[str, RescueOperation] = {}
        self.available_resources: Dict[str, ResourceLocation] = {}
        self.operation_counter = 0

    def _process_observation(self, observation: Any) -> Dict[str, Any]:
        """
        Process incoming data from multiple sources.
        
        Args:
            observation: Can be agent decisions, resource updates, etc.
        
        Returns:
            Structured coordination state
        """
        if isinstance(observation, dict):
            return observation
        
        logger.warning(f"Unknown observation type: {type(observation)}")
        return {}

    def _derive_decision(self, observation: Dict[str, Any]) -> AgentDecision:
        """
        Coordinate decisions from multiple agents.
        Uses LLM to reason about overall strategy.
        
        Args:
            observation: Aggregated state from multiple agents
        
        Returns:
            Coordination decision
        """
        try:
            # Build context from active operations and resources
            context = self._build_coordination_context(observation)
            
            # Use LLM for strategic reasoning
            coordination_prompt = f"""You are a disaster response coordinator. 
Based on the current situation, decide on resource allocation and priorities.

Current Situation:
{context}

Provide your decision on:
1. Top 3 priority rescue locations
2. Resource allocation strategy
3. Communication priorities
4. Risk assessment

Be concise and actionable."""
            
            reasoning = self.llm_client.generate_text(coordination_prompt)
            
            priority = self._determine_coordination_priority(reasoning, observation)
            
            return AgentDecision(
                decision_id=f"coordination_decision_{self.iteration_count}",
                timestamp=datetime.now(),
                decision_type="resource_coordination",
                priority=priority,
                recommended_action="EXECUTE_COORDINATION_PLAN",
                reasoning=reasoning,
                confidence_score=0.85,
                evidence=[str(observation)],
                suggested_resources=self._extract_suggested_resources(reasoning),
                follow_up_actions=self._extract_follow_up_actions(reasoning)
            )
        
        except Exception as e:
            logger.error(f"Error in coordination decision: {e}")
            return self._create_error_decision(f"Coordination failed: {str(e)}")

    def _execute_action(self, decision: AgentDecision) -> Dict[str, Any]:
        """
        Execute coordination actions.
        
        Args:
            decision: Coordination decision
        
        Returns:
            Action result
        """
        action = decision.recommended_action
        
        logger.info(f"Coordinator executing action: {action}")
        
        if action == "EXECUTE_COORDINATION_PLAN":
            # Create rescue operations from suggestions
            operations = self._create_operations(
                decision.suggested_resources,
                decision.priority
            )
            
            return {
                "status": "success",
                "action": action,
                "operations_created": [op.operation_id for op in operations],
                "coordination_reasoning": decision.reasoning,
                "priority": decision.priority
            }
        
        else:
            logger.warning(f"Unknown action: {action}")
            return {"status": "unknown_action", "action": action}

    def register_resource(
        self,
        resource_id: str,
        resource_type: str,
        latitude: float,
        longitude: float
    ) -> None:
        """
        Register an available rescue resource.
        
        Args:
            resource_id: Unique resource identifier
            resource_type: Type of resource (drone, team, equipment, etc.)
            latitude: Current latitude
            longitude: Current longitude
        """
        self.available_resources[resource_id] = ResourceLocation(
            resource_id=resource_id,
            resource_type=resource_type,
            latitude=latitude,
            longitude=longitude,
            status="available",
            last_updated=datetime.now()
        )
        logger.info(f"Registered resource: {resource_id} ({resource_type})")

    def create_operation(
        self,
        operation_type: str,
        location_lat: float,
        location_lon: float,
        priority: PriorityLevel,
        description: str,
        estimated_duration_minutes: int = None
    ) -> RescueOperation:
        """
        Create a new rescue operation.
        
        Args:
            operation_type: Type of operation
            location_lat: Target latitude
            location_lon: Target longitude
            priority: Priority level
            description: Operation description
            estimated_duration_minutes: Estimated duration
        
        Returns:
            Created operation
        """
        self.operation_counter += 1
        operation = RescueOperation(
            operation_id=f"OP_{self.operation_counter:04d}",
            priority=priority,
            location_lat=location_lat,
            location_lon=location_lon,
            operation_type=operation_type,
            description=description,
            status="planned",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            estimated_duration_minutes=estimated_duration_minutes
        )
        
        self.active_operations[operation.operation_id] = operation
        logger.info(f"Created operation: {operation.operation_id}")
        return operation

    def assign_resource_to_operation(
        self,
        operation_id: str,
        resource_id: str
    ) -> bool:
        """
        Assign a resource to an operation.
        
        Args:
            operation_id: Operation ID
            resource_id: Resource ID
        
        Returns:
            Success status
        """
        if operation_id not in self.active_operations:
            logger.error(f"Operation not found: {operation_id}")
            return False
        
        if resource_id not in self.available_resources:
            logger.error(f"Resource not found: {resource_id}")
            return False
        
        operation = self.active_operations[operation_id]
        operation.assigned_resources.append(resource_id)
        operation.updated_at = datetime.now()
        
        # Update resource status
        self.available_resources[resource_id].status = "deployed"
        
        logger.info(f"Assigned {resource_id} to operation {operation_id}")
        return True

    def get_active_operations(self) -> List[RescueOperation]:
        """Get all active operations."""
        return list(self.active_operations.values())

    def get_available_resources(self) -> List[ResourceLocation]:
        """Get all available resources."""
        return [r for r in self.available_resources.values() if r.status == "available"]

    def _build_coordination_context(self, observation: Dict[str, Any]) -> str:
        """Build context string for coordination reasoning."""
        context = "Active Operations:\n"
        for op in self.active_operations.values():
            context += f"- {op.operation_id}: {op.operation_type} at ({op.location_lat}, {op.location_lon}) - Priority: {op.priority}\n"
        
        context += "\nAvailable Resources:\n"
        for resource in self.available_resources.values():
            if resource.status == "available":
                context += f"- {resource.resource_id}: {resource.resource_type}\n"
        
        context += "\nIncoming Observations:\n"
        context += str(observation)
        
        return context

    def _determine_coordination_priority(
        self,
        reasoning: str,
        observation: Dict[str, Any]
    ) -> PriorityLevel:
        """Determine overall priority from reasoning and observation."""
        reasoning_lower = reasoning.lower()
        
        if any(word in reasoning_lower for word in ["critical", "immediate", "life-threat"]):
            return PriorityLevel.CRITICAL
        elif any(word in reasoning_lower for word in ["urgent", "high", "severe"]):
            return PriorityLevel.HIGH
        else:
            return PriorityLevel.MEDIUM

    def _extract_suggested_resources(self, reasoning: str) -> List[str]:
        """Extract suggested resources from LLM reasoning."""
        resources = []
        reasoning_lower = reasoning.lower()
        
        resource_keywords = {
            "FIRE_TEAM": ["fire", "burn"],
            "MEDICAL_TEAM": ["medical", "injury", "health"],
            "EXTRACTION_EQUIPMENT": ["extract", "trapped", "pinned"],
            "WATER_RESCUE": ["water", "flood", "drown"],
            "COMMUNICATION_TEAM": ["communication", "signal", "radio"]
        }
        
        for resource_type, keywords in resource_keywords.items():
            if any(kw in reasoning_lower for kw in keywords):
                resources.append(resource_type)
        
        return resources if resources else ["ASSESSMENT_TEAM"]

    def _extract_follow_up_actions(self, reasoning: str) -> List[str]:
        """Extract follow-up actions from reasoning."""
        actions = []
        reasoning_lower = reasoning.lower()
        
        if "monitor" in reasoning_lower:
            actions.append("MONITOR_SITUATION")
        if "coordinate" in reasoning_lower or "team" in reasoning_lower:
            actions.append("COORDINATE_TEAMS")
        if "communicate" in reasoning_lower:
            actions.append("BROADCAST_UPDATES")
        
        return actions if actions else ["AWAIT_UPDATES"]

    def _create_operations(
        self,
        suggested_resources: List[str],
        priority: PriorityLevel
    ) -> List[RescueOperation]:
        """Create rescue operations from suggestions."""
        operations = []
        
        for resource in suggested_resources:
            op = self.create_operation(
                operation_type=resource,
                location_lat=0.0,  # Placeholder
                location_lon=0.0,
                priority=priority,
                description=f"Resource deployment: {resource}",
                estimated_duration_minutes=30
            )
            operations.append(op)
        
        return operations
