import pandas as pd
import re

# Load your original dataset
df = pd.read_csv('merged_dataset/unified_master_dataset.csv')

# High-risk keywords pattern
high_risk_keywords = [
    r'\bsuicid\w*\b', r'\bself[- ]?harm\w*\b', r'\bend it all\b',
    r'\bkms\b', r'\bkill myself\b', r'\boverdose\b', r'\bcut myself\b',
    r'\bwant to die\b', r'\bno reason to live\b', r'\bsuicidal thoughts\b',
    r'\bsuicidal ideation\b', r'\bbetter off dead\b', r'\bburden to everyone\b'
]
pattern = re.compile('|'.join(high_risk_keywords), re.IGNORECASE)

# Fix annotations
for index, row in df.iterrows():
    if pattern.search(str(row['caption'])) and row['severity'] != 'High':
        df.at[index, 'severity'] = 'High'

# Save corrected dataset
df.to_csv('merged_dataset/unified_master_dataset_corrected.csv', index=False)
print(f"Fixed dataset saved! High severity posts: {len(df[df['severity']=='High'])}")