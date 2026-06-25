# backend/tests/test_sentiment.py
# Unit tests for Tier 1 (DistilBERT) and Tier 2 (Gemini) sentiment services.

import sys
import os
from unittest.mock import MagicMock, patch

# Add parent directory to path so python can find the `app` package
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.sentiment_service import SentimentService
from app.services.gemini_service import gemini_service

def test_sentiment_service_mapping():
    """
    Tests that SentimentService correctly analyzes text (using mock pipeline models)
    and maps scores to the expected DB schema fields.
    """
    service = SentimentService()
    
    # Mock pipelines
    mock_sent_pipeline = MagicMock(return_value=[{"label": "POSITIVE", "score": 0.92}])
    
    # Emotion pipeline returns scores for all classes
    mock_emo_pipeline = MagicMock(return_value=[[
        {"label": "joy", "score": 0.80},
        {"label": "love", "score": 0.10},
        {"label": "anger", "score": 0.05},
        {"label": "sadness", "score": 0.02},
        {"label": "fear", "score": 0.02},
        {"label": "surprise", "score": 0.01}
    ]])

    service.sentiment_pipeline = mock_sent_pipeline
    service.emotion_pipeline = mock_emo_pipeline
    service.is_loaded = True

    # Run analysis
    result = service.analyze_text("This project is fantastic and I love it!")

    # Verify scores and structure
    assert result["primary_sentiment"] == "positive"
    assert result["dominant_emotion"] == "Joy"
    assert result["positive_score"] > 0.5
    assert result["frustration_score"] == 0.04 # sadness (0.02) + fear (0.02)
    assert result["anger_score"] == 0.05
    assert result["satisfaction_score"] == 0.90 # joy (0.80) + love (0.10)
    assert "processing_latency_ms" in result

def test_gemini_service_fallback():
    """
    Tests the GeminiService fallback modes when no API key is present.
    Verifies that the heuristic mock analyzer correctly tags topics based on text keywords.
    """
    # Force configure to run in mock mode
    gemini_service.is_configured = False
    
    # Test billing keywords mapping
    aspects, raw = gemini_service.analyze_aspects("The payment gateway failed.")
    assert len(aspects) == 1
    assert aspects[0]["aspect_topic"] == "Billing & Payments"
    assert aspects[0]["aspect_sentiment"] == "Negative"
    
    # Test performance keywords mapping
    aspects, raw = gemini_service.analyze_aspects("Your server is extremely slow today.")
    assert len(aspects) == 1
    assert aspects[0]["aspect_topic"] == "App Performance"
    assert aspects[0]["aspect_sentiment"] == "Negative"
