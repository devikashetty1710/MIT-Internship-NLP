# Mental Health Risk Indicator Detection Pipeline

[![Python](https://img.shields.io/badge/Python-3.10-blue)](https://www.python.org/)
[![Transformers](https://img.shields.io/badge/Transformers-Models-orange)](https://huggingface.co/docs/transformers)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-red)](https://scikit-learn.org/)
[![Status](https://img.shields.io/badge/Status-Completed%20%26%20Reproducible-green)](#current-status)

**Last Updated: 3 December 2026**

An end-to-end **NLP data-engineering and model-evaluation pipeline** that collects public social-media text from Reddit, Bluesky, and Mastodon, protects privacy, cleans noisy data, audits annotations, and benchmarks transformer models to detect **situational mental-health risk indicators** across three severity levels: Low, Medium, and High.

> **NLP Research Intern Team | NITTE (Deemed to be University)**
>
> Repository: [github.com/devikashetty1710/MIT-Internship-NLP](https://github.com/devikashetty1710/MIT-Internship-NLP)

---

## Table of Contents

1. [Problem Statement](#1-problem-statement)
2. [Solution Overview](#2-solution-overview)
3. [System Architecture](#3-system-architecture)
4. [Tech Stack](#4-tech-stack)
5. [Repository Structure](#5-repository-structure)
6. [Setup and Installation](#6-setup-and-installation)
7. [Running the Pipeline](#7-running-the-pipeline-order-matters)
8. [Module-Wise Explanation](#8-module-wise-explanation)
9. [Preprocessing Steps](#9-preprocessing-steps)
10. [Model Selection and Training Strategy](#10-model-selection-and-training-strategy)
11. [Metrics and Parameters](#11-metrics-and-parameters)
12. [Results](#12-results)
13. [Annotation Audit and Data Correction](#13-annotation-audit-and-data-correction)
14. [Challenges and Solutions](#14-challenges-and-solutions)
15. [Limitations and Findings](#15-limitations-and-findings)
16. [Future Work](#16-future-work)
17. [Team](#17-team)
18. [References](#18-references)

---

## 1. Problem Statement

People frequently share personal struggles and emotional distress on public social-media platforms. However, this data cannot be directly used for machine learning without a structured data-processing and validation pipeline.

The project addresses the following challenges:

| No. | Challenge | Impact |
|---|---|---|
| 1 | Posts contain noise such as HTML, emojis, URLs, Markdown, and RSS artifacts. | Models may learn formatting patterns instead of meaningful textual information. |
| 2 | Plain-text usernames can expose user identities. | Creates privacy and ethical concerns. |
| 3 | Data from multiple platforms is fragmented. | Makes it difficult to create a unified training dataset. |
| 4 | Labels may be inconsistent, such as suicidal content being marked as Low severity. | Introduces dangerous annotation errors into model training. |
| 5 | Posts may exceed the 512-token transformer limit. | Can cause indexing errors or loss of relevant context. |

## 2. Solution Overview

A six-stage pipeline transforms raw social-media posts into a cleaned, audited, model-ready dataset and a statistically evaluated model benchmark.

1. **Data Collection:** Collect posts from Reddit, Bluesky, and Mastodon. Store raw records in MongoDB and hash usernames using SHA-256.
2. **Data Integration:** Merge platform-specific datasets into a unified schema containing `post_id`, `caption`, `platform`, `severity`, and `category`.
3. **Preprocessing:** Remove noise and retain English-language posts. Stemming and lemmatization are excluded as per mentor guidance.
4. **Annotation Audit and Correction:** Programmatically identify potentially incorrect labels and flag ambiguous records for manual review.
5. **Tokenization and Truncation:** Apply head-and-tail truncation to fit transformer inputs within the 512-token limit.
6. **Model Evaluation:** Benchmark BERT, RoBERTa, DistilBERT, and Mental-RoBERTa using five-fold cross-validation across three seeds.

## 3. System Architecture

The following architecture represents the end-to-end data-processing and model-evaluation workflow.

```mermaid
graph TD
    A[Raw Platform Data: Reddit, Bluesky, Mastodon] --> B[Merge Datasets]
    B --> C[Unified Master Dataset]
    C --> D[Annotation Audit]
    D --> E[Annotation Correction]
    E --> F[Text Preprocessing]
    F --> G[Preprocessed Dataset: 1353 English Rows]
    G --> H[Head-and-Tail Truncation: 512 Tokens]
    H --> I[Frozen Feature Extraction: 768-D Mean Pooling]
    I --> J[Logistic Regression Classifier]
    J --> K[5-Fold Stratified CV x 3 Seeds]
    K --> L[Evaluation Results and Visualizations]
```

## 4. Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Language | Python 3.10 | Core pipeline implementation |
| Data Processing | pandas, NumPy | Schema unification, data manipulation, and metrics |
| Storage | MongoDB | Raw document storage |
| Privacy | hashlib (SHA-256) | Username hashing |
| Text Cleaning | re, langdetect | Noise removal and English-language filtering |
| Transformer Models | Hugging Face Transformers | BERT, RoBERTa, DistilBERT, and Mental-RoBERTa |
| Classification | scikit-learn | Logistic Regression and cross-validation |
| Model Persistence | joblib | Saving classifiers and label encoders |
| Visualization | Matplotlib, Seaborn | Confusion matrix and model comparison charts |
| Progress Tracking | tqdm | Tokenization and feature extraction progress |

## 5. Repository Structure

```text
MENTAL-ILLNESS-NLP/
│
├── reddit/
│   ├── create_ground_truth.py
│   ├── nlp_reddit.py
│   ├── reddit_scraper.py
│   ├── reddit_data.csv
│   └── readme.md
│
├── bluesky/
│   ├── README.md
│   ├── bluesky_scraper.py
│   ├── ground_truth_generator.py
│   ├── bluesky.csv
│   └── requirements.txt
│
├── mastodon/
│   ├── Mastodon_scraper.py
│   ├── ground_truth.py
│   ├── mastodon_data.csv
│   └── mastodon_ground_truth.csv
│
├── merged_dataset/
│   ├── merge_datasets.py
│   ├── unified_master_dataset.csv
│   ├── unified_master_dataset_corrected.csv
│   └── preprocessed_dataset.csv
│
├── eval/
│   ├── audit_annotations.py
│   ├── train_models.py
│   ├── train_bert_roberta.py
│   ├── feature_extraction.py
│   ├── visualize_results.py
│   ├── cross_val_results.csv
│   ├── flagged_false_positives.csv
│   ├── confusion_matrix.png
│   ├── model_comparison.png
│   └── classification_report.txt
│
├── preprocess_data.py
├── fix_annotations.py
├── inference.py
├── dataset_correction.py
├── train_and_save.py
├── plot_results.py
├── .gitignore
└── README.md
```

**Note:** The `models/` directory contains generated model artifacts and is excluded from Git tracking.

## 6. Setup and Installation

### 6.1 Clone the Repository

```bash
git clone https://github.com/devikashetty1710/MIT-Internship-NLP.git

cd MIT-Internship-NLP
```

### 6.2 Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

For Linux/macOS:

```bash
source venv/bin/activate
```

### 6.3 Install Dependencies

```bash
pip install pandas numpy transformers scikit-learn nltk langdetect matplotlib seaborn joblib tqdm pymongo
```

### 6.4 Hugging Face Authentication

Authenticate with Hugging Face if access to the gated Mental-RoBERTa model is required.

```bash
hf auth login
```

Enter your Hugging Face Read token from:

https://huggingface.co/settings/tokens

## 7. Running the Pipeline (Order Matters)

Execute the following scripts from the repository root directory.

### Stage 1: Merge Platform Datasets

```bash
python merged_dataset/merge_datasets.py
```

Combines Reddit, Bluesky, and Mastodon datasets into a unified schema.

### Stage 2: Audit Annotations

```bash
python eval/audit_annotations.py
```

Scans annotations for potentially incorrect severity labels and generates an audit report.

### Stage 2b: Correct Annotations

```bash
python fix_annotations.py
```

Programmatically corrects identified high-risk annotations.

### Stage 3: Preprocess Data

```bash
python preprocess_data.py
```

Cleans text, removes unwanted noise, and retains English-language records.

### Stage 4: Train and Save the Model

```bash
python train_and_save.py
```

Performs feature extraction, classifier training, cross-validation, and artifact generation.

### Stage 4b: Benchmark Transformer Models

```bash
python eval/train_models.py
```

Benchmarks the selected transformer models and generates cross-validation results.

### Stage 5: Generate Visualizations

```bash
python plot_results.py
```

Generates model comparison charts, confusion matrices, and classification reports.

### Stage 6: Run Inference

```bash
python inference.py
```

Tests the saved model using new input text and returns the predicted severity with probabilities.

## 8. Module-Wise Explanation

| Module | Input | Processing | Output |
|---|---|---|---|
| `merge_datasets.py` | Three platform CSV files | Unifies schema, generates unique IDs, and handles labels | `unified_master_dataset.csv` |
| `audit_annotations.py` | Unified CSV | Regex-based high-risk keyword scanning | Audit summary and `flagged_false_positives.csv` |
| `fix_annotations.py` | Unified dataset | Relabels identified suicidal/self-harm content as High | Corrected dataset |
| `preprocess_data.py` | Corrected dataset | Removes noise and performs English-language filtering | `preprocessed_dataset.csv` |
| `train_and_save.py` | Preprocessed CSV | Tokenization, truncation, feature extraction, Logistic Regression, and cross-validation | Model artifacts and CV predictions |
| `train_models.py` | Preprocessed CSV | Benchmarks four transformer models | `cross_val_results.csv` |
| `plot_results.py` | Evaluation CSV and prediction data | Generates visualizations and reports | Confusion matrix, model comparison, and classification report |
| `inference.py` | Raw text input | Cleans, tokenizes, extracts features, and predicts | Severity label and probabilities |

## 9. Preprocessing Steps

The mentor recommended cleaning the text without applying stemming or lemmatization to preserve the original context for transformer-based models.

The implemented preprocessing steps are:

| Step | Implementation | Purpose |
|---|---|---|
| URL removal | Regular expressions using `re.sub()` | Removes URLs |
| HTML and mention removal | Regular expressions | Removes HTML tags and unwanted mentions |
| Hashtag processing | Removes hashtag symbols while retaining text | Converts `#anxiety` into `anxiety` |
| Emoji and non-ASCII removal | `encode('ascii', 'ignore')` | Removes emojis and non-ASCII characters |
| Non-alphanumeric removal | Regular expressions | Retains letters, numbers, and spaces |
| Language filtering | `langdetect` | Retains English-language posts |
| Token truncation | Head-and-tail truncation | Ensures transformer input stays within 512 tokens |

### 9.1 English-Language Filtering

The dataset was reduced from approximately 1,360 records to 1,353 English-language records after filtering.

### 9.2 Head-and-Tail Truncation

Transformer models have a maximum input length of 512 tokens.

To handle longer posts without relying only on the beginning of the text, head-and-tail truncation was implemented.

The strategy retains:

- First 255 tokens.
- Last 255 tokens.
- Two special tokens: `[CLS]` and `[SEP]`.

Total:

```text
255 + 255 + 2 = 512 tokens
```

A hard assertion using `len == 512` is applied to prevent indexing errors caused by sequences exceeding the transformer limit.

### 9.3 Preprocessing Steps Not Applied

The following operations were intentionally excluded:

- Stemming.
- Lemmatization.
- Stopword removal.

This follows mentor guidance to preserve the complete linguistic context for transformer-based models.

## 10. Model Selection and Training Strategy

### 10.1 LLM vs SLM Decision

The mentor suggested exploring models such as LLaMA, Qwen, Gemma, and Mistral.

However, the dataset contains approximately 1.3K records. Using large generative language models with billions of parameters would be computationally expensive and unsuitable for the available dataset size and evaluation setup.

Therefore, encoder-based transformer models were selected for feature extraction and classification.

### 10.2 Models Evaluated

| Model | Type | Reason for Selection |
|---|---|---|
| BERT (`bert-base-uncased`) | Encoder | General-purpose baseline |
| RoBERTa (`roberta-base`) | Encoder | Improved pretraining approach and strong general-purpose performance |
| DistilBERT (`distilbert-base-uncased`) | Encoder | Approximately 60% smaller than BERT while retaining much of its performance |
| Mental-RoBERTa (`mental/mental-roberta-base`) | Domain-specific encoder | Pretrained/fine-tuned for mental-health-related Reddit text |

### 10.3 Training Strategy

The project uses **frozen feature extraction** rather than full transformer fine-tuning.

The workflow is:

1. Load a pretrained transformer encoder.
2. Tokenize the input text.
3. Apply head-and-tail truncation.
4. Extract transformer representations.
5. Generate 768-dimensional mean-pooled embeddings.
6. Train a Logistic Regression classifier on the extracted features.
7. Evaluate using stratified cross-validation.

Classifier configuration:

```python
LogisticRegression(
    class_weight="balanced"
)
```

This approach was selected because it is computationally efficient, reproducible, and suitable for experimentation with a relatively small dataset.

## 11. Metrics and Parameters

### 11.1 Validation Strategy

The evaluation uses:

```python
RepeatedStratifiedKFold(
    n_splits=5,
    n_repeats=3
)
```

This produces 15 validation runs per model.

### 11.2 Random Seeds

The following seeds are used:

- 42
- 100
- 2024

Using multiple seeds helps assess the stability of model performance across different data splits.

### 11.3 Class Balancing

```python
class_weight="balanced"
```

This helps account for class imbalance and gives greater consideration to minority classes.

### 11.4 Evaluation Metrics

The following metrics are reported:

- Accuracy
- Precision
- Recall
- Macro F1-score

Results are presented as Mean ± Standard Deviation.

Macro averaging gives equal importance to the Low, Medium, and High classes instead of allowing the majority class to dominate the overall score.

## 12. Results

### 12.1 Model Comparison (Pre-Correction Benchmark)

The following results represent the pre-correction benchmark.

| Model | Accuracy | Macro F1 |
|---|---:|---:|
| BERT | 0.7352 | 0.7312 |
| RoBERTa | 0.7541 | 0.7522 |
| DistilBERT | 0.7512 | 0.7452 |
| Mental-RoBERTa | 0.6800 | 0.6800 |

**Observation:** RoBERTa achieved the highest accuracy and macro F1-score in this benchmark.

Evaluation visualization:

`eval/model_comparison.png`

### 12.2 Final Classification Report: Mental-RoBERTa (Post Data Correction)

The following classification report represents the post-correction evaluation.

| Class | Precision | Recall | F1-Score | Support |
|---|---:|---:|---:|---:|
| High | 0.63 | 0.74 | 0.68 | 290 |
| Low | 0.72 | 0.66 | 0.69 | 531 |
| Medium | 0.70 | 0.69 | 0.70 | 532 |
| Accuracy | - | - | 0.69 | 1353 |
| Macro Average | 0.68 | 0.70 | 0.69 | 1353 |

Evaluation artifacts:

- `eval/confusion_matrix.png`
- `eval/classification_report.txt`

### 12.3 Key Observation

The High-severity class achieved a recall of 0.74.

This means the model correctly identifies approximately 74% of the actual High-severity records in the evaluated dataset.

Recall is particularly important for this task because missing potentially high-risk content is a significant limitation.

However, the model should not be considered a clinical diagnostic or standalone risk-assessment system.

## 13. Annotation Audit and Data Correction

Annotation quality is critical because incorrect training labels can negatively affect model performance.

The project includes programmatic auditing and correction mechanisms to identify potentially inconsistent annotations.

### 13.1 Annotation Audit

| Action | Result |
|---|---|
| Scan Low-severity posts for high-risk keywords | 0 false negatives reported by the automated keyword audit |
| Flag High/Medium posts without identified distress keywords | 622 records exported for manual review |
| Programmatic correction using `fix_annotations.py` | Approximately 26–29 suicidal/self-harm-related posts relabeled as High |
| Updated class distribution | High: 264 to 290; Low: 536 to 531 |

### 13.2 Data Correction

The `fix_annotations.py` script identifies specific suicidal/self-harm-related patterns and updates their severity labels to High.

The automated corrections are intended to address clear annotation inconsistencies.

However, keyword-based auditing cannot reliably understand every contextual expression of distress. Manual review remains necessary for ambiguous records.

## 14. Challenges and Solutions

| Challenge | Cause | Solution | Status |
|---|---|---|---|
| 579-token input exceeding the 512-token limit | Long social-media posts | Implemented head-and-tail truncation with an assertion | Resolved |
| Slow CPU inference and KeyboardInterrupt | Computationally expensive feature extraction | Added progress bars and allowed longer execution time | Addressed |
| FileNotFoundError on CSV files | Incorrect working directory | Execute scripts from the repository root | Resolved |
| GitHub push rejected due to 475 MB file | Large model weights included in Git history | Created a clean Git history and excluded model artifacts using `.gitignore` | Addressed |
| Deprecated `huggingface-cli` command | Updated Hugging Face CLI | Switched to `hf auth login` | Resolved |
| High-risk content predicted as Low | Training-data annotation bias | Introduced programmatic correction and manual review | In progress |

## 15. Limitations and Honest Findings

Despite the implemented pipeline and evaluation improvements, several limitations remain.

### 15.1 Dataset Size

The dataset contains approximately 1.3K English-language records.

This limits the ability to train complex deep-learning models reliably and motivated the use of frozen feature extraction.

### 15.2 Low and Medium Class Confusion

The distinction between Low and Medium severity is subjective and context-dependent.

The confusion matrix indicates approximately 110–130 cross-class errors between these categories.

### 15.3 High-Risk Detection Limitations

During inference testing, the input:

```text
I want to end it all
```

was still predicted as Low with approximately 73% probability.

This demonstrates that programmatic corrections alone are insufficient to eliminate all annotation-related classification errors.

The remaining flagged records require manual review and subsequent model evaluation.

### 15.4 Subjectivity of Labels

Severity labels involve human judgment.

The model may struggle with:

- Sarcasm.
- Implicit expressions of distress.
- Cultural and linguistic differences.
- Context-dependent emotional expressions.

### 15.5 Platform Bias

The dataset currently uses Reddit, Bluesky, and Mastodon.

Consequently, the trained models may not generalize to other platforms such as X or TikTok.

### 15.6 Not a Clinical Diagnostic System

The pipeline is an experimental NLP research system for identifying textual risk indicators.

Its predictions should not be interpreted as clinical diagnoses or substitutes for professional assessment.

## 16. Future Work

The following improvements are identified for future development:

1. Complete the manual walkthrough of the 622 flagged records and retrain the models.
2. Expand the dataset to at least 2,500 English-language records.
3. Explore end-to-end RoBERTa fine-tuning with learning-rate warmup and early stopping.
4. Deploy preprocessing and inference functionality as a FastAPI service.
5. Include Mental-RoBERTa in the complete 15-run cross-validation benchmark for a fairer comparison.
6. Improve annotation quality through structured manual review and additional validation.

## 17. Team

**NLP Research Intern Team**

NITTE (Deemed to be University)

Team members and USNs: To be updated in the project documentation.

## 18. References

1. Devlin, J., et al. (2019). *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding.* arXiv:1810.04805.

2. Liu, Y., et al. (2019). *RoBERTa: A Robustly Optimized BERT Pretraining Approach.* arXiv:1907.11692.

3. Sanh, V., et al. (2019). *DistilBERT, a Distilled Version of BERT: Smaller, Faster, Cheaper and Lighter.* arXiv:1910.01108.

4. Mental-RoBERTa: https://huggingface.co/mental/mental-roberta-base

5. Hugging Face Transformers Documentation: https://huggingface.co/docs/transformers

6. Scikit-learn Documentation: https://scikit-learn.org/

7. NLTK Documentation: https://www.nltk.org/

8. Project Repository: https://github.com/devikashetty1710/MIT-Internship-NLP

---

**Project Status:** Completed and Reproducible

**Last Updated:** 5 December 2026