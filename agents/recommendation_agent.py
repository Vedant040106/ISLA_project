from agents.llm_service import LLMService

class RecommendationAgent:
    def __init__(self):
        self.llm = LLMService()

    def get_recommendations(self, topic, weak_concept="basics"):
        """
        Uses LLM to find video links.
        """
        recs = self.llm.get_youtube_recommendation(topic, weak_concept)
        
        return {
            "type": "recommendation",
            "topic": topic,
            "resources": recs,
            "message": f"I noticed you struggled with '{weak_concept}'. Here are some videos to help master it:"
        }