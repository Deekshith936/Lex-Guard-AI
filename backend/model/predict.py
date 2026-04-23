import torch
import os
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch.nn.functional as F

MODEL_PATH = "./lexguard_model/"
tokenizer = None
model = None

if os.path.exists(MODEL_PATH):
    try:
        tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
        model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)
        model.eval()
    except Exception as e:
        print(f"Warning: Model could not be loaded from {MODEL_PATH}. Exception: {e}")

id2label = {0: 'low', 1: 'medium', 2: 'high', 3: 'critical'}

def classify_clause(text: str) -> dict:
    """
    Returns:
    {
        "risk_level": "high",
        "confidence": 87.3,
        "scores": {"low": 1.2, "medium": 4.5, "high": 87.3, "critical": 7.0}
    }
    """
    if model is None or tokenizer is None:
        return {
            "risk_level": "medium",
            "confidence": 0.0,
            "scores": {"low": 0.0, "medium": 0.0, "high": 0.0, "critical": 0.0}
        }
        
    inputs = tokenizer(text, max_length=256, truncation=True, padding='max_length', return_tensors="pt")
    
    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits
        probs = F.softmax(logits, dim=-1).squeeze().tolist()
    
    scores = {}
    for i, prob in enumerate(probs):
        label = id2label.get(i, "medium")
        scores[label] = round(prob * 100, 1)
        
    max_idx = probs.index(max(probs))
    risk_level = id2label.get(max_idx, "medium")
    confidence = scores[risk_level]
    
    return {
        "risk_level": risk_level,
        "confidence": confidence,
        "scores": scores
    }
