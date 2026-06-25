# backend/app/services/sentiment_service.py
# Service running local Tier 1 DistilBERT models for sentiment and emotion detection.

import time
import logging
from transformers import pipeline

logger = logging.getLogger("sentiment_system.sentiment")

class SentimentService:
    """
    Tier 1 AI Sentiment Pipeline using HuggingFace Transformers.
    Runs local DistilBERT models for ultra-low latency inference (~60ms).
    """
    def __init__(self):
        self.sentiment_pipeline = None
        self.emotion_pipeline = None
        self.is_loaded = False

    def load_models(self):
        """
        Loads the pre-trained DistilBERT models into memory.
        This downloads the models (~260MB total) on the first run.
        """
        if self.is_loaded:
            return

        logger.info("Loading Tier 1 local DistilBERT models into memory...")
        try:
            # 1. Load sentiment classifier model (Positive / Negative)
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model="distilbert-base-uncased-finetuned-sst-2-english",
                device=-1  # Force CPU usage (portable for all student PCs)
            )
            
            # 2. Load emotion classifier model (anger, joy, sadness, fear, surprise, love)
            self.emotion_pipeline = pipeline(
                "text-classification",
                model="bhadresh-savani/distilbert-base-uncased-emotion",
                top_k=None,  # Return scores for all 6 emotions
                device=-1
            )
            self.is_loaded = True
            logger.info("Tier 1 DistilBERT models loaded successfully!")
        except Exception as e:
            logger.error(f"Failed to load DistilBERT models: {e}")
            raise e

    def analyze_text(self, text: str) -> dict:
        """
        Runs DistilBERT inference on the input text to classify sentiment and emotions.
        Measures processing latency and maps model outputs to our DB Schema.
        """
        if not self.is_loaded:
            self.load_models()

        # Start timer to measure performance latency
        start_time = time.perf_counter()

        try:
            # 1. Run Sentiment Classification
            sentiment_output = self.sentiment_pipeline(text)[0]
            label = sentiment_output["label"].lower()  # "positive" or "negative"
            score = sentiment_output["score"]

            # Map to positive/negative/neutral scores
            if label == "positive":
                positive_score = score
                negative_score = 1.0 - score
            else:
                negative_score = score
                positive_score = 1.0 - score
            
            # Simple threshold for neutral (if positive and negative scores are close)
            neutral_score = 0.1  # Default baseline neutral score
            total = positive_score + negative_score + neutral_score
            positive_score /= total
            negative_score /= total
            neutral_score /= total

            primary_sentiment = "neutral"
            if positive_score > 0.45:
                primary_sentiment = "positive"
            elif negative_score > 0.45:
                primary_sentiment = "negative"

            # 2. Run Emotion Classification
            emotion_output = self.emotion_pipeline(text)[0]
            
            # Convert emotion scores into a convenient dictionary
            emotion_dict = {item["label"]: item["score"] for item in emotion_output}
            
            # Extract scores (safe fallback to 0.0 if not present)
            joy_score = emotion_dict.get("joy", 0.0)
            love_score = emotion_dict.get("love", 0.0)
            anger_score = emotion_dict.get("anger", 0.0)
            sadness_score = emotion_dict.get("sadness", 0.0)
            fear_score = emotion_dict.get("fear", 0.0)
            surprise_score = emotion_dict.get("surprise", 0.0)

            # Determine dominant emotion (the emotion with the highest score)
            dominant_emotion = max(emotion_dict, key=emotion_dict.get)
            # Capitalize dominant emotion for presentation (e.g. "Anger", "Joy")
            dominant_emotion_formatted = dominant_emotion.capitalize()

            # Map raw emotions to our specific database schema fields
            # Satisfaction: joy + love combined
            satisfaction_score = min(joy_score + love_score, 1.0)
            # Frustration: sadness + fear combined
            frustration_score = min(sadness_score + fear_score, 1.0)
            # Anger matches anger_score directly
            db_anger_score = anger_score

        except Exception as e:
            logger.error(f"Error during DistilBERT inference: {e}")
            # Fallback values if the model fails
            primary_sentiment = "neutral"
            dominant_emotion_formatted = "Neutral"
            positive_score = 0.33
            negative_score = 0.33
            neutral_score = 0.34
            frustration_score = 0.0
            db_anger_score = 0.0
            satisfaction_score = 0.0

        # Calculate latency in milliseconds
        end_time = time.perf_counter()
        latency_ms = (end_time - start_time) * 1000.0

        return {
            "primary_sentiment": primary_sentiment,
            "dominant_emotion": dominant_emotion_formatted,
            "positive_score": round(positive_score, 4),
            "negative_score": round(negative_score, 4),
            "neutral_score": round(neutral_score, 4),
            "frustration_score": round(frustration_score, 4),
            "anger_score": round(db_anger_score, 4),
            "satisfaction_score": round(satisfaction_score, 4),
            "processing_latency_ms": round(latency_ms, 2)
        }

# Create a singleton service instance
sentiment_service = SentimentService()
