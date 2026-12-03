# Mental Health Risk Indicator Detection

An NLP research project that classifies short social-media posts into **Low**,
**Medium**, or **High** mental-health risk-indicator severity. It combines
multi-platform public-post data, human-audited labels, consistent text
preprocessing, transformer embeddings, and a lightweight scikit-learn
classifier.

> **Research use only:** this model is an experimental text classifier. It is
> not a clinical assessment, diagnosis, crisis detector, or substitute for
> professional care. Predictions can be wrong and must not be used to make
> decisions about an individual.

## Problem statement

Public posts are informal, noisy, and variable in length. Building a
reproducible classifier from posts gathered across platforms requires
standardizing text and labels, auditing annotation quality, and evaluating
models in a way that reduces dependence on one train/test split. This project
studies whether pretrained transformer representations can distinguish three
annotated severity levels without fine-tuning the transformer itself.

## Dataset

The project brief describes a corpus of **1,533 posts** collected from Reddit,
Bluesky, and Mastodon. The currently checked-in
`merged_dataset/preprocessed_dataset.csv` snapshot contains **1,353 rows**:

| Platform | Rows in current preprocessed snapshot |
|---|---:|
| Reddit | 567 |
| Mastodon | 499 |
| Bluesky | 287 |
| **Total** | **1,353** |

This count does not match the project-level 1,533-post figure; confirm which
dataset snapshot is authoritative before reporting the corpus size externally.
The CSV includes `post_id`, `caption`, `platform`, `severity`, `category`, and
`cleaned_text`. The target is `severity` (`Low`, `Medium`, `High`); `category`
is retained as metadata and is not the classifier target.

## Methodology

1. **Data collection and consolidation:** public posts from Reddit, Bluesky,
   and Mastodon are standardized into a unified CSV. Usernames are hashed by
   the collection pipeline before storage.
2. **Preprocessing:** `TextPreprocessor` filters non-English/short text,
   removes URLs, HTML, mentions, emoji/non-ASCII characters, and other
   non-alphanumeric noise, preserves negation words, tokenizes, removes
   stopwords, and lemmatizes. Training uses the saved `cleaned_text` column;
   inference applies the same preprocessing options.
3. **Annotation audit:** `eval/audit_annotations.py` checks for suspicious
   keyword/label combinations and exports records for manual review. These
   checks support review; they do not prove that labels are error-free.
4. **Head-tail truncation:** texts are tokenized without special tokens. Inputs
   longer than 510 tokens retain the first 255 and last 255 tokens. RoBERTa
   start/end special tokens are then added and the sequence is padded to 512.
5. **Frozen feature extraction:** pretrained `bert-base-uncased`,
   `roberta-base`, and `distilbert-base-uncased` encoders remain frozen. Their
   last hidden states are mean-pooled using the attention mask to produce
   768-dimensional features; a scikit-learn Logistic Regression classifier is
   trained on those features.

## Model architecture and evaluation

Each model is evaluated with **5-fold stratified cross-validation repeated
with 3 seeds** (`42`, `100`, and `2024`), for 15 held-out folds per encoder.
Accuracy, macro precision, macro recall, and macro F1 are summarized as the
mean ± standard deviation across folds. No transformer fine-tuning is
performed. After evaluation, the final RoBERTa Logistic Regression classifier
is fitted on the complete dataset (with `class_weight="balanced"`) and saved
alongside the label encoder, tokenizer, transformer, and inference config.

### Cross-validation results

| Encoder | Accuracy | Macro Precision | Macro Recall | Macro F1 |
|---|---:|---:|---:|---:|
| BERT (`bert-base-uncased`) | 0.7352 ± 0.0178 | 0.7303 ± 0.0180 | 0.7347 ± 0.0182 | 0.7312 ± 0.0175 |
| **RoBERTa (`roberta-base`)** | **0.7541 ± 0.0158** | **0.7481 ± 0.0182** | **0.7605 ± 0.0174** | **0.7522 ± 0.0178** |
| DistilBERT (`distilbert-base-uncased`) | 0.7512 ± 0.0164 | 0.7428 ± 0.0181 | 0.7509 ± 0.0166 | 0.7452 ± 0.0163 |

RoBERTa has the highest mean accuracy and macro F1 in the recorded comparison.
The results are dataset- and split-specific and should not be interpreted as
clinical performance.

## Setup

Use Python 3.10 or later. Run commands from the repository root.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install pandas numpy scikit-learn joblib torch transformers tqdm nltk langdetect matplotlib seaborn
```

`preprocess_data.py` downloads its required NLTK data packages when imported
or run. The first preprocessing/inference run may therefore require network
access.

## Run the pipeline

### Preprocess the unified source data

Ensure `merged_dataset/unified_master_dataset.csv` is present, then run:

```powershell
python preprocess_data.py
```

This writes `merged_dataset/preprocessed_dataset.csv`.

### Evaluate encoders and save the final model

```powershell
python eval/train_models.py
```

This evaluates the three encoders and updates `eval/cross_val_results.csv`.
It also writes RoBERTa out-of-fold predictions to
`eval/results/roberta_cv_predictions.csv` and saves final inference artifacts:

- `models/roberta_classifier.joblib`
- `models/label_encoder.joblib`
- `models/roberta_tokenizer/`
- `models/roberta_transformer/`
- `models/config.json`

The first run downloads pretrained Hugging Face model files and can take
significant time and disk space.

### Create plots and the classification report

Run after model evaluation has generated the held-out RoBERTa predictions:

```powershell
python eval/visualize_results.py
```

The script prints the classification report over all held-out RoBERTa
predictions aggregated across the three seeds and saves
`eval/results/roberta_confusion_matrix.png` and
`eval/results/model_comparison.png`.

### Run inference

Pass a raw text argument (quote it in PowerShell):

```powershell
python inference.py "I feel so hopeless and can't see a way out"
```

Or run `python inference.py` to enter text interactively. The script prints the
predicted severity and probabilities for each available severity class. It
requires the saved artifacts produced by the evaluation step.

