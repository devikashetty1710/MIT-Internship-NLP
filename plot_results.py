import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix, classification_report

os.makedirs('eval', exist_ok=True)

# ---------- 1. Confusion Matrix + Classification Report (from REAL predictions) ----------
preds_path = 'eval/roberta_cv_preds.npz'
if not os.path.exists(preds_path):
    raise FileNotFoundError("Error: Run train_and_save.py first to generate eval/roberta_cv_preds.npz")

data = np.load(preds_path, allow_pickle=True)
y_true, y_pred, classes = data['y_true'], data['y_pred'], data['classes']

# Generate Confusion Matrix
cm = confusion_matrix(y_true, y_pred, labels=range(len(classes)))
plt.figure(figsize=(7, 6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=classes, yticklabels=classes)
plt.title('Confusion Matrix - Mental-RoBERTa (Real CV Predictions)')
plt.ylabel('True Severity'); plt.xlabel('Predicted Severity')
plt.tight_layout(); plt.savefig('eval/confusion_matrix.png'); plt.close()
print("Saved eval/confusion_matrix.png")

# Save Classification Report to text file
with open('eval/classification_report.txt', 'w') as f:
    f.write(classification_report(y_true, y_pred, target_names=classes))
print("Saved eval/classification_report.txt")

# ---------- 2. Model Comparison Chart (from REAL cross_val_results.csv) ----------
res_path = 'eval/cross_val_results.csv'
if not os.path.exists(res_path):
    raise FileNotFoundError("Error: Run eval/train_models.py first to generate eval/cross_val_results.csv")

df = pd.read_csv(res_path)

# Helper to extract the mean value from "0.7541 ± 0.0158"
def parse_mean(cell):
    return float(str(cell).split('±')[0].strip())

df['acc']  = df['Accuracy'].apply(parse_mean)
df['f1']   = df['F1-Score (Macro)'].apply(parse_mean)

x = np.arange(len(df)); width = 0.35
fig, ax = plt.subplots(figsize=(8, 5))
b1 = ax.bar(x - width/2, df['acc'], width, label='Accuracy', color='skyblue')
b2 = ax.bar(x + width/2, df['f1'],  width, label='Macro F1-Score', color='salmon')

ax.set_xticks(x); ax.set_xticklabels(df['Model'])
ax.set_ylim(0.6, 0.8); ax.set_ylabel('Score')
ax.set_title('Model Comparison (Computed from Real CV Results)')
ax.legend()

# Add value labels on top of bars
for bars in (b1, b2):
    for bar in bars:
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.005,
                f'{bar.get_height():.4f}', ha='center', va='bottom', fontsize=8)

plt.tight_layout(); plt.savefig('eval/model_comparison.png'); plt.close()
print("Saved eval/model_comparison.png")