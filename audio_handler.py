"""
Audio Handler Module
Handles microphone recording and audio playback using sounddevice
"""

import sounddevice as sd
import soundfile as sf
import numpy as np
import io
import sys
import queue
import threading
from typing import Optional


# Audio configuration
SAMPLE_RATE = 16000  # 16kHz for speech recognition
CHANNELS = 1  # Mono
DTYPE = 'int16'  # 16-bit audio


def list_audio_devices():
    """List all available audio devices for debugging"""
    print("\n🎙️  Available audio devices:")
    print(sd.query_devices())
    print()


def record_audio(duration: int = 10, silence_threshold: float = 0.01, 
                 silence_duration: float = 2.0) -> Optional[bytes]:
    """
    Record audio from the microphone with automatic silence detection.
    
    Args:
        duration: Maximum recording duration in seconds
        silence_threshold: Audio level below which is considered silence (0-1)
        silence_duration: Seconds of silence before auto-stopping
    
    Returns:
        Audio data as WAV bytes, or None if recording failed
    """
    try:
        print("🎤 Recording... (speak now, will auto-stop after silence)")
        
        recording = []
        silence_counter = 0
        silence_samples = int(silence_duration * SAMPLE_RATE)
        
        def callback(indata, frames, time, status):
            """Called for each audio block"""
            if status:
                print(f"Audio status: {status}", file=sys.stderr)
            recording.append(indata.copy())
            
            # Check for silence
            nonlocal silence_counter
            if np.abs(indata).mean() < silence_threshold:
                silence_counter += frames
            else:
                silence_counter = 0
        
        # Record with callback
        with sd.InputStream(samplerate=SAMPLE_RATE, channels=CHANNELS,
                          dtype=DTYPE, callback=callback):
            # Wait for max duration or silence
            frames_recorded = 0
            max_frames = duration * SAMPLE_RATE
            
            while frames_recorded < max_frames:
                sd.sleep(100)  # Check every 100ms
                frames_recorded = sum(len(chunk) for chunk in recording)
                
                # Stop if silence detected
                if silence_counter >= silence_samples:
                    print("✅ Silence detected, stopping recording")
                    break
        
        if not recording:
            print("⚠️  No audio recorded")
            return None
        
        # Combine all chunks
        audio_data = np.concatenate(recording, axis=0)
        
        # Convert to bytes (WAV format)
        audio_bytes = io.BytesIO()
        sf.write(audio_bytes, audio_data, SAMPLE_RATE, format='WAV', subtype='PCM_16')
        audio_bytes.seek(0)
        
        print(f"✅ Recording complete: {len(audio_data) / SAMPLE_RATE:.1f} seconds")
        return audio_bytes.read()
        
    except Exception as e:
        print(f"❌ Recording error: {e}")
        print("\n💡 Troubleshooting:")
        print("   1. Check System Preferences → Security & Privacy → Microphone")
        print("   2. Ensure Terminal has microphone access")
        print("   3. Try restarting Terminal after granting permissions")
        return None


def play_audio(audio_data: bytes) -> bool:
    """
    Play audio from bytes.
    
    Args:
        audio_data: Audio data in WAV or MP3 format
    
    Returns:
        True if playback successful, False otherwise
    """
    try:
        print("🔊 Playing audio...")
        
        # Load audio from bytes
        audio_bytes = io.BytesIO(audio_data)
        data, samplerate = sf.read(audio_bytes)
        
        # Play the audio
        sd.play(data, samplerate)
        sd.wait()  # Wait until playback is finished
        
        print("✅ Playback complete")
        return True
        
    except Exception as e:
        print(f"❌ Playback error: {e}")
        return False


def play_audio_stream(audio_stream) -> bool:
    """
    Play audio from a stream of chunks.
    
    Args:
        audio_stream: Iterator or generator yielding audio chunks (MP3 bytes)
    
    Returns:
        True if playback successful, False otherwise
    """
    try:
        print("🔊 Starting streaming audio playback...")
        
        # Queue for audio data
        audio_queue = queue.Queue()
        playback_finished = threading.Event()
        has_error = threading.Event()
        
        # Default sample rate for MP3
        target_samplerate = 44100
        
        def audio_callback(outdata, frames, time, status):
            """Called by sounddevice for each audio block"""
            if status:
                print(f"Audio playback status: {status}", file=sys.stderr)
            
            try:
                # Get data from queue
                data = audio_queue.get_nowait()
                
                if data is None:
                    # No more data, fill with zeros and stop
                    outdata.fill(0)
                    playback_finished.set()
                    raise sd.CallbackStop()
                
                # Ensure data fits the buffer
                if len(data) < len(outdata):
                    outdata[:len(data)] = data
                    outdata[len(data):].fill(0)
                else:
                    outdata[:] = data[:len(outdata)]
                    # Put remainder back in queue
                    if len(data) > len(outdata):
                        audio_queue.put(data[len(outdata):])
                        
            except queue.Empty:
                # No data available yet, output silence
                outdata.fill(0)
        
        # Background thread to process incoming audio chunks
        def process_stream():
            try:
                for chunk in audio_stream:
                    if chunk:
                        # Decode MP3 chunk
                        chunk_io = io.BytesIO(chunk)
                        try:
                            data, samplerate = sf.read(chunk_io)
                            
                            # Convert to mono if stereo
                            if len(data.shape) > 1:
                                data = np.mean(data, axis=1)
                            
                            # Ensure correct shape
                            if data.ndim == 1:
                                data = data.reshape(-1, 1)
                            
                            # Add to queue in chunks
                            chunk_size = 1024
                            for i in range(0, len(data), chunk_size):
                                audio_queue.put(data[i:i+chunk_size])
                        except Exception as e:
                            print(f"Warning: Could not decode audio chunk: {e}")
                            continue
                
                # Signal end of stream
                audio_queue.put(None)
                
            except Exception as e:
                print(f"Error processing audio stream: {e}")
                has_error.set()
                audio_queue.put(None)
        
        # Start processing thread
        processor_thread = threading.Thread(target=process_stream, daemon=True)
        processor_thread.start()
        
        # Wait a bit for initial buffering
        import time
        time.sleep(0.5)
        
        # Start playback stream
        with sd.OutputStream(
            channels=1,
            samplerate=target_samplerate,
            callback=audio_callback,
            dtype='float32'
        ):
            # Wait until playback finished or error
            while not playback_finished.is_set() and not has_error.is_set():
                sd.sleep(100)
        
        # Wait for processor to finish
        processor_thread.join(timeout=2.0)
        
        if has_error.is_set():
            print("⚠️  Streaming playback encountered errors")
            return False
        
        print("✅ Streaming playback complete")
        return True
        
    except Exception as e:
        print(f"❌ Streaming playback error: {e}")
        return False


def test_microphone() -> bool:
    """
    Test microphone by recording and playing back 3 seconds.
    
    Returns:
        True if test successful, False otherwise
    """
    print("\n🎤 Microphone Test")
    print("=" * 50)
    print("Say something for 3 seconds...")
    
    audio = record_audio(duration=3, silence_duration=1.0)
    
    if audio:
        print("\nPlaying back your recording...")
        return play_audio(audio)
    
    return False


if __name__ == "__main__":
    """Run microphone test when executed directly"""
    print("🎙️  Audio Handler Test")
    print("=" * 50)
    
    # List devices
    list_audio_devices()
    
    # Run test
    success = test_microphone()
    
    if success:
        print("\n✅ Audio system working correctly!")
    else:
        print("\n❌ Audio system test failed. Please check troubleshooting steps.")

