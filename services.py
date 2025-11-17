"""
Service Integrations
Handles API calls to ElevenLabs (STT/TTS) and OpenRouter (LLM)
"""

import os
from io import BytesIO
from typing import Optional, Tuple
from elevenlabs.client import ElevenLabs
from openai import OpenAI


class ServiceError(Exception):
    """Base exception for service errors"""
    pass


class STTService:
    """ElevenLabs Speech-to-Text service"""
    
    def __init__(self, api_key: str):
        """
        Initialize STT service.
        
        Args:
            api_key: ElevenLabs API key
        """
        self.client = ElevenLabs(api_key=api_key)
    
    def transcribe(self, audio_bytes: bytes, language_code: Optional[str] = None) -> Tuple[str, str]:
        """
        Transcribe audio to text with language detection.
        
        Args:
            audio_bytes: Audio data in WAV format
            language_code: Language code (None for auto-detect)
        
        Returns:
            Tuple of (transcribed_text, detected_language_code)
        
        Raises:
            ServiceError: If transcription fails
        """
        try:
            print("🎯 Transcribing audio...")
            
            audio_file = BytesIO(audio_bytes)
            
            # Ensure empty string is converted to None
            if language_code == "":
                language_code = None
            
            # Call ElevenLabs STT - only pass language_code if it's not None
            if language_code is None:
                # Auto-detect language - don't pass the parameter at all
                result = self.client.speech_to_text.convert(
                    file=audio_file,
                    model_id="scribe_v1",
                )
            else:
                # Use specified language
                result = self.client.speech_to_text.convert(
                    file=audio_file,
                    model_id="scribe_v1",
                    language_code=language_code,
                )
            
            # Extract text and language
            text = result.text if hasattr(result, 'text') else str(result)
            
            # Try to get detected language
            detected_lang = "eng"  # default
            if hasattr(result, 'language_code') and result.language_code:
                detected_lang = result.language_code
            elif language_code:
                detected_lang = language_code
            
            print(f"✅ Transcribed: '{text}' (language: {detected_lang})")
            return text.strip(), detected_lang
            
        except Exception as e:
            raise ServiceError(f"STT failed: {e}")


class TTSService:
    """ElevenLabs Text-to-Speech service"""
    
    # Child-friendly voices
    VOICES = {
        "default": "JBFqnCBsd6RMkjVDRZzb",  # George - warm male voice
        "bella": "EXAVITQu4vr4xnSDxMaL",    # Bella - friendly female voice
        "rachel": "21m00Tcm4TlvDq8ikWAM",   # Rachel - calm female voice
    }
    
    def __init__(self, api_key: str, voice: str = "default"):
        """
        Initialize TTS service.
        
        Args:
            api_key: ElevenLabs API key
            voice: Voice ID or name
        """
        self.client = ElevenLabs(api_key=api_key)
        self.api_key = api_key  # Store for websocket use
        self.voice_id = self.VOICES.get(voice, voice)
    
    def synthesize(self, text: str) -> bytes:
        """
        Convert text to speech.
        
        Args:
            text: Text to convert
        
        Returns:
            Audio data as bytes (MP3 format)
        
        Raises:
            ServiceError: If synthesis fails
        """
        try:
            print("🗣️  Generating speech...")
            
            # Call ElevenLabs TTS
            audio_generator = self.client.text_to_speech.convert(
                text=text,
                voice_id=self.voice_id,
                model_id="eleven_multilingual_v2",
                output_format="mp3_44100_128",
            )
            
            # Collect audio bytes
            audio_bytes = b""
            for chunk in audio_generator:
                if isinstance(chunk, bytes):
                    audio_bytes += chunk
            
            print(f"✅ Generated {len(audio_bytes)} bytes of audio")
            return audio_bytes
            
        except Exception as e:
            raise ServiceError(f"TTS failed: {e}")
    
    def synthesize_stream(self, text: str):
        """
        Convert text to speech using ElevenLabs HTTP streaming API.
        
        Args:
            text: Text to convert to speech
        
        Yields:
            Audio data chunks as bytes (MP3 format)
        
        Raises:
            ServiceError: If synthesis fails
        """
        try:
            print("🗣️  Starting streaming speech generation...")
            
            # Call ElevenLabs streaming TTS
            audio_stream = self.client.text_to_speech.stream(
                text=text,
                voice_id=self.voice_id,
                model_id="eleven_multilingual_v2",
            )
            
            # Yield audio chunks as they arrive
            audio_count = 0
            for chunk in audio_stream:
                if isinstance(chunk, bytes):
                    audio_count += len(chunk)
                    yield chunk
            
            print(f"✅ Streaming TTS complete: {audio_count} bytes")
            
        except Exception as e:
            raise ServiceError(f"TTS streaming failed: {e}")


class LLMService:
    """OpenRouter LLM service"""
    
    def __init__(self, api_key: str, model: str = "openai/gpt-4o-mini"):
        """
        Initialize LLM service.
        
        Args:
            api_key: OpenRouter API key
            model: Model to use
        """
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )
        self.model = model
    
    def generate(self, system_prompt: str, user_message: str, 
                temperature: float = 0.7) -> str:
        """
        Generate text using LLM.
        
        Args:
            system_prompt: System prompt defining behavior
            user_message: User's message
            temperature: Sampling temperature (0-1)
        
        Returns:
            Generated text
        
        Raises:
            ServiceError: If generation fails
        """
        try:
            print("🤖 Generating story...")
            
            response = self.client.chat.completions.create(
                extra_headers={
                    "HTTP-Referer": "https://github.com/elevenlabs/storytelling-agent",
                    "X-Title": "Fable Kids Storytelling Agent",
                },
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=temperature,
                max_tokens=500,  # Keep responses concise
            )
            
            text = response.choices[0].message.content
            print(f"✅ Generated {len(text)} characters")
            return text.strip()
            
        except Exception as e:
            raise ServiceError(f"LLM generation failed: {e}")
    
    def generate_with_history(self, system_prompt: str, messages: list,
                             temperature: float = 0.7) -> str:
        """
        Generate text with conversation history.
        
        Args:
            system_prompt: System prompt defining behavior
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature (0-1)
        
        Returns:
            Generated text
        
        Raises:
            ServiceError: If generation fails
        """
        try:
            print("🤖 Generating story continuation...")
            
            # Prepare messages with system prompt
            full_messages = [{"role": "system", "content": system_prompt}] + messages
            
            response = self.client.chat.completions.create(
                extra_headers={
                    "HTTP-Referer": "https://github.com/elevenlabs/storytelling-agent",
                    "X-Title": "Fable Kids Storytelling Agent",
                },
                model=self.model,
                messages=full_messages,
                temperature=temperature,
                max_tokens=500,
            )
            
            text = response.choices[0].message.content
            print(f"✅ Generated {len(text)} characters")
            return text.strip()
            
        except Exception as e:
            raise ServiceError(f"LLM generation failed: {e}")
    
    def generate_stream(self, system_prompt: str, user_message: str,
                       temperature: float = 0.7):
        """
        Generate text using LLM with streaming.
        
        Args:
            system_prompt: System prompt defining behavior
            user_message: User's message
            temperature: Sampling temperature (0-1)
        
        Yields:
            Text chunks as they are generated
        
        Raises:
            ServiceError: If generation fails
        """
        try:
            print("🤖 Streaming story generation...")
            
            response = self.client.chat.completions.create(
                extra_headers={
                    "HTTP-Referer": "https://github.com/elevenlabs/storytelling-agent",
                    "X-Title": "Fable Kids Storytelling Agent",
                },
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=temperature,
                max_tokens=500,
                stream=True,
            )
            
            for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
            
        except Exception as e:
            raise ServiceError(f"LLM streaming failed: {e}")
    
    def generate_stream_with_history(self, system_prompt: str, messages: list,
                                     temperature: float = 0.7):
        """
        Generate text with conversation history and streaming.
        
        Args:
            system_prompt: System prompt defining behavior
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature (0-1)
        
        Yields:
            Text chunks as they are generated
        
        Raises:
            ServiceError: If generation fails
        """
        try:
            print("🤖 Streaming story continuation...")
            
            # Prepare messages with system prompt
            full_messages = [{"role": "system", "content": system_prompt}] + messages
            
            response = self.client.chat.completions.create(
                extra_headers={
                    "HTTP-Referer": "https://github.com/elevenlabs/storytelling-agent",
                    "X-Title": "Fable Kids Storytelling Agent",
                },
                model=self.model,
                messages=full_messages,
                temperature=temperature,
                max_tokens=500,
                stream=True,
            )
            
            for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
            
        except Exception as e:
            raise ServiceError(f"LLM streaming failed: {e}")


def initialize_services(elevenlabs_key: str, openrouter_key: str) -> Tuple[STTService, TTSService, LLMService]:
    """
    Initialize all services.
    
    Args:
        elevenlabs_key: ElevenLabs API key
        openrouter_key: OpenRouter API key
    
    Returns:
        Tuple of (stt_service, tts_service, llm_service)
    
    Raises:
        ValueError: If API keys are missing
    """
    if not elevenlabs_key:
        raise ValueError("ElevenLabs API key is required")
    if not openrouter_key:
        raise ValueError("OpenRouter API key is required")
    
    print("🔧 Initializing services...")
    
    stt = STTService(elevenlabs_key)
    tts = TTSService(elevenlabs_key, voice="default")
    llm = LLMService(openrouter_key)
    
    print("✅ All services initialized")
    
    return stt, tts, llm


if __name__ == "__main__":
    """Test services (requires .env file)"""
    from dotenv import load_dotenv
    
    load_dotenv()
    
    print("🧪 Testing Services")
    print("=" * 50)
    
    try:
        stt, tts, llm = initialize_services(
            os.getenv("ELEVENLABS_API_KEY"),
            os.getenv("OPENROUTER_API_KEY")
        )
        
        # Test LLM
        print("\n📝 Testing LLM...")
        response = llm.generate(
            system_prompt="You are a helpful assistant.",
            user_message="Say 'Services working!' in a friendly way."
        )
        print(f"LLM Response: {response}")
        
        # Test TTS
        print("\n🎤 Testing TTS...")
        audio = tts.synthesize("Hello! This is a test.")
        print(f"Generated audio: {len(audio)} bytes")
        
        print("\n✅ All services working!")
        
    except Exception as e:
        print(f"\n❌ Service test failed: {e}")

