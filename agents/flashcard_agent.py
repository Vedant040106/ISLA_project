from agents.llm_service import LLMService
from database import save_flashcard

class FlashcardAgent:
    """
    The FlashcardAgent acts as a content generator tool within the ISLA architecture.
    
    Role in Architecture:
    - Receives a topic from the Orchestrator.
    - Uses the LLM (Tool Use) to generate concise study cards.
    - Persists these cards to the database for future revision (Memory).
    """

    def __init__(self):
        # Initialize the connection to the Large Language Model
        self.llm = LLMService()

    def create_cards(self, topic, user_id=1):
        """
        Generates study flashcards for a specific topic and saves them.

        Args:
            topic (str): The subject matter (e.g., "Python Lists").
            user_id (int): The user requesting the cards (default=1 for prototype).

        Returns:
            dict: A payload containing the cards to be rendered by the UI.
        """
        print(f"🃏 Generating Flashcards for {topic}...")
        
        # 1. TOOL USE: Call the LLM to generate content dynamically
        cards = self.llm.generate_flashcards(topic)
        
        # 2. ROBUSTNESS CHECK:
        # If the API fails or returns empty data, we return a fallback card
        # to prevent the frontend from crashing.
        if not cards:
            return {
                "type": "flashcards",
                "topic": topic,
                "cards": [
                    {
                        "front": "Connection Error", 
                        "back": "Could not generate cards. Please check your API Key or try again."
                    }
                ]
            }

        # 3. PERSISTENCE: 
        # Save generated cards to the SQLite database.
        # This allows the user to review them later in the 'History' tab (future feature).
        for card in cards:
            save_flashcard(user_id, topic, card['front'], card['back'])
            
        # 4. Return formatted data for the Frontend Renderer
        return {
            "type": "flashcards",
            "topic": topic,
            "cards": cards
        }