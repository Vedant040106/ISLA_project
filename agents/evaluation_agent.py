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

    def evaluate(self, user_answer, correct_data):
        """
        Compares the user's answer with the correct answer.

        Args:
            user_answer (str): The text typed or selected by the student.
            correct_data (dict): The question object containing 'correct' answer and 'explanation'.

        Returns:
            dict: A result object containing boolean correctness, score, XP, and feedback.
        """
        
        # LOGIC EXPLANATION: Data Normalization
        # Students often type extra spaces or use different capitalization.
        # We .strip() whitespace and .lower() the text to ensure 'Python ' matches 'python'.
        # This prevents user frustration from simple formatting errors.
        if not user_answer:
            user_answer = ""
            
        clean_user_ans = str(user_answer).lower().strip()
        clean_correct_ans = str(correct_data['correct']).lower().strip()
        
        is_correct = clean_user_ans == clean_correct_ans
        
        if is_correct:
            return {
                "correct": True,
                "score": 10,  # Academic Score (for Analytics)
                "xp": 50,     # Gamification XP (for User Leveling)
                "message": "Correct! Great job.",
                "explanation": correct_data.get('explanation', 'Good work!')
            }
        else:
            return {
                "correct": False,
                "score": 0,
                # LOGIC EXPLANATION: Consolation XP
                # We award small XP (5) even for wrong answers to acknowledge effort.
                # This helps maintain the 'Streak' and prevents student dropout.
                "xp": 5, 
                "message": f"Not quite. The correct answer was: {correct_data['correct']}",
                "explanation": correct_data.get('explanation', 'Keep trying!')
            }