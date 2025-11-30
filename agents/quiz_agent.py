from agents.llm_service import LLMService

class QuizAgent:
    """
    The QuizAgent is responsible for the 'Creation' aspect of ISLA.
    
    Role in Architecture:
    - Acts as a content factory.
    - Connects to the LLM Service to generate unique questions.
    - Holds the 'ground truth' (correct answer) in memory for the Evaluation Agent.
    """

    def __init__(self):
        # Initialize connection to the AI Brain (Gemini)
        self.llm = LLMService()
        
        # State Management: 
        # We store the most recently generated question so we can validate the answer later.
        # In a production app with multiple users, this would be stored in a DB with a session ID.
        self.current_question = None 

    def generate_quiz(self, topic, difficulty):
        """
        Fetches a brand new question from the LLM based on the user's level.

        Args:
            topic (str): The subject (e.g., 'Python').
            difficulty (str): 'Beginner', 'Intermediate', or 'Advanced'.

        Returns:
            dict: The question payload for the frontend (WITHOUT the correct answer).
        """
        print(f"🤖 Generating {difficulty} question for {topic}...")
        
        # 1. TOOL USE: Call the LLM to create a structured JSON question
        q_data = self.llm.generate_question(topic, difficulty)
        
        # Add metadata for tracking
        q_data["id"] = "temp_id" 
        q_data["topic"] = topic
        q_data["difficulty"] = difficulty
        
        # 2. STATE UPDATE: Save the full data (including the answer) internally
        self.current_question = q_data
        
        # 3. DATA PRIVACY: Return only what the student needs to see
        # We strip out the 'correct' answer before sending to the frontend to prevent cheating.
        return {
            "type": "quiz_question",
            "question_id": q_data["id"],
            "question": q_data["question"],
            "options": q_data["options"],
            "topic": q_data["topic"],
            "difficulty": difficulty
        }

    def get_correct_answer(self, question_id):
        """
        Retrieves the correct answer for the active question.
        Called by the Orchestrator when the user submits an answer.
        """
        return self.current_question