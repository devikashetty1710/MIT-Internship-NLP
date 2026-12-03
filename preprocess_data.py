import re
import pandas as pd
from langdetect import detect, DetectorFactory
from langdetect.lang_detect_exception import LangDetectException

# Make language detection consistent
DetectorFactory.seed = 0

class TextPreprocessor:
    def __init__(self):
        pass

    def is_english(self, text):
        """Check whether the original text is English"""
        if not isinstance(text, str) or len(text.strip()) < 10:
            return False
        try:
            return detect(text) == 'en'
        except LangDetectException:
            return False

    def clean_text(self, text):
        """Clean text WITHOUT lemmatization or stopword removal (Mentor's Rule)"""
        if not isinstance(text, str):
            return ""
        
        # 1. Remove URLs
        text = re.sub(r'https?://\S+|www\.\S+', '', text)
        # 2. Remove mentions
        text = re.sub(r'@\w+', '', text)
        # 3. Remove hashtags (keep the text inside)
        text = re.sub(r'#(\w+)', r'\1', text)
        # 4. Remove emojis and non-ASCII characters (Keep only English)
        text = text.encode('ascii', 'ignore').decode('ascii')
        # 5. Remove special characters but keep letters, numbers, and spaces
        text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
        # 6. Remove extra spaces
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text

def load_and_preprocess_dataset(filepath):
    df = pd.read_csv(filepath, encoding='utf-8-sig')
    original_size = len(df)
    preprocessor = TextPreprocessor()

    # Filter for English only
    print("Filtering for English text...")
    df = df[df['caption'].apply(preprocessor.is_english)].copy()
    english_size = len(df)

    # Clean text (NO lemmatization, NO stopword removal)
    print("Cleaning text...")
    df['cleaned_text'] = df['caption'].apply(preprocessor.clean_text)

    # Remove empty rows
    df = df[df['cleaned_text'].str.strip() != ''].copy()

    print(f"Original dataset size: {original_size}")
    print(f"English records kept: {english_size}")
    print(f"Final size after cleaning: {len(df)}")

    return df

if __name__ == "__main__":
    df = load_and_preprocess_dataset('merged_dataset/unified_master_dataset.csv')
    
    df.to_csv(
        'merged_dataset/preprocessed_dataset.csv',
        index=False,
        encoding='utf-8-sig'
    )
    print("\nPreprocessed dataset saved successfully!")