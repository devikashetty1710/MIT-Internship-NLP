import pandas as pd
import re

print("Loading unified dataset...")
# Load your original master dataset
df = pd.read_csv('merged_dataset/unified_master_dataset.csv')

# Define high-risk keywords (using regex for better matching)
high_risk_keywords = [
    r'\bsuicid\w*\b',       # suicide, suicidal, suicidally
    r'\bself[- ]?harm\w*\b', # self-harm, self harm
    r'\bend it all\b',       # end it all
    r'\bkms\b',              # kms (kill myself)
    r'\bkill myself\b',      # kill myself
    r'\boverdose\b',         # overdose
    r'\bcut myself\b',       # cut myself
    r'\bwant to die\b',      # want to die
    r'\bno reason to live\b' # no reason to live
]

# Combine keywords into one pattern
pattern = re.compile('|'.join(high_risk_keywords), re.IGNORECASE)

# Counter to track changes
changes_made = 0

# Iterate through the dataset
for index, row in df.iterrows():
    text = str(row['caption'])
    current_severity = row['severity']
    
    # If text contains high-risk keywords AND is not already 'High', fix it!
    if pattern.search(text) and current_severity != 'High':
        df.at[index, 'severity'] = 'High'
        changes_made += 1

print(f"Programmatically fixed {changes_made} annotations. Changed to 'High' severity.")

# Save the corrected dataset
df.to_csv('merged_dataset/unified_master_dataset.csv', index=False)
print("Saved corrected dataset to merged_dataset/unified_master_dataset.csv")