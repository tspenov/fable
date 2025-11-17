# 🧚 Fable - Kids Storytelling Agent

An interactive AI storytelling companion for children that listens, creates safe age-appropriate stories, and speaks in a friendly voice.

## ✨ Features

- **Voice Interaction**: Speak naturally, the app understands you
- **Multilingual Support**: Automatically detects and responds in English, Spanish, Bulgarian, or Catalan
- **Interactive Stories**: Make choices that shape the story
- **Safety First**: Built-in guardrails ensure age-appropriate content (ages 4-10)
- **Child-Friendly Voice**: Natural, warm narration using ElevenLabs TTS

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- macOS (optimized for macOS audio)
- Microphone access
- API keys from:
  - [ElevenLabs](https://elevenlabs.io/app/settings/api-keys)
  - [OpenRouter](https://openrouter.ai/keys)

### Installation

1. **Clone or download this project**

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up API keys**
   
   Create a `.env` file in the project root:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your API keys:
   ```
   ELEVENLABS_API_KEY=your_actual_key_here
   OPENROUTER_API_KEY=your_actual_key_here
   ```

4. **Run the app**
   ```bash
   python main.py
   ```

### First Time Setup (macOS)

When you first run the app, macOS may ask for microphone permissions:
- Click "OK" to allow
- If you accidentally denied it, go to System Preferences → Security & Privacy → Privacy → Microphone and enable it for Terminal

## 🎮 How to Use

1. **Start the app**: `python main.py`
2. **Press Enter** when you see "Press Enter to speak..."
3. **Speak your story idea**: 
   - "Tell me a story about a brave dinosaur"
   - "I want a story about friendship"
   - "Tell me about a magical forest"
4. **Listen to the story** as it's narrated
5. **Make choices** when asked by pressing Enter and speaking
6. **Continue** until the story ends
7. **Press Ctrl+C** to exit anytime

## 🎤 Interaction Tips

- Speak clearly after pressing Enter
- Wait for the beep (recording indicator)
- The app will automatically stop recording after 5 seconds of silence
- You can interrupt and exit anytime with Ctrl+C

## 🌍 Language Support

The app automatically detects the language from your first input:
- 🇬🇧 English
- 🇪🇸 Spanish
- 🇧🇬 Bulgarian
- 🇨🇦 Catalan (if supported by ElevenLabs)

The entire story will continue in the detected language.

## 🛡️ Safety Features

Fable is designed with children's safety in mind:
- ✅ Positive themes: kindness, courage, friendship, honesty
- ✅ Age-appropriate vocabulary (ages 4-10)
- ✅ No violence, weapons, or scary content
- ✅ No adult themes
- ✅ Gentle, encouraging tone
- ✅ Content filtering after generation

## 🏗️ Technical Architecture

- **STT**: ElevenLabs Speech-to-Text (Scribe v1)
- **LLM**: OpenRouter (GPT-4o-mini)
- **TTS**: ElevenLabs Text-to-Speech (Multilingual v2)
- **Audio**: sounddevice + soundfile

## 🐛 Troubleshooting

### "No module named 'sounddevice'"
```bash
pip install -r requirements.txt
```

### "Microphone not working"
- Check System Preferences → Security & Privacy → Microphone
- Restart Terminal after granting permissions

### "API key error"
- Make sure `.env` file exists in the project folder
- Verify API keys are correct (no extra spaces)
- Check that your API keys are active on respective platforms

### "Audio quality issues"
- Ensure you're in a quiet environment
- Speak clearly, not too far from the microphone
- Check your system's default microphone settings

## 📝 Project Structure

```
fairytales/
├── main.py              # Entry point and main loop
├── audio_handler.py     # Recording and playback
├── story_engine.py      # LLM logic and state management
├── services.py          # API integrations
├── prompts.py          # System prompts and guardrails
├── requirements.txt     # Python dependencies
├── .env                # Your API keys (create this)
├── .env.example        # Template
└── README.md           # This file
```

## 🤝 Contributing

This is a simple prototype designed for educational purposes. Feel free to extend it with:
- More complex state machines
- Story persistence
- Multiple character voices
- Visual elements
- Parent dashboard

## 📄 License

This project is provided as-is for educational purposes.

## 🙏 Credits

- **ElevenLabs** for STT and TTS
- **OpenRouter** for LLM access
- Built with ❤️ for curious young minds

