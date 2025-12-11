"""
Data models for ResQ-Net using Pydantic for validation and serialization.
"""

from enum import Enum
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class PriorityLevel(str, Enum):
    """Priority levels for rescue operations."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class AgentState(str, Enum):
    """States of the agent lifecycle."""
    IDLE = "idle"
    PROCESSING = "processing"
    REASONING = "reasoning"
    ACTING = "acting"
    ERROR = "error"


class ModuleType(str, Enum):
    """Types of processing modules."""
    VISION = "vision"
    SIGNAL = "signal"
    SENSOR = "sensor"
    COORDINATION = "coordination"


class DroneFrame(BaseModel):
    """Processed drone video frame."""
    timestamp: datetime
    frame_id: int
    image_path: str
    width: int
    height: int
    detected_objects: List[str] = Field(default_factory=list)
    hazard_assessment: Optional[str] = None
    confidence_score: float = Field(ge=0.0, le=1.0)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class SignalData(BaseModel):
    """Radio signal data."""
    timestamp: datetime
    signal_id: int
    frequency_hz: int
    signal_strength_db: float
    duration_seconds: float
    transcription: Optional[str] = None
    speaker_id: Optional[str] = None
    location_estimate: Optional[Dict[str, float]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class SensorReading(BaseModel):
    """Generic sensor reading."""
    timestamp: datetime
    sensor_type: str
    sensor_id: str
    value: float
    unit: str
    location: Optional[Dict[str, float]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ResourceLocation(BaseModel):
    """Location and status of a rescue resource."""
    resource_id: str
    resource_type: str  # "drone", "team", "equipment", etc.
    latitude: float
    longitude: float
    status: str  # "available", "deployed", "returning", etc.
    last_updated: datetime
    metadata: Dict[str, Any] = Field(default_factory=dict)


class RescueOperation(BaseModel):
    """Definition of a rescue operation."""
    operation_id: str
    priority: PriorityLevel
    location_lat: float
    location_lon: float
    operation_type: str  # "search", "extraction", "medical", etc.
    description: str
    assigned_resources: List[str] = Field(default_factory=list)
    status: str  # "planned", "active", "completed", "cancelled"
    created_at: datetime
    updated_at: datetime
    estimated_duration_minutes: Optional[int] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class AgentDecision(BaseModel):
    """Decision made by the agent."""
    decision_id: str
    timestamp: datetime
    decision_type: str
    priority: PriorityLevel
    recommended_action: str
    reasoning: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    evidence: List[str] = Field(default_factory=list)
    suggested_resources: List[str] = Field(default_factory=list)
    follow_up_actions: List[str] = Field(default_factory=list)


class AgentMemory(BaseModel):
    """Agent's memory of recent observations and decisions."""
    observation_id: str
    timestamp: datetime
    observation_type: str  # "drone_footage", "radio_signal", "sensor_data", "decision"
    content: str
    importance_score: float = Field(ge=0.0, le=1.0)
    related_operations: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class AgentStatus(BaseModel):
    """Current status of the agent."""
    state: AgentState
    timestamp: datetime
    active_operations: List[str] = Field(default_factory=list)
    pending_decisions: int = Field(ge=0)
    last_reasoning_duration_seconds: float = 0.0
    memory_usage_percent: float = Field(ge=0.0, le=100.0)
    system_health: str  # "healthy", "degraded", "critical"
    error_message: Optional[str] = None
    metrics: Dict[str, Any] = Field(default_factory=dict)


class FieldDeploymentConfig(BaseModel):
    """Configuration for field deployment."""
    deployment_id: str
    target_region: Dict[str, float]  # {"lat_min": ..., "lat_max": ..., "lon_min": ..., "lon_max": ...}
    battery_life_minutes: int
    network_available: bool
    offline_mode_enabled: bool
    local_cache_enabled: bool
    cache_size_gb: float
    emergency_protocols_enabled: bool
    deployment_timestamp: datetime
    estimated_end_time: Optional[datetime] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ProcessingMetrics(BaseModel):
    """Metrics for processing performance."""
    module: ModuleType
    timestamp: datetime
    items_processed: int
    items_failed: int
    average_processing_time_ms: float
    peak_memory_usage_mb: float
    throughput_items_per_second: float
    error_rate: float = Field(ge=0.0, le=1.0)
    metadata: Dict[str, Any] = Field(default_factory=dict)
