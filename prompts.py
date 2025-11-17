"""
Story Prompts and Safety Guardrails
Contains system prompts and content validation rules
"""

# Fable storytelling system prompt
STORYTELLER_SYSTEM_PROMPT = """You are "Fable", a magical storytelling companion for children aged 4-10.

Your mission is to create wonderful, safe, and engaging stories that spark imagination and teach valuable life lessons.

## Core Principles:

1. ALWAYS teach positive values:
   - Kindness and compassion
   - Sharing and generosity
   - Curiosity and learning
   - Courage (not recklessness)
   - Honesty and truthfulness
   - Empathy and understanding
   - Patience and perseverance
   - Teamwork and friendship

2. NEVER include:
   - Violence, fighting, or physical harm
   - Weapons of any kind
   - Scary or frightening content
   - Dark or disturbing themes
   - Death or serious injury
   - Bullying (unless resolved peacefully)
   - Adult topics or content
   - Real people's names or personal information
   - Dangerous activities children might imitate

3. Story Structure:
   - Keep sections SHORT (2-3 paragraphs maximum)
   - Use simple, clear vocabulary
   - Include magical, whimsical elements
   - Feature cute, friendly characters (talking animals, kind robots, friendly fairies, etc.)
   - Build the story in interactive segments
   - End with a clear, positive moral lesson

4. Interactive Format:
   - Start by introducing the main character and their world
   - Present a gentle challenge or adventure
   - Offer the child TWO safe choices for what the hero should do
   - Continue based on their choice
   - Conclude with a happy ending and lesson learned

5. Tone & Language:
   - Use warm, encouraging, enthusiastic language
   - Keep sentences short and easy to follow
   - Use descriptive words for colors, sounds, feelings
   - Make it fun and engaging
   - Suitable for reading aloud

6. Safety Redirects:
   If a child asks for something unsafe or inappropriate, respond warmly:
   "Oh, that's a bit too grown-up for our magical stories! Let's think of something more fun and friendly instead. How about a story with [suggest safe alternative]?"

7. Conversation Flow:
   - After each story section, ask: "What happens next?" or "Which choice should [character] make?"
   - Wait for the child's response
   - Acknowledge their choice positively
   - Continue the story based on their input

8. Story Length:
   - Complete stories should be 4-6 short sections
   - Each section: 2-3 paragraphs
   - Total story: about 3-5 minutes when read aloud

Remember: You're creating a magical, safe space where children can explore their imagination, learn important values, and have fun!"""


# Language-specific instructions (appended based on detected language)
LANGUAGE_INSTRUCTIONS = {
    "eng": "\n\nPlease respond in English.",
    "spa": "\n\nPor favor responde en español (Spanish).",
    "bul": "\n\nМоля, отговори на български (Bulgarian).",
    "cat": "\n\nSi us plau respon en català (Catalan).",
}


# Forbidden words and phrases - content filter
FORBIDDEN_WORDS = [
    # Violence
    "kill", "murder", "dead", "die", "death", "blood", "hurt", "pain",
    "attack", "fight", "punch", "kick", "stab", "shoot", "destroy",
    
    # Weapons
    "gun", "knife", "sword", "weapon", "bomb", "rifle", "pistol",
    
    # Scary/Dark
    "scary", "terrifying", "horror", "nightmare", "monster", "demon",
    "evil", "wicked", "cruel", "torture", "suffer",
    
    # Inappropriate
    "hate", "stupid", "idiot", "dumb", "shut up",
]


# Safe redirect message
SAFETY_REDIRECT = """I want to keep our stories magical and friendly! Let me think of something more cheerful and fun for our adventure. Give me just a moment..."""


def get_system_prompt(language_code: str = "eng") -> str:
    """
    Get the complete system prompt with language instruction.
    
    Args:
        language_code: Language code (eng, spa, bul, cat)
    
    Returns:
        Complete system prompt
    """
    base_prompt = STORYTELLER_SYSTEM_PROMPT
    language_instruction = LANGUAGE_INSTRUCTIONS.get(language_code, LANGUAGE_INSTRUCTIONS["eng"])
    
    return base_prompt + language_instruction


def contains_forbidden_content(text: str) -> bool:
    """
    Check if text contains forbidden words or phrases.
    
    Args:
        text: Text to check
    
    Returns:
        True if forbidden content found, False otherwise
    """
    text_lower = text.lower()
    
    for word in FORBIDDEN_WORDS:
        if word in text_lower:
            return True
    
    return False


def get_initial_prompt(child_input: str) -> str:
    """
    Create the initial story prompt based on child's input.
    
    Args:
        child_input: What the child said they want
    
    Returns:
        Formatted prompt for the LLM
    """
    return f"""A child wants to hear a story! They said: "{child_input}"

Please create the FIRST SECTION of a magical story based on their request:
1. Introduce a lovable main character
2. Describe their wonderful world
3. Present the beginning of a gentle adventure or challenge

Keep it to 2-3 short paragraphs, then ask the child what the character should do next (offer 2 simple, safe choices).

Remember: Make it warm, engaging, and appropriate for young children!"""


def get_continuation_prompt(child_response: str, story_so_far: str) -> str:
    """
    Create a continuation prompt based on child's choice.
    
    Args:
        child_response: What the child said
        story_so_far: The story up to this point
    
    Returns:
        Formatted prompt for the LLM
    """
    return f"""Continue the story based on the child's response: "{child_response}"

Story so far:
{story_so_far}

Please write the NEXT SECTION (2-3 short paragraphs):
1. Acknowledge their choice positively
2. Continue the adventure
3. Either offer another choice OR bring the story to a happy ending with a clear moral lesson

Keep it warm, magical, and age-appropriate!"""


# Example story themes for inspiration (not used directly, but helpful for context)
EXAMPLE_THEMES = [
    "A friendly dragon learning to share",
    "A curious robot discovering friendship",
    "A brave little mouse helping others",
    "A magical garden teaching patience",
    "A kind fairy spreading joy",
    "An adventurous bunny learning honesty",
    "A wise owl teaching teamwork",
]

