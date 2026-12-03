import joblib
import torch
import numpy as np
from transformers import AutoTokenizer, AutoModel
import re

# --- Exact same preprocessing and truncation logic as training ---
def clean_text(text):
    text = re.sub(r'http\S+|www.\S+', '', text)
    text = re.sub(r'#(\w+)', r'\1', text)
    text = re.sub(r'@\w+', '', text)
    text = text.encode('ascii', 'ignore').decode('ascii')
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()

def predict_severity(raw_text):
    # 1. Load saved artifacts
    clf = joblib.load('models/classifier.joblib')
    le = joblib.load('models/label_encoder.joblib')
    tokenizer = AutoTokenizer.from_pretrained('models/feature_extractor_tokenizer')
    model = AutoModel.from_pretrained('models/feature_extractor_model')
    model.eval()
    
    # 2. Preprocess
    cleaned = clean_text(raw_text)
    
    # 3. Tokenize & Bulletproof Truncation
    tokens = tokenizer.encode(cleaned, add_special_tokens=False)
    if len(tokens) > 510:
        tokens = tokens[:255] + tokens[-255:]
        
    tokens = [tokenizer.cls_token_id] + tokens + [tokenizer.sep_token_id]
    tokens = tokens[:512] 
    pad_len = 512 - len(tokens)
    tokens = tokens + [tokenizer.pad_token_id] * pad_len
    
    # Add batch dimension
    input_ids = torch.tensor([tokens], dtype=torch.long)
    attention_mask = torch.tensor([[1] * (512 - pad_len) + [0] * pad_len], dtype=torch.long)
    
    # 4. Extract Feature & Predict
    with torch.no_grad():
        outputs = model(input_ids=input_ids, attention_mask=attention_mask)
        mask_expanded = attention_mask.unsqueeze(-1).expand(outputs.last_hidden_state.size()).float()
        sum_embeddings = torch.sum(outputs.last_hidden_state * mask_expanded, 1)
        sum_mask = torch.clamp(mask_expanded.sum(1), min=1e-9)
        embedding = (sum_embeddings / sum_mask).cpu().numpy()
        
    prediction = clf.predict(embedding)[0]
    probabilities = clf.predict_proba(embedding)[0]
    
    predicted_label = le.inverse_transform([prediction])[0]
    
    print(f"\nInput Text: '{raw_text}'")
    print(f"Predicted Severity: {predicted_label}")
    print("Probabilities:", {label: f"{prob:.2%}" for label, prob in zip(le.classes_, probabilities)})
    print("-" * 50)

if __name__ == "__main__":
    # Test with sample texts
    test_texts = [
        "I feel so hopeless and can't see a way out, I want to end it all.", # Should be High
        "I am feeling a bit stressed and overwhelmed about my exams tomorrow.", # Should be Medium
        "Just had a great coffee and a nice walk in the park! Feeling good.", # Should be Low
    ]
    
    print("Starting Inference Tests...")
    for text in test_texts:
        predict_severity(text)