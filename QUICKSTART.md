# 🚀 Quick Start Guide

## Installation & Setup (5 minutes)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Keys

Create a `.env` file in the project directory:

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```
ELEVENLABS_API_KEY=sk_your_elevenlabs_key_here
OPENROUTER_API_KEY=sk_your_openrouter_key_here
```

**Get Your API Keys:**
- ElevenLabs: https://elevenlabs.io/app/settings/api-keys
- OpenRouter: https://openrouter.ai/keys

### 3. Test Audio System (Optional but Recommended)

```bash
python audio_handler.py
```

This will:
- List your audio devices
- Record 3 seconds of audio
- Play it back to confirm your microphone works

### 4. Test Services (Optional)

```bash
python services.py
```

This verifies your API keys are working correctly.

## Running the App

```bash
python main.py
```

## First Time Usage

### Language Detection Example

**English:**
1. Press Enter
2. Say: "Tell me a story about a brave little mouse"
3. Listen to the story
4. Press Enter when prompted
5. Say: "The mouse should help his friend"
6. Continue until the story ends

**Spanish:**
1. Press Enter
2. Say: "Cuéntame un cuento sobre un dragón amigable"
3. Escucha el cuento
4. Continue in Spanish

**Bulgarian:**
1. Press Enter
2. Say: "Разкажи ми приказка за смелo зайче"
3. Слушай приказката
4. Continue in Bulgarian

**Catalan:**
1. Press Enter
2. Say: "Explica'm un conte sobre una fada màgica"
3. Escolta el conte
4. Continue in Catalan

## Interaction Flow

```
1. App starts → Welcome banner
2. Press ENTER → Starts recording
3. Speak your idea → Auto-stops after silence
4. App transcribes → Detects language (first time only)
5. App generates story → Shows text
6. App speaks story → Plays audio
7. Loop back to step 2 for next section
8. Story ends → Option to start new story
```

## Tips for Best Results

### Audio Quality
- Speak clearly, at normal pace
- Use a quiet environment
- Position microphone 6-12 inches from mouth
- Avoid background noise (TV, music, etc.)

### Story Ideas
Good prompts:
- ✅ "A story about friendship and sharing"
- ✅ "A magical forest with talking animals"
- ✅ "A robot learning to be kind"
- ✅ "An adventure with a brave dinosaur"

Avoid:
- ❌ Too vague: "Tell me a story"
- ❌ Too complex: "A story about quantum physics"
- ❌ Unsafe themes: "A story with battles and weapons"

### Making Choices
When the story asks what the character should do:
- Listen to the options presented
- Pick one and say it clearly
- Or describe your own safe choice

## Troubleshooting

### "No audio recorded"
- Check System Preferences → Security & Privacy → Microphone
- Enable Terminal/iTerm
- Restart Terminal

### "API key error"
- Verify `.env` file exists in project folder
- Check API keys are valid and active
- No extra spaces in `.env` file

### "Could not generate safe content"
- The safety system rejected the content
- Try a different, more child-friendly theme

### "Transcription error"
- Speak more clearly
- Reduce background noise
- Try recording again

### Audio playback issues
- Check system volume
- Check default audio output device
- Restart the app

## Testing Checklist

- [ ] Dependencies installed successfully
- [ ] `.env` file created with valid API keys
- [ ] Audio test passes (record & playback)
- [ ] Service test passes (API connections work)
- [ ] App starts without errors
- [ ] Can record voice input
- [ ] Language is detected correctly
- [ ] Story generates successfully
- [ ] Story audio plays correctly
- [ ] Can continue story with choices
- [ ] Story ends properly
- [ ] Can start new story after completion
- [ ] Ctrl+C exits gracefully

## Example Session

```
🧚 FABLE - Your Magical Storytelling Companion 🧚

Press ENTER to speak...
[Press Enter]

🎤 Recording... (speak now)
[Say: "Tell me about a friendly robot who learns to share"]

✅ Recording complete
🎯 Transcribing audio...
✅ Transcribed: "Tell me about a friendly robot who learns to share"
🌍 Language set to: eng
🤖 Generating story...
✅ Generated story

📖 ================================================
Once upon a time, in a colorful city full of lights 
and sounds, there lived a small robot named Bolt. 
Bolt was shiny and blue, with bright green eyes 
that sparkled like emeralds...
================================================

🗣️  Generating speech...
🔊 Playing audio...
✅ Playback complete

Press ENTER to speak...
[Continue...]
```

## Advanced: Component Testing

Test individual components:

```bash
# Test audio only
python audio_handler.py

# Test services only  
python services.py

# Test story engine only
python story_engine.py
```

## Need Help?

1. Check the troubleshooting section above
2. Review README.md for detailed information
3. Ensure all requirements are installed
4. Verify API keys are active and have credits

Happy storytelling! ✨

