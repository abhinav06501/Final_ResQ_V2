"""
LLM Client for ResQ-Net - Interface to NVIDIA Cloud API for LLM inference.
Uses NVIDIA's cloud-hosted Llama model via the official API.
Supports API key authentication via environment variables.
"""

import sys
from pathlib import Path

# Fix import path for different machine setups
project_root = Path(__file__).parent.parent.parent.absolute()
sys.path.insert(0, str(project_root))

import json
import base64
from typing import Optional, List, Dict, Any
from pathlib import Path
from datetime import datetime

import requests
from src.utils.config import config
from src.utils.logging import get_logger

logger = get_logger(__name__)


class NvidiaLLMClient:
    """Client for interacting with NVIDIA Cloud LLM service."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = None,
        timeout: int = None
    ):
        """
        Initialize NVIDIA LLM client.
        
        Args:
            api_key: NVIDIA API key for authentication
            model: Model identifier (default: llama-3.2-11b-vision-instruct)
            timeout: Request timeout in seconds
        """
        self.api_key = api_key or config.ollama_api_key
        self.model = model or "meta/llama-3.2-11b-vision-instruct"
        self.timeout = timeout or config.ollm_timeout
        self.base_url = "https://integrate.api.nvidia.com/v1"
        self.session = requests.Session()
        
        if not self.api_key:
            raise ValueError("NVIDIA_API_KEY is required. Set OLLAMA_API_KEY environment variable.")
        
        # Setup NVIDIA API authentication
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        })
        
        logger.info("NvidiaLLMClient initialized with NVIDIA Cloud API")
        logger.info(f"Using model: {self.model}")



    def is_available(self) -> bool:
        """Check if NVIDIA API service is available."""
        try:
            response = self.session.get(
                f"{self.base_url}/models",
                timeout=5
            )
            return response.status_code == 200
        except Exception as e:
            logger.error(f"NVIDIA API service unavailable: {e}")
            return False

    def get_available_models(self) -> List[str]:
        """Get list of available models on Ollama."""
        try:
            response = self.session.get(
                f"{self.base_url}/api/tags",
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                return [model["name"] for model in data.get("models", [])]
        except Exception as e:
            logger.error(f"Failed to get available models: {e}")
        return []

    def generate_text(self, prompt: str) -> str:
        """Generate text using NVIDIA Cloud API."""
        try:
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": config.temperature,
                "max_tokens": config.max_tokens,
                "top_p": config.top_p
            }
            
            response = self.session.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            result = response.json()
            return result["choices"][0]["message"]["content"]
        except Exception as e:
            logger.error(f"Text generation failed: {e}")
            return f"Error generating text: {e}"

    def analyze_image(
        self,
        image_path: str,
        query: str,
        context: Optional[str] = None
    ) -> str:
        """
        Analyze an image using NVIDIA's vision-capable Llama model.
        
        Args:
            image_path: Path to image file
            query: Question or prompt about the image
            context: Additional context
        
        Returns:
            Analysis result
        """
        try:
            image_path = Path(image_path)
            if not image_path.exists():
                logger.error(f"Image file not found: {image_path}")
                return "Error: Image file not found"
            
            # Read and encode image to base64
            with open(image_path, "rb") as f:
                image_data = base64.standard_b64encode(f.read()).decode("utf-8")
            
            # Determine image media type
            suffix = image_path.suffix.lower()
            media_type_map = {
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".png": "image/png",
                ".gif": "image/gif",
                ".webp": "image/webp"
            }
            media_type = media_type_map.get(suffix, "image/jpeg")
            
            # Build prompt with image in NVIDIA API format
            prompt = query
            if context:
                prompt = f"{context}\n\n{query}"
            
            # Create payload with image in OpenAI/NVIDIA format
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:{media_type};base64,{image_data}"
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt
                            }
                        ]
                    }
                ],
                "temperature": config.temperature,
                "max_tokens": config.max_tokens,
                "top_p": config.top_p
            }
            
            logger.debug(f"Analyzing image: {image_path.name}")
            logger.debug(f"Image size: {len(image_data)} bytes, Media type: {media_type}")
            
            response = self.session.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                timeout=self.timeout
            )
            
            if response.status_code != 200:
                error_msg = f"NVIDIA API error {response.status_code}"
                try:
                    error_detail = response.json()
                    logger.error(f"API error details: {error_detail}")
                except:
                    logger.error(f"API response: {response.text}")
                response.raise_for_status()
            
            result = response.json()
            return result["choices"][0]["message"]["content"]
        
        except Exception as e:
            logger.error(f"Error analyzing image: {e}", exc_info=True)
            # Return a structured fallback response for the frontend
            return f"Image analysis unavailable: {str(e)}"

    def analyze_images_batch(
        self,
        image_paths: List[str],
        query: str
    ) -> List[str]:
        """
        Analyze multiple images sequentially.
        
        Args:
            image_paths: List of image file paths
            query: Query to apply to all images
        
        Returns:
            List of analysis results
        """
        results = []
        for idx, image_path in enumerate(image_paths):
            logger.info(f"Processing image {idx + 1}/{len(image_paths)}")
            result = self.analyze_image(image_path, query)
            results.append(result)
        return results

    def chain_of_thought(
        self,
        problem: str,
        max_steps: int = 5
    ) -> Dict[str, Any]:
        """
        Generate step-by-step reasoning using chain-of-thought prompting.
        
        Args:
            problem: Problem to solve
            max_steps: Maximum reasoning steps
        
        Returns:
            Dictionary with steps and final answer
        """
        try:
            cot_prompt = f"""Think through this problem step by step.

Problem: {problem}

Please provide your reasoning in the following format:
Step 1: [First observation]
Step 2: [Next insight]
...
Final Answer: [Your conclusion]
"""
            
            response = self.generate_text(cot_prompt)
            
            # Parse the response
            steps = []
            final_answer = ""
            
            for line in response.split("\n"):
                if line.startswith("Step "):
                    steps.append(line)
                elif line.startswith("Final Answer:"):
                    final_answer = line.replace("Final Answer:", "").strip()
            
            return {
                "problem": problem,
                "reasoning_steps": steps,
                "final_answer": final_answer,
                "full_response": response,
                "timestamp": datetime.now().isoformat()
            }
        
        except Exception as e:
            logger.error(f"Error in chain-of-thought reasoning: {e}")
            return {"error": str(e)}

    def summarize(self, text: str, max_length: int = 500) -> str:
        """
        Summarize text with API key support.
        
        Args:
            text: Text to summarize
            max_length: Maximum summary length
        
        Returns:
            Summary
        """
        prompt = f"""Summarize the following text in {max_length} characters or less:

{text}

Summary:"""
        return self.generate_text(prompt)

    def extract_entities(self, text: str) -> List[Dict[str, str]]:
        """
        Extract named entities from text.
        
        Args:
            text: Text to analyze
        
        Returns:
            List of entities with types
        """
        prompt = f"""Extract named entities from the following text.
Return as JSON array with {{"text": "...", "type": "..."}}.

Text: {text}

Entities:"""
        
        response = self.generate_text(prompt)
        try:
            # Try to parse as JSON
            if response.startswith("["):
                return json.loads(response)
        except json.JSONDecodeError:
            logger.warning("Failed to parse entities as JSON")
        
        return []

    def close(self):
        """Close the session."""
        self.session.close()


class WhisperClient:
    """Client for local OpenAI Whisper speech-to-text. No API key required."""

    def __init__(self, model_size: str = "base"):
        """
        Initialize Whisper client with local model.
        
        Args:
            model_size: Size of Whisper model
                       ('tiny', 'base', 'small', 'medium', 'large')
                       base = good balance of speed/accuracy (default)
        """
        try:
            import whisper
            import ssl
            
            # Disable SSL verification for model downloads if needed
            # This handles self-signed certificate issues
            ssl._create_default_https_context = ssl._create_unverified_context
            
            self.whisper = whisper
            self.model_name = model_size
            logger.info(f"Loading Whisper model '{model_size}'...")
            
            try:
                self.model = whisper.load_model(model_size)
                logger.info(f"✅ WhisperClient initialized with local Whisper model '{model_size}'")
            except Exception as e:
                if "SSL" in str(e) or "certificate" in str(e).lower():
                    logger.warning(f"SSL error loading {model_size} model, falling back to 'tiny': {e}")
                    # Fallback to tiny model which is faster to download
                    self.model = whisper.load_model("tiny")
                    self.model_name = "tiny"
                    logger.info(f"✅ WhisperClient initialized with fallback 'tiny' model")
                else:
                    raise
                    
        except ImportError:
            logger.error("openai-whisper not installed. Install with: pip install openai-whisper")
            raise ImportError("Please install openai-whisper: pip install openai-whisper")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise

    def transcribe_audio(self, audio_path: str, language: str = "en") -> str:
        """
        Transcribe audio file using local Whisper model.
        
        Args:
            audio_path: Path to audio file (mp3, mp4, mpeg, mpga, m4a, wav, webm, etc.)
            language: Language code (e.g., 'en' for English, 'es' for Spanish)
        
        Returns:
            Transcribed text
        """
        try:
            audio_path_obj = Path(audio_path)
            if not audio_path_obj.exists():
                logger.error(f"Audio file not found: {audio_path}")
                return f"Error: Audio file not found: {audio_path}"
            
            # Check file size (large files take longer)
            file_size_mb = audio_path_obj.stat().st_size / (1024 * 1024)
            logger.info(f"Transcribing audio: {audio_path_obj.name} ({file_size_mb:.1f}MB)")
            
            # Transcribe using local Whisper model
            logger.info(f"Starting transcription with '{self.model_name}' model...")
            result = self.model.transcribe(
                str(audio_path),
                language=language,
                verbose=False
            )
            
            transcription = result.get("text", "").strip()
            logger.info(f"✅ Transcription completed: {len(transcription)} characters")
            return transcription
        
        except Exception as e:
            error_str = str(e)
            logger.error(f"Error transcribing audio: {e}", exc_info=True)
            
            # Provide helpful error messages for common issues
            if "SSL" in error_str or "certificate" in error_str.lower():
                return "Error: SSL certificate verification failed. Please check your network connection."
            elif "Audio" in error_str or "format" in error_str.lower():
                return "Error: Could not process audio file. Please ensure it's a valid audio format (mp3, wav, m4a, etc.)"
            else:
                return f"Transcription failed: {error_str}"

    def analyze_transcription(self, transcription: str, context: str = "") -> str:
        """
        Use NVIDIA LLM to analyze transcribed audio.
        
        Args:
            transcription: The transcribed text
            context: Additional context about the audio
        
        Returns:
            Analysis of the transcription
        """
        try:
            llm_client = get_llm_client()
            
            analysis_prompt = f"""Analyze this radio communication or audio transcription for emergency response:

TRANSCRIPTION:
{transcription}

CONTEXT:
{context if context else "Field communication"}

Provide:
1. Key information extracted (locations, hazards, people involved)
2. Priority level (CRITICAL/HIGH/MEDIUM/LOW)
3. Recommended immediate actions
4. Resources needed
5. Any potential dangers mentioned

Be concise and actionable."""
            
            analysis = llm_client.generate_text(analysis_prompt)
            return analysis
        
        except Exception as e:
            logger.error(f"Error analyzing transcription: {e}")
            return f"Analysis failed: {str(e)}"

    def close(self):
        """Close the session."""
        self.session.close()


# Global client instances
_nvidia_client: Optional[NvidiaLLMClient] = None
_whisper_client: Optional[WhisperClient] = None


def get_llm_client() -> NvidiaLLMClient:
    """Get or create global NVIDIA LLM client instance."""
    global _nvidia_client
    if _nvidia_client is None:
        _nvidia_client = NvidiaLLMClient()
    return _nvidia_client


def get_whisper_client() -> WhisperClient:
    """Get or create global Whisper client instance."""
    global _whisper_client
    if _whisper_client is None:
        _whisper_client = WhisperClient()
    return _whisper_client
