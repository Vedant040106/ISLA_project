class EvaluationAgent:
    """
    The EvaluationAgent acts as the 'Grader' or 'Judge' in the ISLA architecture.
    
    Role in Architecture:
    - Receives the user's input and the true answer (from QuizAgent).
    - Determines correctness.
    - Calculates scores and XP (Gamification).
    - Returns feedback to the user.
    """

    def __init__(self):
        # Currently stateless, but prepared for future expansions 
        # (e.g., tracking partial credit logic).
        pass

    def evaluate(self, user_answer, correct_data, llm_service=None):
        """
        Compares the user's answer with the correct answer contextually using AI.

        Args:
            user_answer (str): The text typed by the student.
            correct_data (dict): The question object containing 'correct' answer and 'explanation'.
            llm_service: Standard LLMService instance to perform the grading.

        Returns:
            dict: A result object containing boolean correctness, score, XP, and feedback.
        """
        
        if not user_answer:
            user_answer = ""
            
        print(f"👨‍🏫 AI grading student answer: {user_answer}")
        
        # Default fallback flag
        is_correct = False
        message = ""
        
        if llm_service:
            # Contextual AI Grading
            grade = llm_service.grade_typed_answer(
                question=correct_data.get('question', ''),
                expected_concept=correct_data['correct'],
                user_input=user_answer
            )
            is_correct = grade.get("is_correct", False)
            message = grade.get("feedback", "")
        else:
            # Raw string fallback if LLM breaks
            clean_user_ans = str(user_answer).lower().strip()
            clean_correct_ans = str(correct_data['correct']).lower().strip()
            is_correct = clean_user_ans == clean_correct_ans
            message = "Correct! Great job." if is_correct else f"Not quite. The expected concept was: {correct_data['correct']}"
        
        if is_correct:
            return {
                "correct": True,
                "score": 10,  # Academic Score (for Analytics)
                "xp": 50,     # Gamification XP (for User Leveling)
                "message": f"✅ {message}",
                "explanation": correct_data.get('explanation', 'Good work!')
            }
        else:
            return {
                "correct": False,
                "score": 0,
                # Gamification: Consolation XP
                "xp": 5, 
                "message": f"❌ {message}",
                "explanation": correct_data.get('explanation', 'Keep trying!')
            }