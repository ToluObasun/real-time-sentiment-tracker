# backend/app/services/gemini_service.py
# Service integrating Google Gemini Flash (Tier 2 AI) for aspect-based analysis.

import json
import logging
import google.generativeai as genai
from app.core.config import settings

logger = logging.getLogger("sentiment_system.gemini")

class GeminiService:
    """
    Tier 2 AI service calling the Google Gemini Flash API.
    Runs only on distressed messages (negative score >= 0.75) to do Aspect-Based Sentiment Analysis.
    """
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.model = None
        self.is_configured = False

    def configure(self):
        """
        Configures the Gemini SDK client using the API Key.
        """
        if self.is_configured:
            return

        # Check if the API key is set to default placeholder
        if not self.api_key or "placeholder" in self.api_key.lower() or "your" in self.api_key.lower():
            logger.warning(
                "Gemini API key is not configured. Google Gemini Flash will run in mock demonstration mode."
            )
            self.is_configured = False
            return

        try:
            # Configure SDK
            genai.configure(api_key=self.api_key)
            # Initialize model
            self.model = genai.GenerativeModel("gemini-1.5-flash")
            self.is_configured = True
            logger.info("Google Gemini Flash service configured successfully.")
        except Exception as e:
            logger.error(f"Failed to configure Google Gemini SDK: {e}")
            self.is_configured = False

    def get_mock_aspects(self, text: str) -> list:
        """
        Helper returning mock aspects if Gemini API is offline or key is unconfigured.
        This provides a seamless demonstration experience.
        """
        text_lower = text.lower()
        mock_results = []
        
        # Simple keyword checks to generate realistic mock aspects
        if "payment" in text_lower or "card" in text_lower or "billing" in text_lower or "refund" in text_lower or "transaction" in text_lower:
            mock_results.append({
                "aspect_topic": "Billing & Payments",
                "aspect_sentiment": "Negative",
                "confidence_score": 0.95
            })
        if "slow" in text_lower or "lag" in text_lower or "performance" in text_lower or "load" in text_lower or "app" in text_lower:
            mock_results.append({
                "aspect_topic": "App Performance",
                "aspect_sentiment": "Negative",
                "confidence_score": 0.89
            })
        if "support" in text_lower or "agent" in text_lower or "help" in text_lower or "reply" in text_lower or "service" in text_lower:
            mock_results.append({
                "aspect_topic": "Customer Support Response",
                "aspect_sentiment": "Negative",
                "confidence_score": 0.92
            })
            
        # Default aspect if no keywords match
        if not mock_results:
            mock_results.append({
                "aspect_topic": "General Feedback",
                "aspect_sentiment": "Negative",
                "confidence_score": 0.80
            })
            
        return mock_results

    def analyze_aspects(self, text: str) -> tuple[list, str]:
        """
        Analyzes distressed support text using Gemini 1.5 Flash.
        Returns a tuple: (list of aspect dicts, raw_llm_response_text).
        """
        self.configure()

        # Fallback to mock mode if SDK is not initialized
        if not self.is_configured:
            mock_data = self.get_mock_aspects(text)
            return mock_data, json.dumps({"mode": "mock_demonstration", "aspects": mock_data})

        # Structured prompt asking Gemini to extract topics, sentiments, and confidence
        prompt = f"""
        You are an expert customer support analyst. Analyze the following customer message and extract specific aspects/topics mentioned (e.g. system performance, checkout process, customer support service, billing, pricing, features).
        For each aspect, identify:
        1. aspect_topic (the topic/feature being discussed)
        2. aspect_sentiment (whether the sentiment towards that feature is Positive, Neutral, or Negative)
        3. confidence_score (a probability float between 0.0 and 1.0 indicating your confidence in this analysis)
        
        Respond ONLY with a valid JSON array of objects representing these aspects. Do not include markdown formatting or backticks.
        
        Format Example:
        [
          {{"aspect_topic": "pricing", "aspect_sentiment": "Negative", "confidence_score": 0.92}},
          {{"aspect_topic": "app performance", "aspect_sentiment": "Negative", "confidence_score": 0.85}}
        ]
        
        Customer message to analyze:
        "{text}"
        """

        try:
            # Call the cloud API with JSON constraint config
            response = self.model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            
            raw_response = response.text.strip()
            logger.info(f"Gemini API raw response: {raw_response}")
            
            # Parse the JSON response
            aspects_list = json.loads(raw_response)
            
            # Ensure return format is a list
            if isinstance(aspects_list, list):
                return aspects_list, raw_response
            else:
                return [aspects_list], raw_response

        except Exception as e:
            logger.error(f"Error during Gemini aspect analysis: {e}")
            # Graceful fallback to mock data on network errors
            mock_data = self.get_mock_aspects(text)
            return mock_data, f"Error calling API: {str(e)}. Used mock fallback."

# Create a singleton service instance
gemini_service = GeminiService()
