"""
Unit tests for agents module.
"""

import pytest
from datetime import datetime
from src.agents.base_agent import BaseAgent
from src.agents.coordinator_agent import CoordinatorAgent
from src.agents.vision_agent import VisionAgent
from src.models.data_models import PriorityLevel


class TestCoordinatorAgent:
    """Tests for CoordinatorAgent."""

    def setup_method(self):
        """Setup test fixtures."""
        self.agent = CoordinatorAgent()

    def test_initialization(self):
        """Test agent initialization."""
        assert self.agent.agent_id == "coordinator_1"
        assert self.agent.agent_type == "coordinator"
        assert len(self.agent.active_operations) == 0
        assert len(self.agent.available_resources) == 0

    def test_register_resource(self):
        """Test resource registration."""
        self.agent.register_resource(
            "drone_1", "drone", 40.7128, -74.0060
        )
        assert "drone_1" in self.agent.available_resources
        resource = self.agent.available_resources["drone_1"]
        assert resource.resource_type == "drone"
        assert resource.status == "available"

    def test_create_operation(self):
        """Test operation creation."""
        operation = self.agent.create_operation(
            operation_type="search_and_rescue",
            location_lat=40.7128,
            location_lon=-74.0060,
            priority=PriorityLevel.CRITICAL,
            description="Search for survivors",
            estimated_duration_minutes=30
        )
        assert operation.operation_id == "OP_0001"
        assert operation.priority == PriorityLevel.CRITICAL
        assert operation.status == "planned"

    def test_assign_resource_to_operation(self):
        """Test resource assignment to operation."""
        # Create operation
        operation = self.agent.create_operation(
            operation_type="search_and_rescue",
            location_lat=40.7128,
            location_lon=-74.0060,
            priority=PriorityLevel.HIGH,
            description="Test operation"
        )
        
        # Register resource
        self.agent.register_resource("drone_1", "drone", 40.7128, -74.0060)
        
        # Assign resource
        success = self.agent.assign_resource_to_operation(
            operation.operation_id, "drone_1"
        )
        assert success is True
        assert "drone_1" in operation.assigned_resources
        assert self.agent.available_resources["drone_1"].status == "deployed"

    def test_get_active_operations(self):
        """Test retrieving active operations."""
        # Create multiple operations
        for i in range(3):
            self.agent.create_operation(
                operation_type=f"operation_{i}",
                location_lat=40.7128 + i * 0.01,
                location_lon=-74.0060 + i * 0.01,
                priority=PriorityLevel.MEDIUM,
                description=f"Test operation {i}"
            )
        
        operations = self.agent.get_active_operations()
        assert len(operations) == 3

    def test_get_available_resources(self):
        """Test retrieving available resources."""
        self.agent.register_resource("drone_1", "drone", 40.7128, -74.0060)
        self.agent.register_resource("team_1", "rescue_team", 40.7130, -74.0065)
        
        available = self.agent.get_available_resources()
        assert len(available) == 2
        
        # Deploy one resource
        operation = self.agent.create_operation(
            operation_type="test",
            location_lat=40.7128,
            location_lon=-74.0060,
            priority=PriorityLevel.LOW,
            description="Test"
        )
        self.agent.assign_resource_to_operation(operation.operation_id, "drone_1")
        
        available = self.agent.get_available_resources()
        assert len(available) == 1


class TestVisionAgent:
    """Tests for VisionAgent."""

    def setup_method(self):
        """Setup test fixtures."""
        self.agent = VisionAgent()

    def test_initialization(self):
        """Test vision agent initialization."""
        assert self.agent.agent_id == "vision_agent_1"
        assert self.agent.agent_type == "vision"
        assert self.agent.frame_count == 0
        assert len(self.agent.hazards_detected) == 0

    def test_process_observation_with_string(self):
        """Test processing image path observation."""
        image_path = "/test/image.jpg"
        result = self.agent._process_observation(image_path)
        
        assert result["image_path"] == image_path
        assert result["frame_id"] == 1
        assert "timestamp" in result

    def test_determine_priority(self):
        """Test priority determination from analysis."""
        critical_text = "Immediate danger to life, critical situation"
        high_text = "Significant injury, urgent medical attention needed"
        low_text = "Minor damage visible"
        
        assert self.agent._determine_priority(critical_text) == PriorityLevel.CRITICAL
        assert self.agent._determine_priority(high_text) == PriorityLevel.HIGH
        assert self.agent._determine_priority(low_text) == PriorityLevel.MEDIUM

    def test_suggest_resources(self):
        """Test resource suggestion from analysis."""
        fire_analysis = "Active fire and flames visible, building is burning"
        medical_analysis = "Multiple injured people, bleeding observed"
        mixed_analysis = "Fire, trapped people, medical attention needed"
        
        fire_resources = self.agent._suggest_resources(fire_analysis)
        assert "FIRE_TEAM" in fire_resources
        
        medical_resources = self.agent._suggest_resources(medical_analysis)
        assert "MEDICAL_TEAM" in medical_resources
        
        mixed_resources = self.agent._suggest_resources(mixed_analysis)
        assert "FIRE_TEAM" in mixed_resources or "MEDICAL_TEAM" in mixed_resources


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
