import os
import json
import re
import google.generativeai as genai

class LLMService:
    """
    A wrapper class for the Google Gemini 2.0 Flash API.
    
    Role in Architecture:
    - Acts as the interface between the application logic and the LLM.
    - Handles prompt engineering to force JSON output for tools.
    - Manages error handling and connection issues.
    """

    def __init__(self):
        # SECURITY BEST PRACTICE:
        # Load the API Key from an environment variable to prevent leaking credentials.
        # Ensure you set 'GEMINI_API_KEY' in your local environment or deployment settings.
        self.api_key = os.getenv("GEMINI_API_KEY")
        
        if not self.api_key:
            # Fallback for local testing (only if absolutely necessary)
            # ideally, this should raise an error in production.
            print("⚠️ WARNING: GEMINI_API_KEY not found in environment variables.")
        
        # Configure the Google GenAI library
        genai.configure(api_key=self.api_key)
        
        # We use 'gemini-2.0-flash' for its low latency and high token limit,
        # which is ideal for real-time educational applications.
        self.model = genai.GenerativeModel('gemini-2.0-flash')

    def generate_question(self, topic, difficulty, previous_questions=[]):
        """
        Generates a single multiple-choice question based on topic and difficulty.

        Args:
            topic (str): The subject matter (e.g., "Python Lists").
            difficulty (str): The target difficulty (Beginner/Intermediate/Advanced).
            previous_questions (list): Optional list of IDs to avoid repetition.

        Returns:
            dict: A JSON object containing the question, options, answer, and explanation.
        """
        # PROMPT ENGINEERING:
        # We explicitly instruct the model to act as an "examiner" and enforce
        # a strict JSON format. This ensures the output can be parsed by our frontend.
        prompt = f"""
        Act as a strict computer science examiner.
        Generate a unique {difficulty} level multiple-choice question about '{topic}'.
        
        The output MUST be raw JSON with this exact structure (no markdown, no backticks):
        {{
            "question": "The question text here",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "correct": "The correct option text exactly as in options",
            "explanation": "A short explanation of why it is correct."
        }}
        """
        
        try:
            # TOOL USE: Call the model to generate content
            response = self.model.generate_content(prompt)
            
            # Clean and parse the response
            clean_json = self._clean_json(response.text)
            return json.loads(clean_json)
            
        except Exception as e:
            print(f"LLM Error: {e}")
            # ROBUSTNESS: Return a safe fallback question so the app doesn't crash
            return {
                "question": f"LLM Connection Error. Topic: {topic}",
                "options": ["Error", "Check", "Console", "Logs"],
                "correct": "Error",
                "explanation": "Please check your API Key configuration."
            }

    def get_chat_response(self, user_input, context_topic="General"):
        """
        Generates a conversational response for general queries.

        Args:
            user_input (str): The student's question.
            context_topic (str): The current study topic for context awareness.

        Returns:
            str: The raw text response from the AI.
        """
        prompt = f"""
        Act as a helpful, encouraging computer science tutor. 
        The student is asking: "{user_input}"
        The current topic context is: {context_topic}.
        
        IMPORTANT FORMATTING RULES:
        1. Keep your answer concise (under 3 sentences).
        2. If the user asks for code, wrap it in ```language ... ``` blocks.
        3. If the user asks for MATH formulas, do NOT use code blocks. Instead, wrap the formula in Double Dollar Signs like this: $$x = y^2$$ so it renders nicely.
        """
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"Chat Error: {e}")
            return "I'm having trouble connecting to my brain right now. Try again?"

    def generate_exam_batch(self, topic, count=5):
        """
        Generates a batch of questions for the 'Mock Exam' mode.

        Args:
            topic (str): The exam subject.
            count (int): Number of questions to generate (default 5).

        Returns:
            list: A list of question dictionaries.
        """
        prompt = f"""
        Create a hard exam with {count} multiple-choice questions about '{topic}'.
        
        Return ONLY raw JSON in this array format:
        [
            {{
                "id": 1,
                "question": "Question text",
                "options": ["A", "B", "C", "D"],
                "correct": "The correct option text"
            }},
            ...
        ]
        """
        try:
            response = self.model.generate_content(prompt)
            clean_json = self._clean_json(response.text)
            return json.loads(clean_json)
        except Exception as e:
            print(f"Exam Error: {e}")
            return []

    def get_youtube_recommendation(self, topic, weak_concept):
        """
        Uses the LLM to infer relevant YouTube search queries for a weak concept.
        
        Args:
            topic (str): The main subject.
            weak_concept (str): The specific sub-topic the student failed.
            
        Returns:
            list: A list of video dictionaries with titles and generated search links.
        """
        prompt = f"""
        A student studying '{topic}' failed a question about '{weak_concept}'.
        Recommend 2 specific YouTube video titles or search queries that explain this concept clearly.
        
        Return ONLY raw JSON (no markdown):
        [
            {{ "title": "Video Title 1", "link": "https://www.youtube.com/results?search_query={topic}+{weak_concept}+tutorial" }},
            {{ "title": "Video Title 2", "link": "https://www.youtube.com/results?search_query={topic}+{weak_concept}+explanation" }}
        ]
        """
        try:
            response = self.model.generate_content(prompt)
            clean_json = self._clean_json(response.text)
            return json.loads(clean_json)
        except Exception as e:
            return [{"title": "Search YouTube", "link": "https://youtube.com"}]

    def generate_flashcards(self, topic):
        """
        Generates a set of 3 flashcards for revision.

        Args:
            topic (str): The subject to study.

        Returns:
            list: A list of dictionaries containing 'front' and 'back' content.
        """
        prompt = f"""
        Create 3 educational flashcards about '{topic}'.
        
        Return ONLY raw JSON in this format (no markdown):
        [
            {{ "front": "Concept or Question", "back": "Short, clear explanation" }},
            {{ "front": "Concept or Question", "back": "Short, clear explanation" }},
            {{ "front": "Concept or Question", "back": "Short, clear explanation" }}
        ]
        """
        try:
            response = self.model.generate_content(prompt)
            clean_json = self._clean_json(response.text)
            return json.loads(clean_json)
        except Exception as e:
            print(f"Flashcard Error: {e}")
            return []

    def _clean_json(self, text):
        """
        Helper method to sanitize the LLM's response.
        Removes markdown code blocks (```json ... ```) that the model often adds.
        """
        text = re.sub(r"```json", "", text)
        text = re.sub(r"```", "", text)
        return text.strip()