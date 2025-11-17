#!/usr/bin/env python3
"""
Fable - Kids Storytelling Agent
Main application entry point
"""

import os
import sys
import threading
import queue
from dotenv import load_dotenv
from audio_handler import record_audio, play_audio
from services import initialize_services, ServiceError
from story_engine import create_story_engine


# ASCII art banner
BANNER = """
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║   🧚  FABLE - Your Magical Storytelling Companion  🧚   ║
║                                                          ║
║           Where imagination comes to life!               ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
"""


WELCOME_MESSAGE_TEXT = """
Welcome, young adventurer! 👋

I'm Fable, and I create magical stories just for you!

🎤 How it works:
   1. Press ENTER when you want to speak
   2. Tell me what kind of story you'd like
   3. I'll create a wonderful adventure for you
   4. You can make choices to shape the story!

🌍 I speak English, Spanish, Bulgarian, and Catalan
   (I'll detect which language you speak)

Press Ctrl+C anytime to exit.

Let's begin your adventure! ✨
"""

# Shorter spoken version of welcome message
WELCOME_MESSAGE_SPOKEN = """
Welcome, young adventurer! I'm Fable, and I create magical stories just for you!
Press Enter when you want to speak, and tell me what kind of story you'd like.
I speak English, Spanish, Bulgarian, and Catalan. Let's begin your adventure!
"""


def clear_screen():
    """Clear the terminal screen"""
    os.system('clear' if os.name != 'nt' else 'cls')


def print_banner():
    """Print the welcome banner"""
    clear_screen()
    print(BANNER)
    print(WELCOME_MESSAGE_TEXT)


def wait_for_enter(message: str = "Press ENTER to speak..."):
    """Wait for user to press Enter"""
    try:
        input(f"\n{message} ")
    except KeyboardInterrupt:
        raise
    except EOFError:
        pass


def speak_and_play(text: str, tts_service) -> bool:
    """
    Convert text to speech and play it.
    
    Args:
        text: Text to speak
        tts_service: TTS service instance
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Generate speech
        audio_bytes = tts_service.synthesize(text)
        
        # Play audio
        return play_audio(audio_bytes)
        
    except ServiceError as e:
        print(f"❌ Speech error: {e}")
        return False


def stream_and_speak(text_generator, tts_service, llm_service, system_prompt, user_message, use_history=False, messages=None) -> str:
    """
    Stream LLM generation, display text word-by-word,
    and stream TTS audio as soon as each sentence is ready.
    
    Args:
        text_generator: Generator function that yields text chunks (not used, kept for compatibility)
        tts_service: TTS service instance
        llm_service: LLM service instance
        system_prompt: System prompt for LLM
        user_message: User message for LLM
        use_history: Whether to use conversation history
        messages: Conversation history messages
    
    Returns:
        Complete generated text
    """
    try:
        full_text = []
        sentence_queue = queue.Queue()
        text_done = threading.Event()
        audio_done = threading.Event()
        
        print("📖 " + "=" * 50)
        
        def process_text():
            """Stream text from LLM, display it, and extract sentences"""
            try:
                buffer = ""
                sentence_terminators = {'.', '!', '?'}
                
                # Get text stream from LLM
                if use_history:
                    text_stream = llm_service.generate_stream_with_history(
                        system_prompt=system_prompt,
                        messages=messages,
                        temperature=0.7
                    )
                else:
                    text_stream = llm_service.generate_stream(
                        system_prompt=system_prompt,
                        user_message=user_message,
                        temperature=0.7
                    )
                
                # Process text stream
                for chunk in text_stream:
                    # Display chunk immediately
                    print(chunk, end='', flush=True)
                    full_text.append(chunk)
                    buffer += chunk
                    
                    # Check for complete sentences
                    while True:
                        found = False
                        for i, char in enumerate(buffer):
                            if char in sentence_terminators:
                                # Check if it's really end of sentence
                                if i + 1 < len(buffer) and buffer[i + 1] == ' ':
                                    sentence = buffer[:i + 1].strip()
                                    if sentence:
                                        sentence_queue.put(sentence)
                                    buffer = buffer[i + 1:].lstrip()
                                    found = True
                                    break
                        if not found:
                            break
                
                # Add remaining text as final sentence
                if buffer.strip():
                    sentence_queue.put(buffer.strip())
                
                print("\n" + "=" * 50 + "\n")
                
            except Exception as e:
                print(f"\n❌ Text streaming error: {e}")
                import traceback
                traceback.print_exc()
            finally:
                sentence_queue.put(None)  # Signal end
                text_done.set()
        
        def process_audio():
            """Process sentences and stream TTS audio"""
            try:
                import io
                import soundfile as sf
                import sounddevice as sd
                
                while True:
                    sentence = sentence_queue.get()
                    if sentence is None:  # End signal
                        break
                    
                    # Stream TTS for this sentence
                    try:
                        audio_stream = tts_service.synthesize_stream(sentence)
                        
                        # Collect all audio chunks for this sentence
                        audio_data = b""
                        for chunk in audio_stream:
                            if isinstance(chunk, bytes):
                                audio_data += chunk
                        
                        # Play the complete audio for this sentence
                        if audio_data:
                            audio_io = io.BytesIO(audio_data)
                            data, samplerate = sf.read(audio_io)
                            sd.play(data, samplerate)
                            sd.wait()  # Wait for this sentence to finish playing
                            
                    except Exception as e:
                        print(f"⚠️  Audio error for sentence: {e}")
                        continue
                
            except Exception as e:
                print(f"❌ Audio processing error: {e}")
                import traceback
                traceback.print_exc()
            finally:
                audio_done.set()
        
        # Start text processing thread
        text_thread = threading.Thread(target=process_text, daemon=True)
        text_thread.start()
        
        # Start audio processing thread
        audio_thread = threading.Thread(target=process_audio, daemon=True)
        audio_thread.start()
        
        # Wait for both to complete
        text_thread.join()
        audio_thread.join()
        
        # Return complete text
        return ''.join(full_text).strip()
        
    except Exception as e:
        print(f"❌ Streaming error: {e}")
        import traceback
        traceback.print_exc()
        return ""


def main():
    """Main application loop"""
    
    # Load environment variables
    load_dotenv()
    
    # Print welcome
    print_banner()
    
    # Get API keys
    elevenlabs_key = os.getenv("ELEVENLABS_API_KEY")
    openrouter_key = os.getenv("OPENROUTER_API_KEY")
    
    if not elevenlabs_key or not openrouter_key:
        print("❌ Error: API keys not found!")
        print("\nPlease create a .env file with:")
        print("  ELEVENLABS_API_KEY=your_key_here")
        print("  OPENROUTER_API_KEY=your_key_here")
        print("\nSee .env.example for template")
        sys.exit(1)
    
    # Initialize services
    try:
        print("🔧 Starting up magical systems...")
        stt_service, tts_service, llm_service = initialize_services(
            elevenlabs_key, 
            openrouter_key
        )
        print("✅ All systems ready!\n")
        
        # Play welcome message
        print("🎙️  Speaking welcome message...")
        try:
            speak_and_play(WELCOME_MESSAGE_SPOKEN, tts_service)
        except Exception as e:
            print(f"⚠️  Could not play welcome audio: {e}")
            print("(Continuing anyway...)\n")
        
    except Exception as e:
        print(f"❌ Startup error: {e}")
        sys.exit(1)
    
    # Create story engine
    engine = create_story_engine(llm_service)
    
    # Track if we've detected language
    language_detected = False
    
    try:
        while True:
            # Get user input via voice
            wait_for_enter("Press ENTER to speak...")
            
            audio_bytes = record_audio(duration=10, silence_duration=2.0)
            
            if not audio_bytes:
                print("⚠️  No audio recorded. Try again!")
                continue
            
            # Transcribe with language detection (only first time)
            try:
                if not language_detected:
                    # First time - detect language
                    text, detected_lang = stt_service.transcribe(audio_bytes, language_code=None)
                    engine.set_language(detected_lang)
                    language_detected = True
                else:
                    # Use detected language
                    text, _ = stt_service.transcribe(audio_bytes, language_code=engine.language_code)
                
                if not text or text.strip() == "":
                    print("⚠️  Couldn't understand that. Try speaking more clearly!")
                    continue
                
                print(f"👂 You said: \"{text}\"\n")
                
            except ServiceError as e:
                print(f"❌ Transcription error: {e}")
                continue
            
            # Generate story response with streaming
            try:
                from prompts import get_system_prompt, get_initial_prompt, get_continuation_prompt
                
                if engine.state.value == "start":
                    print("✨ Creating your magical story...\n")
                    
                    # Use streaming for initial story
                    system_prompt = get_system_prompt(engine.language_code)
                    user_message = get_initial_prompt(text)
                    
                    response = stream_and_speak(
                        text_generator=None,
                        tts_service=tts_service,
                        llm_service=llm_service,
                        system_prompt=system_prompt,
                        user_message=user_message,
                        use_history=False,
                        messages=None
                    )
                    
                    # Update engine state manually
                    if response:
                        from story_engine import StoryState
                        engine.state = StoryState.INTRO
                        engine.section_count = 1
                        engine.story_sections.append(response)
                        engine.conversation_history.append({"role": "user", "content": user_message})
                        engine.conversation_history.append({"role": "assistant", "content": response})
                else:
                    print("✨ Continuing the adventure...\n")
                    
                    # Use streaming for continuation
                    system_prompt = get_system_prompt(engine.language_code)
                    story_so_far = "\n\n".join(engine.story_sections[-2:])
                    
                    # Check if we should end the story
                    if engine.section_count >= engine.max_sections:
                        prompt = get_continuation_prompt(text, story_so_far)
                        prompt += "\n\nThis should be the FINAL section. Bring the story to a happy ending with a clear moral lesson."
                        from story_engine import StoryState
                        engine.state = StoryState.ENDING
                    else:
                        prompt = get_continuation_prompt(text, story_so_far)
                    
                    # Prepare messages with history
                    temp_history = engine.conversation_history + [{"role": "user", "content": text}]
                    
                    response = stream_and_speak(
                        text_generator=None,
                        tts_service=tts_service,
                        llm_service=llm_service,
                        system_prompt=system_prompt,
                        user_message=text,
                        use_history=True,
                        messages=temp_history
                    )
                    
                    # Update engine state manually
                    if response:
                        from story_engine import StoryState
                        engine.section_count += 1
                        engine.story_sections.append(response)
                        engine.conversation_history.append({"role": "user", "content": text})
                        engine.conversation_history.append({"role": "assistant", "content": response})
                        
                        if engine.state == StoryState.ENDING:
                            engine.state = StoryState.COMPLETE
                        else:
                            engine.state = StoryState.CONTINUATION
                
                if not response:
                    print("❌ Couldn't generate story. Please try again!")
                    continue
                
                # Check if story is complete
                if engine.is_complete():
                    print("\n✨ The End! ✨\n")
                    print("Would you like another story? 🌟")
                    
                    # Wait for response
                    wait_for_enter("Press ENTER to answer...")
                    audio_bytes = record_audio(duration=5, silence_duration=1.5)
                    
                    if audio_bytes:
                        text, _ = stt_service.transcribe(audio_bytes, language_code=engine.language_code)
                        text_lower = text.lower()
                        
                        if "yes" in text_lower or "yeah" in text_lower or "sure" in text_lower or "sí" in text_lower or "да" in text_lower or "sí" in text_lower:
                            print("\n🎉 Wonderful! Let's create a new adventure!\n")
                            engine.reset()
                        else:
                            print("\n👋 Thank you for sharing this magical time with me!")
                            print("Come back anytime for more stories! ✨\n")
                            break
                    else:
                        # No response, assume they want to continue
                        print("\n🎉 Let's create another adventure!\n")
                        engine.reset()
                
            except ServiceError as e:
                print(f"❌ Story generation error: {e}")
                continue
            except Exception as e:
                print(f"❌ Unexpected error: {e}")
                continue
    
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye, young adventurer!")
        print("Thank you for letting me tell you stories! ✨")
        print("Come back soon for more magical adventures!\n")
        sys.exit(0)


if __name__ == "__main__":
    main()

