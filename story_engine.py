"""
Story Engine
Manages story state, conversation flow, and content validation
"""

from enum import Enum
from typing import List, Dict, Optional
from services import LLMService, ServiceError
from prompts import (
    get_system_prompt,
    contains_forbidden_content,
    get_initial_prompt,
    get_continuation_prompt,
    SAFETY_REDIRECT
)


class StoryState(Enum):
    """Story state machine states"""
    START = "start"              # Initial state, waiting for theme
    INTRO = "intro"              # Generated introduction
    CHOICE = "choice"            # Waiting for child's choice
    CONTINUATION = "continuation"  # Story continues
    ENDING = "ending"            # Story concludes
    COMPLETE = "complete"        # Story finished


class StoryEngine:
    """
    Manages story generation, state, and safety validation.
    """
    
    def __init__(self, llm_service: LLMService):
        """
        Initialize story engine.
        
        Args:
            llm_service: LLM service for text generation
        """
        self.llm = llm_service
        self.state = StoryState.START
        self.language_code = "eng"  # Default to English
        self.conversation_history: List[Dict[str, str]] = []
        self.story_sections: List[str] = []
        self.regeneration_attempts = 0
        self.max_regenerations = 3
        self.section_count = 0
        self.max_sections = 6  # Keep stories reasonably short
    
    def set_language(self, language_code: str):
        """
        Set the language for the story.
        
        Args:
            language_code: Language code (eng, spa, bul, cat)
        """
        self.language_code = language_code
        print(f"🌍 Language set to: {language_code}")
    
    def reset(self):
        """Reset the story engine to initial state"""
        self.state = StoryState.START
        self.conversation_history = []
        self.story_sections = []
        self.regeneration_attempts = 0
        self.section_count = 0
        print("🔄 Story engine reset")
    
    def _validate_content(self, text: str) -> bool:
        """
        Validate that generated content is safe.
        
        Args:
            text: Text to validate
        
        Returns:
            True if safe, False if contains forbidden content
        """
        if contains_forbidden_content(text):
            print("⚠️  Generated content failed safety check")
            return False
        return True
    
    def _generate_with_safety(self, user_message: str, use_history: bool = False) -> Optional[str]:
        """
        Generate text with safety validation and auto-regeneration.
        
        Args:
            user_message: User's message
            use_history: Whether to use conversation history
        
        Returns:
            Generated text, or None if all attempts fail
        """
        system_prompt = get_system_prompt(self.language_code)
        
        for attempt in range(self.max_regenerations):
            try:
                if use_history:
                    # Add new user message to history
                    temp_history = self.conversation_history + [
                        {"role": "user", "content": user_message}
                    ]
                    response = self.llm.generate_with_history(
                        system_prompt=system_prompt,
                        messages=temp_history
                    )
                else:
                    response = self.llm.generate(
                        system_prompt=system_prompt,
                        user_message=user_message
                    )
                
                # Validate safety
                if self._validate_content(response):
                    return response
                
                # If unsafe, try again
                print(f"🔄 Regenerating (attempt {attempt + 1}/{self.max_regenerations})...")
                
            except ServiceError as e:
                print(f"❌ Generation error: {e}")
                return None
        
        # All attempts failed
        print("❌ Could not generate safe content after multiple attempts")
        return SAFETY_REDIRECT
    
    def start_story(self, child_input: str) -> Optional[str]:
        """
        Start a new story based on child's input.
        
        Args:
            child_input: What the child wants in their story
        
        Returns:
            Story introduction, or None if generation fails
        """
        if self.state != StoryState.START:
            print("⚠️  Story already in progress. Call reset() to start new story.")
            return None
        
        # Check if input is safe
        if contains_forbidden_content(child_input):
            return SAFETY_REDIRECT
        
        # Generate intro
        prompt = get_initial_prompt(child_input)
        response = self._generate_with_safety(prompt)
        
        if response:
            self.state = StoryState.INTRO
            self.section_count = 1
            self.story_sections.append(response)
            self.conversation_history.append({"role": "user", "content": prompt})
            self.conversation_history.append({"role": "assistant", "content": response})
            print(f"✅ Story started (section {self.section_count})")
        
        return response
    
    def continue_story(self, child_response: str) -> Optional[str]:
        """
        Continue the story based on child's response.
        
        Args:
            child_response: Child's choice or response
        
        Returns:
            Next story section, or None if generation fails
        """
        if self.state == StoryState.START:
            return self.start_story(child_response)
        
        if self.state == StoryState.COMPLETE:
            print("📖 Story already complete. Call reset() for a new story.")
            return None
        
        # Check if input is safe
        if contains_forbidden_content(child_response):
            return SAFETY_REDIRECT
        
        # Check if we should end the story
        if self.section_count >= self.max_sections:
            print("📖 Wrapping up the story...")
            prompt = get_continuation_prompt(
                child_response, 
                "\n\n".join(self.story_sections[-2:])  # Last 2 sections for context
            ) + "\n\nThis should be the FINAL section. Bring the story to a happy ending with a clear moral lesson."
            self.state = StoryState.ENDING
        else:
            # Continue normally
            story_so_far = "\n\n".join(self.story_sections[-2:])  # Last 2 sections
            prompt = get_continuation_prompt(child_response, story_so_far)
        
        response = self._generate_with_safety(prompt, use_history=True)
        
        if response:
            self.section_count += 1
            self.story_sections.append(response)
            self.conversation_history.append({"role": "user", "content": child_response})
            self.conversation_history.append({"role": "assistant", "content": response})
            
            # Update state
            if self.state == StoryState.ENDING:
                self.state = StoryState.COMPLETE
                print(f"✅ Story complete! ({self.section_count} sections)")
            else:
                self.state = StoryState.CONTINUATION
                print(f"✅ Story continues (section {self.section_count})")
        
        return response
    
    def is_complete(self) -> bool:
        """Check if story is complete"""
        return self.state == StoryState.COMPLETE
    
    def get_full_story(self) -> str:
        """
        Get the complete story text.
        
        Returns:
            Full story as formatted string
        """
        if not self.story_sections:
            return "No story yet!"
        
        return "\n\n---\n\n".join(self.story_sections)
    
    def get_state_description(self) -> str:
        """
        Get human-readable description of current state.
        
        Returns:
            State description
        """
        descriptions = {
            StoryState.START: "Ready to begin a new story",
            StoryState.INTRO: "Story introduction complete",
            StoryState.CHOICE: "Waiting for child's choice",
            StoryState.CONTINUATION: "Story in progress",
            StoryState.ENDING: "Wrapping up the story",
            StoryState.COMPLETE: "Story finished",
        }
        return descriptions.get(self.state, "Unknown state")


def create_story_engine(llm_service: LLMService) -> StoryEngine:
    """
    Factory function to create a story engine.
    
    Args:
        llm_service: LLM service instance
    
    Returns:
        Initialized StoryEngine
    """
    return StoryEngine(llm_service)


if __name__ == "__main__":
    """Test story engine (requires .env and services)"""
    import os
    from dotenv import load_dotenv
    from services import initialize_services
    
    load_dotenv()
    
    print("🧪 Testing Story Engine")
    print("=" * 50)
    
    try:
        # Initialize services
        _, _, llm = initialize_services(
            os.getenv("ELEVENLABS_API_KEY"),
            os.getenv("OPENROUTER_API_KEY")
        )
        
        # Create engine
        engine = create_story_engine(llm)
        
        # Test story generation
        print("\n📖 Starting test story...")
        intro = engine.start_story("Tell me about a friendly dragon who learns to share")
        
        if intro:
            print("\n--- STORY INTRO ---")
            print(intro)
            print("\n--- END ---")
            print(f"\nState: {engine.get_state_description()}")
            print(f"Sections: {engine.section_count}")
            print("\n✅ Story engine working!")
        else:
            print("\n❌ Story generation failed")
        
    except Exception as e:
        print(f"\n❌ Story engine test failed: {e}")

