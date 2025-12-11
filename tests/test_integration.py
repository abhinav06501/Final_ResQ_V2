"""
Integration tests for ResQ-Net.
"""

import pytest
from src.agents.coordinator_agent import CoordinatorAgent
from src.agents.vision_agent import VisionAgent
from src.models.data_models import PriorityLevel


class TestAgentIntegration:
    """Integration tests for agent coordination."""

    def setup_method(self):
        """Setup test fixtures."""
        self.coordinator = CoordinatorAgent()
        self.vision_agent = VisionAgent()

    def test_resource_management_workflow(self):
        """Test complete resource management workflow."""
        # Register resources
        self.coordinator.register_resource("drone_1", "drone", 40.7128, -74.0060)
        self.coordinator.register_resource("team_1", "rescue_team", 40.7130, -74.0065)
        
        # Create operation
        operation = self.coordinator.create_operation(
            operation_type="search_and_rescue",
            location_lat=40.7128,
            location_lon=-74.0060,
            priority=PriorityLevel.CRITICAL,
            description="Multi-resource rescue operation"
        )
        
        # Assign resources
        assert self.coordinator.assign_resource_to_operation(
            operation.operation_id, "drone_1"
        )
        assert self.coordinator.assign_resource_to_operation(
            operation.operation_id, "team_1"
        )
        
        # Verify operation state
        assert len(operation.assigned_resources) == 2
        assert len(self.coordinator.get_available_resources()) == 0

    def test_multi_agent_decision_flow(self):
        """Test decision flow through multiple agents."""
        # Vision agent makes assessment
        vision_obs = self.vision_agent._process_observation(
            "/test/image.jpg"
        )
        assert vision_obs is not None
        
        # Coordinator receives and processes vision observations
        coordinator_obs = self.coordinator._process_observation(
            {"vision_data": vision_obs}
        )
        assert coordinator_obs is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
