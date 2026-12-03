import os
import joblib
import pandas as pd
import numpy as np
import torch
from tqdm import tqdm # For progress bar
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from transformers import AutoTokenizer, AutoModel
import re

# --- 1. Basic Preprocessing ---
def clean_text(text):
    if not isinstance(text, str): return ""
    text = re.sub(r'http\S+|www.\S+', '', text) 
    text = re.sub(r'#(\w+)', r'\1', text)       
    text = re.sub(r'@\w+', '', text)            
    text = text.encode('ascii', 'ignore').decode('ascii') 
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text) 
    return re.sub(r'\s+', ' ', text).strip()

# --- 2. Bulletproof Embedding Extraction ---
def get_embeddings(texts, model_name='roberta-base', max_len=512):
    print(f"Loading {model_name}...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModel.from_pretrained(model_name)
    model.eval()
    
    input_ids_list = []
    attention_masks_list = []
    
    print("Tokenizing and truncating texts...")
    for text in tqdm(texts, desc="Processing Texts"):
        # 1. Encode without special tokens
        tokens = tokenizer.encode(str(text), add_special_tokens=False)
        
        # 2. Head-and-Tail Truncation (strictly 510 tokens max for content)
        if len(tokens) > 510:
            tokens = tokens[:255] + tokens[-255:]
            
        # 3. Add [CLS] and [SEP]
        tokens = [tokenizer.cls_token_id] + tokens + [tokenizer.sep_token_id]
        
        # 4. FORCE exact length of 512
        tokens = tokens[:512] 
        pad_len = 512 - len(tokens)
        tokens = tokens + [tokenizer.pad_token_id] * pad_len
        
        # STRICT CHECK: If this fails, the code is broken. It will never reach 579.
        assert len(tokens) == 512, f"Token length is {len(tokens)}, expected 512!"
        
        input_ids_list.append(tokens)
        attention_masks_list.append([1] * (512 - pad_len) + [0] * pad_len)
        
    input_ids = torch.tensor(input_ids_list, dtype=torch.long)
    attention_masks = torch.tensor(attention_masks_list, dtype=torch.long)
    
    dataset = torch.utils.data.TensorDataset(input_ids, attention_masks)
    dataloader = torch.utils.data.DataLoader(dataset, batch_size=16) # Reduced batch size for stability
    
    embeddings = []
    print("Extracting embeddings (This will take 5-10 minutes on CPU, please wait)...")
    for b_ids, b_masks in tqdm(dataloader, desc="Extracting Features"):
        with torch.no_grad():
            outputs = model(input_ids=b_ids, attention_mask=b_masks)
            mask_expanded = b_masks.unsqueeze(-1).expand(outputs.last_hidden_state.size()).float()
            sum_embeddings = torch.sum(outputs.last_hidden_state * mask_expanded, 1)
            sum_mask = torch.clamp(mask_expanded.sum(1), min=1e-9)
            embeddings.append((sum_embeddings / sum_mask).cpu().numpy())
            
    return np.vstack(embeddings)

if __name__ == "__main__":
    # Load Data
    print("Loading dataset...")
    df = pd.read_csv('merged_dataset/preprocessed_dataset.csv')
    df['cleaned_text'] = df['caption'].apply(clean_text)
    
    # Encode Labels
    le = LabelEncoder()
    y = le.fit_transform(df['severity'])
    
    # Get Embeddings
    X = get_embeddings(df['cleaned_text'].values, model_name='mental/mental-roberta-base')
    
    # Train Final Model
    print("Training final Logistic Regression classifier...")
    final_clf = LogisticRegression(max_iter=1000, class_weight='balanced', random_state=42)
    final_clf.fit(X, y)
    
    # --- SAVE EVERYTHING ---
    os.makedirs('models', exist_ok=True)
    joblib.dump(final_clf, 'models/classifier.joblib')
    joblib.dump(le, 'models/label_encoder.joblib')
    
    tokenizer = AutoTokenizer.from_pretrained('roberta-base')
    model = AutoModel.from_pretrained('roberta-base')
    tokenizer.save_pretrained('models/feature_extractor_tokenizer')
    model.save_pretrained('models/feature_extractor_model')
    
    print("✅ Model, classifier, and label encoder saved to 'models/' folder!")
    
    # --- GET REAL PREDICTIONS FOR PLOTTING ---
    print("\n--- Generating Real CV Predictions for Visualization ---")
    os.makedirs('eval', exist_ok=True)
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    all_preds, all_true = [], []
    
    for train_idx, val_idx in skf.split(X, y):
        clf = LogisticRegression(max_iter=1000, class_weight='balanced', random_state=42)
        clf.fit(X[train_idx], y[train_idx])
        all_preds.extend(clf.predict(X[val_idx]))
        all_true.extend(y[val_idx])
        
    print(classification_report(all_true, all_preds, target_names=le.classes_))
    
    np.savez('eval/roberta_cv_preds.npz',
             y_true=np.array(all_true),
             y_pred=np.array(all_preds),
             classes=np.array(le.classes_))
    print("Saved real CV predictions to eval/roberta_cv_preds.npz")