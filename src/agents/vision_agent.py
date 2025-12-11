"""
Vision Agent for analyzing drone footage and imagery.
Inherits from BaseAgent and adds vision-specific capabilities.
"""

import sys
from pathlib import Path

# Fix import path for different machine setups
project_root = Path(__file__).parent.parent.parent.absolute()
sys.path.insert(0, str(project_root))

from typing import Dict, Any, List
from datetime import datetime
from pathlib import Path

from src.agents.base_agent import BaseAgent, AgentAction
from src.models.data_models import (
    AgentDecision, PriorityLevel, DroneFrame, ModuleType
)
from src.models.llm_client import get_llm_client
from src.utils.logging import get_logger

logger = get_logger(__name__)


class VisionAgent(BaseAgent):
    """
    Agent specialized in analyzing drone footage and visual data.
    Processes images and video frames to detect hazards and assess situations.
    """

    def __init__(self, agent_id: str = "vision_agent_1"):
        """Initialize vision agent."""
        super().__init__(agent_id, "vision")
        self.llm_client = get_llm_client()
        self.frame_count = 0
        self.hazards_detected = []

    def _process_observation(self, observation: Any) -> Dict[str, Any]:
        """
        Process raw image/video frames.
        
        Args:
            observation: DroneFrame or image path
        
        Returns:
            Processed frame data
        """
        self.frame_count += 1
        
        if isinstance(observation, DroneFrame):
            return {
                "frame_id": observation.frame_id,
                "timestamp": observation.timestamp.isoformat(),
                "image_path": observation.image_path,
                "width": observation.width,
                "height": observation.height,
                "detected_objects": observation.detected_objects,
                "metadata": observation.metadata
            }
        elif isinstance(observation, (str, Path)):
            # Handle both string paths and Path objects
            image_path = str(observation) if isinstance(observation, Path) else observation
            return {
                "frame_id": self.frame_count,
                "timestamp": datetime.now().isoformat(),
                "image_path": image_path,
                "detected_objects": [],
                "metadata": {}
            }
        else:
            logger.error(f"Unknown observation type: {type(observation)}")
            return {}

    def _derive_decision(self, observation: Dict[str, Any]) -> AgentDecision:
        """
        Analyze image using LLM to detect hazards and threats.
        
        Args:
            observation: Processed frame data
        
        Returns:
            Decision with detected hazards and recommendations
        """
        image_path = observation.get("image_path", "")
        
        if not image_path:
            logger.warning("No image path in observation")
            return self._create_error_decision("No image path provided")
        
        try:
            # Use LLM to analyze the image with focus on clear instructions
            analysis_query = """Analyze this disaster scene image and provide CONCISE step-by-step instructions for rescue teams.

Use simple, clear language. Be direct and actionable.

Format:
SITUATION SUMMARY:
[1-2 sentences describing what you see]

IMMEDIATE DANGERS:
[List 2-3 main hazards only]

RESCUE INSTRUCTIONS:
1. [First action rescue team should take]
2. [Second action]
3. [Third action]
4. [Continue as needed]

REQUIRED RESOURCES:
[List equipment/personnel needed]

PRIORITY LEVEL: [CRITICAL/HIGH/MEDIUM/LOW]"""
            
            analysis = self.llm_client.analyze_image(
                image_path,
                analysis_query
            )
            
            # Handle API errors gracefully
            if "unavailable" in analysis.lower() or "error" in analysis.lower():
                logger.warning(f"LLM analysis failed for frame {observation.get('frame_id')}: {analysis}")
                # Use fallback analysis
                analysis = self._generate_fallback_analysis(image_path)
            
            logger.info(f"Analyzed frame {observation.get('frame_id')}")
            
            # Extract priority from analysis
            priority = self._determine_priority(analysis)
            self.hazards_detected.append({
                "frame_id": observation.get("frame_id"),
                "analysis": analysis,
                "priority": priority
            })
            
            # Format the analysis as clear rescue instructions
            rescue_instructions = self._format_rescue_instructions(analysis)
            
            return AgentDecision(
                decision_id=f"vision_decision_{self.iteration_count}",
                timestamp=datetime.now(),
                decision_type="hazard_assessment",
                priority=priority,
                recommended_action="RELAY_HAZARD_ASSESSMENT",
                reasoning=rescue_instructions,  # Now contains plain text instructions
                confidence_score=0.8,
                evidence=[analysis],
                suggested_resources=self._suggest_resources(analysis),
                follow_up_actions=["MONITOR_AREA", "ALERT_RESCUE_TEAMS"]
            )
        
        except Exception as e:
            logger.error(f"Error analyzing image: {e}", exc_info=True)
            return self._create_error_decision(f"Image analysis failed: {str(e)}")

    def _execute_action(self, decision: AgentDecision) -> Dict[str, Any]:
        """
        Execute vision analysis actions.
        
        Args:
            decision: Decision to execute
        
        Returns:
            Action result
        """
        action = decision.recommended_action
        
        logger.info(f"Vision agent executing action: {action}")
        
        if action == "RELAY_HAZARD_ASSESSMENT":
            return {
                "status": "success",
                "action": action,
                "hazard_data": decision.reasoning,
                "priority": decision.priority,
                "suggested_resources": decision.suggested_resources
            }
        else:
            logger.warning(f"Unknown action: {action}")
            return {"status": "unknown_action", "action": action}

    def _format_rescue_instructions(self, analysis: str) -> str:
        """
        Format LLM analysis into clear, concise rescue instructions.
        Ensures output is in plain text format with step-by-step guidance.
        
        Args:
            analysis: LLM analysis text
        
        Returns:
            Formatted rescue instructions in plain text
        """
        try:
            # If analysis already has proper structure, return as-is
            if "SITUATION SUMMARY:" in analysis or "RESCUE INSTRUCTIONS:" in analysis:
                return analysis.strip()
            
            # Otherwise, create a structured format from the analysis
            lines = analysis.split('\n')
            formatted_output = []
            
            formatted_output.append("=" * 60)
            formatted_output.append("DRONE ANALYSIS - RESCUE INSTRUCTIONS")
            formatted_output.append("=" * 60)
            formatted_output.append("")
            
            # Extract key information
            if analysis:
                formatted_output.append("SITUATION SUMMARY:")
                # Use first 2-3 lines as summary
                summary_lines = [l.strip() for l in lines[:3] if l.strip()]
                for line in summary_lines[:2]:
                    if line and len(line) > 10:
                        formatted_output.append(f"  {line}")
                formatted_output.append("")
                
                # Add the full analysis
                formatted_output.append("DETAILED ANALYSIS:")
                for line in lines:
                    if line.strip():
                        formatted_output.append(f"  {line}")
                formatted_output.append("")
            
            formatted_output.append("=" * 60)
            
            return "\n".join(formatted_output)
        
        except Exception as e:
            logger.error(f"Error formatting rescue instructions: {e}")
            return analysis

    def _determine_priority(self, analysis: str) -> PriorityLevel:
        """
        Determine priority level based on analysis.
        
        Args:
            analysis: LLM analysis text
        
        Returns:
            Priority level
        """
        analysis_lower = analysis.lower()
        
        critical_keywords = ["immediate danger", "life-threatening", "critical", "severe"]
        high_keywords = ["significant", "injured", "trapped", "urgent"]
        
        if any(kw in analysis_lower for kw in critical_keywords):
            return PriorityLevel.CRITICAL
        elif any(kw in analysis_lower for kw in high_keywords):
            return PriorityLevel.HIGH
        elif "minor" in analysis_lower or "visible" in analysis_lower:
            return PriorityLevel.MEDIUM
        else:
            return PriorityLevel.LOW

    def _suggest_resources(self, analysis: str) -> List[str]:
        """
        Suggest rescue resources based on analysis.
        
        Args:
            analysis: LLM analysis
        
        Returns:
            List of suggested resources
        """
        resources = []
        analysis_lower = analysis.lower()
        
        # Simple keyword matching for resource suggestions
        if any(word in analysis_lower for word in ["fire", "burning", "flames"]):
            resources.append("FIRE_TEAM")
        if any(word in analysis_lower for word in ["medical", "injured", "bleed"]):
            resources.append("MEDICAL_TEAM")
        if any(word in analysis_lower for word in ["trapped", "pinned", "buried"]):
            resources.append("EXTRACTION_EQUIPMENT")
        if any(word in analysis_lower for word in ["water", "flood", "submerged"]):
            resources.append("WATER_RESCUE_TEAM")
        
        return resources if resources else ["ASSESSMENT_TEAM"]

    def process_batch(self, image_paths: List[str], query: str = None) -> List[Dict[str, Any]]:
        """
        Process multiple images in batch.
        
        Args:
            image_paths: List of image file paths
            query: Analysis query (uses default if None)
        
        Returns:
            List of analysis results
        """
        logger.info(f"Processing batch of {len(image_paths)} images")
        results = []
        
        for idx, image_path in enumerate(image_paths):
            logger.info(f"Processing image {idx + 1}/{len(image_paths)}")
            
            # Create frame observation
            frame = DroneFrame(
                timestamp=datetime.now(),
                frame_id=self.frame_count + idx,
                image_path=image_path,
                width=1280,  # These would normally be extracted
                height=720,
                confidence_score=0.95
            )
            
            # Run iteration
            result = self.run_iteration(frame)
            results.append(result)
        
        return results

    def _generate_fallback_analysis(self, image_path: str) -> str:
        """
        Generate a fallback analysis when LLM is unavailable.
        Provides basic but actionable guidance to rescue teams.
        
        Args:
            image_path: Path to image file
        
        Returns:
            Fallback analysis text in plain language
        """
        try:
            image_path_obj = Path(image_path)
            
            fallback = f"""SITUATION SUMMARY:
LLM service temporarily unavailable. Proceeding with standard assessment protocol.

RESCUE INSTRUCTIONS:
1. Deploy initial assessment team to the location immediately
2. Establish perimeter around potential hazard zone
3. Check for visible survivors and document their locations
4. Note any structural damage or active hazards
5. Set up communication with all rescue teams
6. Report findings to command center for LLM analysis

REQUIRED RESOURCES:
- Assessment Team (minimum 3 personnel)
- Communication Equipment
- Safety Equipment (helmets, vests, first aid)
- Transportation

PRIORITY LEVEL: HIGH (Standard Protocol)

Note: Upgrade assessment when LLM analysis becomes available.
Image: {image_path_obj.name}
Time: {datetime.now().isoformat()}"""
            
            return fallback.strip()
        except Exception as e:
            logger.error(f"Fallback analysis failed: {e}")
            return f"Assessment unavailable. Error: {str(e)}"
