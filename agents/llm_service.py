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
            print("WARNING: GEMINI_API_KEY not found in environment variables.")
        
        # Configure the Google GenAI library
        genai.configure(api_key=self.api_key)
        
        # We use 'gemini-flash-lite-latest' for the highest possible free tier rate limits.
        self.model = genai.GenerativeModel('gemini-flash-lite-latest')

    def _safe_generate(self, prompt, retries=2):
        """
        A centralized method to call the LLM model with exponential backoff.
        Fails fast to prevent frontend request timeouts.
        If the API key is completely invalid, it auto-switches to Offline Mock mode.
        """
        import time
        for attempt in range(retries):
            try:
                response = self.model.generate_content(prompt)
                return response.text
            except Exception as e:
                error_str = str(e).lower()
                if "429" in error_str or "quota" in error_str or "rate" in error_str:
                    wait_time = 5  # Just wait 5s to see if the window cleared
                    print(f"API Rate Limit. Waiting {wait_time}s to retry...")
                    time.sleep(wait_time)
                elif "400" in error_str or "invalid" in error_str or "expired" in error_str:
                    print("Auto-Activating Offline Mock Mode (API Key Invalid).")
                    return self._get_offline_mock(prompt)
                else:
                    raise e
        
        print("Exhausted retries. Returning fallback.")
        return self._get_offline_mock(prompt)

    def _get_offline_mock(self, prompt):
        """
        Provides incredibly robust local offline fallback responses so the application 
        can be tested and used even when the Google Cloud APIs are completely broken.
        """
        import json
        prompt_lower = prompt.lower()
        
        # 1. Question Mock
        if "open-ended" in prompt_lower and "question" in prompt_lower:
            return json.dumps({
                "question": "What is the primary difference between a List and a Tuple in Python?",
                "correct": "Tuples are immutable, lists are mutable.",
                "explanation": "Once a tuple is created, its elements cannot be changed, whereas lists can be modified."
            })
            
        # 2. Grading Mock
        if "grade" in prompt_lower or "is_correct" in prompt_lower:
            # Simple realistic grading feedback
            return json.dumps({
                "is_correct": True,
                "feedback": "Great job! You clearly understand the core concept."
            })
            
        # 3. Flashcard Mock
        if "flashcard" in prompt_lower:
            return json.dumps([
                {"front": "Polymorphism", "back": "The ability of different objects to respond to the same method call in their own way."},
                {"front": "Encapsulation", "back": "Bundling data and methods that work on that data within one unit, like a class."},
                {"front": "REST API", "back": "Representational State Transfer; an architectural style for using HTTP to communicate."}
            ])
            
        # 4. Mock Exam Batch
        if "exam" in prompt_lower and "multiple-choice" in prompt_lower:
            import re
            topic = "Computer Science"
            match = re.search(r"about '(.+?)'", prompt)
            if match:
                topic = match.group(1)
                
            return json.dumps([
                {
                    "id": 1,
                    "question": f"Which of the following is considered a core advanced concept when working with {topic}?",
                    "options": ["Encapsulation", "Garbage Collection", "Dynamic Memory", "All of the above"],
                    "correct": "All of the above"
                },
                {
                    "id": 2,
                    "question": f"What is the most common industry-standard method to handle runtime errors in {topic} environments?",
                    "options": ["Try-Catch/Except Blocks", "Ignoring them", "Hardcoding fallbacks", "Rebooting the server"],
                    "correct": "Try-Catch/Except Blocks"
                },
                {
                    "id": 3,
                    "question": f"When heavily optimizing performance in {topic}, which technique is typically applied first?",
                    "options": ["Data Caching & Memoization", "Adding more server RAM", "Removing all code comments", "Increasing the clock speed"],
                    "correct": "Data Caching & Memoization"
                },
                {
                    "id": 4,
                    "question": f"Which architectural pattern is famously best suited for structuring complex {topic} applications?",
                    "options": ["MVC/MVT Pattern", "God Object Anti-Pattern", "Spaghetti Routing", "Strict Monolith"],
                    "correct": "MVC/MVT Pattern"
                },
                {
                    "id": 5,
                    "question": f"What is the modern standard way to define external application dependencies for a {topic} project?",
                    "options": ["Using a Package Manager (e.g. pip, npm)", "Downloading raw ZIP files", "Writing dependencies from scratch", "Copy-pasting source code"],
                    "correct": "Using a Package Manager (e.g. pip, npm)"
                }
            ])
            
        # 5. Chat Mock
        return "That's a great question! Computer Science is all about breaking down large problems into logical, manageable components. Keep up the great studying!"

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
        # We explicitly instruct the model to act as an "examiner" and enforce
        # a strict JSON format. 
        prompt = f"""
        Act as a strict computer science examiner.
        Generate a unique {difficulty} level open-ended, short-answer question about '{topic}'.
        
        The output MUST be raw JSON with this exact structure (no markdown, no backticks):
        {{
            "question": "The extremely clear question text here",
            "correct": "The expected precise concept or exact keyword answer.",
            "explanation": "A short explanation of the core concept."
        }}
        """
        
        try:
            # TOOL USE: Call the resilient generator
            response_text = self._safe_generate(prompt)
            
            # Clean and parse the response
            clean_json = self._clean_json(response_text)
            return json.loads(clean_json)
            
        except Exception as e:
            print(f"LLM Error: {e}")
            return {
                "question": f"LLM Connection Error. Topic: {topic}",
                "correct": "Error",
                "explanation": "Please check your API Key configuration."
            }

    def grade_typed_answer(self, question, expected_concept, user_input):
        """
        Uses the LLM to grade a student's open-ended typed answer contextually.
        """
        prompt = f"""
        You are a forgiving but accurate technical teacher.
        Question asked: "{question}"
        The core expected concept is: "{expected_concept}"
        The student typed: "{user_input}"
        
        Analyze if the student's answer captures the core requested concept. Tolerate minor typos.
        Return ONLY raw JSON:
        {{
            "is_correct": true or false,
            "feedback": "Short motivating feedback based on their specific answer"
        }}
        """
        try:
            response = self.model.generate_content(prompt)
            clean_json = self._clean_json(response.text)
            return json.loads(clean_json)
        except Exception as e:
            print(f"Grading Error: {e}")
            # Fallback for errors
            return {"is_correct": False, "feedback": "Could not connect to grading service."}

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
            response_text = self._safe_generate(prompt)
            return response_text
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
            response_text = self._safe_generate(prompt)
            clean_json = self._clean_json(response_text)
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
            response_text = self._safe_generate(prompt)
            clean_json = self._clean_json(response_text)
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
            response_text = self._safe_generate(prompt)
            clean_json = self._clean_json(response_text)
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