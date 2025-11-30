from textblob import TextBlob
import random

class EmotionAgent:
    """
    The EmotionAgent uses Natural Language Processing (NLP) to detect the 
    emotional tone of the user's input.
    
    Role in Architecture:
    - Acts as the 'Heart' of ISLA.
    - Analyzes user text for frustration or confidence.
    - Allows the Orchestrator to adjust the tone of the response.
    """

    def __init__(self):
        # Pre-defined responses to make the AI feel more human and empathetic.
        # We randomize these so the bot doesn't sound robotic.
        self.positive_responses = [
            "You're doing great! 🌟", 
            "Love the enthusiasm!", 
            "Keep up the momentum! 🚀"
        ]
        
        self.negative_responses = [
            "Don't worry, learning takes time. 🛡️", 
            "It's okay to be confused. Let's break it down.", 
            "Take a deep breath. You got this. 💙"
        ]
        
        self.neutral_responses = [
            "Understood.", 
            "Proceeding.", 
            "Got it."
        ]

    def analyze_sentiment(self, text):
        """
        Analyzes the text using TextBlob to determine polarity.
        
        Args:
            text (str): The user's input message.
            
        Returns:
            dict: Contains the raw score, mood category (positive/negative/neutral), 
                  and a supportive message.
        """
        # TextBlob is used here for lightweight, fast sentiment analysis 
        # without requiring heavy ML models to load.
        blob = TextBlob(text)
        
        # Polarity is a float within the range [-1.0, 1.0].
        # -1.0 is very negative, 1.0 is very positive.
        polarity = blob.sentiment.polarity

        # Default state is neutral
        response_type = "neutral"
        reply = random.choice(self.neutral_responses)

        # LOGIC EXPLANATION:
        # We use a threshold of +/- 0.3 rather than 0.0.
        # This creates a "buffer zone" for neutral text so the AI doesn't 
        # overreact to slightly positive/negative phrasing.
        if polarity > 0.3:
            response_type = "positive"
            reply = random.choice(self.positive_responses)
        elif polarity < -0.3:
            response_type = "negative"
            reply = random.choice(self.negative_responses)

        return {
            "score": polarity,
            "mood": response_type,
            "support_message": reply
        }