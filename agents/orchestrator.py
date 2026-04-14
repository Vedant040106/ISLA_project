from agents.quiz_agent import QuizAgent
from agents.evaluation_agent import EvaluationAgent
from agents.emotion_agent import EmotionAgent
from agents.recommendation_agent import RecommendationAgent
from agents.flashcard_agent import FlashcardAgent
from agents.llm_service import LLMService
from database import update_user_xp, log_quiz_attempt

class Orchestrator:
    """
    The Orchestrator is the central 'Brain' of the Multi-Agent System.
    
    Role in Architecture:
    - Receives all user inputs from the API.
    - Routes requests to the appropriate specialized agent (Quiz, Flashcard, etc.).
    - Manages session state (Current Topic, Difficulty, Streak).
    - Aggregates results and formats the final response for the UI.
    """

    def __init__(self):
        print("🧠 AI Orchestrator Fully Loaded")
        
        # Initialize the specialized Agent Squad
        self.quiz_agent = QuizAgent()
        self.evaluation_agent = EvaluationAgent()
        self.emotion_agent = EmotionAgent()
        self.recommendation_agent = RecommendationAgent()
        self.flashcard_agent = FlashcardAgent()
        self.llm_service = LLMService()
        
        # Session State Management
        # In a production app, this would be stored in a database (e.g., Redis) per user_id.
        # For this prototype, we store it in memory for the active session.
        self.current_topic = "Python"
        self.current_difficulty = "Beginner"
        self.streak = 0 

    def process_message(self, message):
        """
        Main event loop for processing user interaction.
        
        Args:
            message (dict): The JSON payload from the frontend containing 'message' text and 'intent'.
            
        Returns:
            dict: The standardized response payload for the frontend.
        """
        user_text = message.get("message", "").lower()
        intent = message.get("intent", "chat")
        user_id = 1 # Hardcoded for prototype simplicity
        
        # Initialize the response skeleton
        response = {"from": "Orchestrator", "status": "success", "payload": {}}

        # --- STEP 1: EMOTION ANALYSIS (ALWAYS RUNS) ---
        # We analyze sentiment first so the UI can update the 'Mood Tracker' 
        # regardless of what task the user is doing.
        emotion_data = self.emotion_agent.analyze_sentiment(user_text)
        
        # Attach real-time state data for the Sidebar UI
        response["payload"]["current_mood"] = emotion_data["mood"]
        response["payload"]["current_topic"] = self.current_topic

        # --- STEP 2: INTENT ROUTING ---

        # ROUTE A: Topic Selection
        if intent == "set_topic":
            self.current_topic = message.get("topic")
            self.streak = 0 # Reset streak on topic switch
            self.current_difficulty = "Beginner" # Reset difficulty
            
            response["payload"]["type"] = "chat"
            response["payload"]["text"] = f"Topic set to **{self.current_topic}**. Starting at Beginner level."
            return response

        # ROUTE B: Flashcard Generation
        if "flashcard" in user_text:
            # Delegate to Flashcard Agent
            fc_data = self.flashcard_agent.create_cards(self.current_topic)
            response["payload"].update(fc_data)
            response["payload"]["message"] = f"Here are 3 flashcards for **{self.current_topic}**."
            return response

        # ROUTE C: Start a New Quiz
        if intent == "start_quiz" or "quiz" in user_text:
            # Delegate to Quiz Agent using current difficulty state
            quiz_data = self.quiz_agent.generate_quiz(self.current_topic, self.current_difficulty)
            response["payload"].update(quiz_data)
        
        # ROUTE D: Submit Answer & Evaluation
        elif intent == "submit_answer":
            user_answer = message.get("answer")
            correct_data = self.quiz_agent.get_correct_answer(None)
            
            # Delegate grading to Evaluation Agent
            result = self.evaluation_agent.evaluate(user_answer, correct_data, self.llm_service)
            
            # PERSISTENCE: Log detailed attempt to SQLite for Analytics
            log_quiz_attempt(
                user_id=user_id,
                topic=self.current_topic,
                question=correct_data.get('question', 'Unknown'),
                user_ans=user_answer,
                correct_ans=correct_data.get('correct', 'Unknown'),
                is_correct=result['correct'],
                score=result['score']
            )
            
            if result['correct']:
                # Gamification: Award XP
                update_user_xp(user_id, result['xp'])
                self.streak += 1
                
                # ADAPTIVE LOGIC: Increase difficulty after 2 consecutive wins
                if self.streak >= 2 and self.current_difficulty == "Beginner":
                    self.current_difficulty = "Intermediate"
                    result['message'] += " 🚀 Level Up! Moving to Intermediate."
                    self.streak = 0
                elif self.streak >= 2 and self.current_difficulty == "Intermediate":
                    self.current_difficulty = "Advanced"
                    result['message'] += " 🔥 You're on fire! Moving to Advanced."
            else:
                # Reset streak on failure
                self.streak = 0 
                # PERSONALIZATION: Fetch targeted study resources
                rec_data = self.recommendation_agent.get_recommendations(self.current_topic, correct_data['correct'])
                result['recommendation'] = rec_data 

            response["payload"]["type"] = "quiz_result"
            response["payload"]["result"] = result

        # ROUTE E: General Chat / Tutor Mode
        else:
            # If no specific command, treat it as a conversation.
            # We ask the LLM to reply as a tutor using the current topic context.
            ai_answer = self.llm_service.get_chat_response(user_text, self.current_topic)
            
            response["payload"]["type"] = "chat"
            response["payload"]["text"] = ai_answer

        return response