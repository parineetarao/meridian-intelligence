"""
XLM-RoBERTa sentiment pipeline.
Loaded once at startup via main.py lifespan handler.
Handles 100 languages from a single model checkpoint.
"""


def load_sentiment_model():
    """
    Loads XLM-RoBERTa fine-tuned for sentiment analysis.
    cardiffnlp/twitter-xlm-roberta-base-sentiment checkpoint —
    trained on multilingual Twitter data, works well for news sentiment.
    Returns a HuggingFace pipeline object.
    """
    from transformers import pipeline

    print("[SentimentPipeline] Loading XLM-RoBERTa...")
    sentiment_pipeline = pipeline(
        task="sentiment-analysis",
        model="cardiffnlp/twitter-xlm-roberta-base-sentiment",
        top_k=None,
        truncation=True,
        max_length=512,
    )
    print("[SentimentPipeline] Model ready.")
    return sentiment_pipeline


def run_sentiment(pipeline_obj, texts: list[str]) -> list[dict]:
    """
    Runs sentiment analysis on a batch of texts.
    Returns list of label score dicts for each text.
    """
    if not texts:
        return []

    batch_size = 16
    all_results = []

    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        try:
            results = pipeline_obj(batch)
            all_results.extend(results)
        except Exception:
            for _ in batch:
                all_results.append([
                    {"label": "positive", "score": 0.33},
                    {"label": "neutral",  "score": 0.34},
                    {"label": "negative", "score": 0.33},
                ])

    return all_results


def scores_to_float(label_scores: list[dict]) -> float:
    """
    Converts XLM-RoBERTa label scores to a single float -1 to +1.
    Labels are lowercase: positive, neutral, negative.
    Result: positive_score - negative_score
    """
    score_map = {item["label"].lower(): item["score"] for item in label_scores}
    positive = score_map.get("positive", 0.0)
    negative = score_map.get("negative", 0.0)
    return round(positive - negative, 4)