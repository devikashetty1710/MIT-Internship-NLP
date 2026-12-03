import json
import os
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.preprocessing import LabelEncoder
from tqdm import tqdm
from transformers import AutoModel, AutoTokenizer

if __package__:
    from .feature_extraction import (
        HEAD_LENGTH,
        MAX_LENGTH,
        TAIL_LENGTH,
        head_tail_tokenize,
        mean_pool_embeddings
    )
else:
    from feature_extraction import (
        HEAD_LENGTH,
        MAX_LENGTH,
        TAIL_LENGTH,
        head_tail_tokenize,
        mean_pool_embeddings
    )


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT / "merged_dataset" / "preprocessed_dataset.csv"
MODEL_NAMES = (
    "bert-base-uncased",
    "roberta-base",
    "distilbert-base-uncased"
)
SEEDS = (42, 100, 2024)
N_SPLITS = 5

warnings.filterwarnings(
    "ignore",
    message="Token indices sequence length is longer than the specified maximum sequence length"
)
torch.set_num_threads(os.cpu_count() or 4)


@torch.no_grad()
def extract_features(model_name, texts, batch_size=32):
    print(f"\nExtracting frozen transformer features using {model_name}...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModel.from_pretrained(model_name)
    model.eval()
    model.to("cpu")

    input_ids, attention_masks = head_tail_tokenize(texts, tokenizer)
    dataset = torch.utils.data.TensorDataset(input_ids, attention_masks)
    dataloader = torch.utils.data.DataLoader(dataset, batch_size=batch_size)
    embeddings = []
    for batch_ids, batch_masks in tqdm(dataloader, desc="Extracting features"):
        outputs = model(input_ids=batch_ids, attention_mask=batch_masks)
        embeddings.append(
            mean_pool_embeddings(
                outputs.last_hidden_state,
                batch_masks
            ).cpu().numpy()
        )
    return np.vstack(embeddings)


def save_final_artifacts(classifier, label_encoder):
    models_dir = PROJECT_ROOT / "models"
    tokenizer_dir = models_dir / "roberta_tokenizer"
    transformer_dir = models_dir / "roberta_transformer"
    models_dir.mkdir(parents=True, exist_ok=True)

    tokenizer = AutoTokenizer.from_pretrained("roberta-base")
    transformer = AutoModel.from_pretrained("roberta-base")
    tokenizer.save_pretrained(tokenizer_dir)
    transformer.save_pretrained(transformer_dir)
    joblib.dump(classifier, models_dir / "roberta_classifier.joblib")
    joblib.dump(label_encoder, models_dir / "label_encoder.joblib")

    config = {
        "model_name": "roberta-base",
        "max_length": MAX_LENGTH,
        "truncation": {
            "strategy": "head_tail",
            "head_tokens": HEAD_LENGTH,
            "tail_tokens": TAIL_LENGTH,
            "special_tokens": 2,
            "description": (
                "For inputs longer than max_length - 2, retain the first "
                "head_tokens and last tail_tokens tokens, then add CLS and "
                "SEP tokens and pad to max_length."
            )
        },
        "pooling": "attention-mask-aware mean pooling over all attended tokens"
    }
    with (models_dir / "config.json").open("w", encoding="utf-8") as file:
        json.dump(config, file, indent=2)
    print(f"Saved final RoBERTa artifacts in {models_dir}")


def run_cross_validation(model_name, dataframe):
    features = extract_features(
        model_name,
        dataframe["cleaned_text"].fillna("").astype(str).to_numpy()
    )
    label_encoder = LabelEncoder()
    labels = label_encoder.fit_transform(dataframe["severity"].astype(str))
    metric_values = {
        "accuracy": [],
        "precision": [],
        "recall": [],
        "f1": []
    }
    cv_predictions = []

    print(
        f"Running {N_SPLITS}-fold stratified CV × {len(SEEDS)} seeds "
        f"for {model_name}..."
    )
    for seed in SEEDS:
        splitter = RepeatedStratifiedKFold(
            n_splits=N_SPLITS,
            n_repeats=1,
            random_state=seed
        )
        for fold, (train_indices, validation_indices) in enumerate(
            splitter.split(features, labels),
            start=1
        ):
            classifier = LogisticRegression(
                max_iter=1000,
                random_state=seed,
                class_weight="balanced"
            )
            classifier.fit(features[train_indices], labels[train_indices])
            predictions = classifier.predict(features[validation_indices])
            true_labels = labels[validation_indices]

            accuracy = accuracy_score(true_labels, predictions)
            precision, recall, f1, _ = precision_recall_fscore_support(
                true_labels,
                predictions,
                average="macro",
                zero_division=0
            )
            metric_values["accuracy"].append(accuracy)
            metric_values["precision"].append(precision)
            metric_values["recall"].append(recall)
            metric_values["f1"].append(f1)

            if model_name == "roberta-base":
                cv_predictions.extend({
                    "seed": seed,
                    "fold": fold,
                    "true_label": true_label,
                    "predicted_label": predicted_label
                } for true_label, predicted_label in zip(
                    label_encoder.inverse_transform(true_labels),
                    label_encoder.inverse_transform(predictions)
                ))

    final_classifier = LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    )
    final_classifier.fit(features, labels)

    if model_name == "roberta-base":
        save_final_artifacts(final_classifier, label_encoder)
        results_dir = PROJECT_ROOT / "eval" / "results"
        results_dir.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(cv_predictions).to_csv(
            results_dir / "roberta_cv_predictions.csv",
            index=False
        )

    return {
        "Model": model_name,
        "Accuracy": (
            f"{np.mean(metric_values['accuracy']):.4f} ± "
            f"{np.std(metric_values['accuracy']):.4f}"
        ),
        "Precision (Macro)": (
            f"{np.mean(metric_values['precision']):.4f} ± "
            f"{np.std(metric_values['precision']):.4f}"
        ),
        "Recall (Macro)": (
            f"{np.mean(metric_values['recall']):.4f} ± "
            f"{np.std(metric_values['recall']):.4f}"
        ),
        "F1-Score (Macro)": (
            f"{np.mean(metric_values['f1']):.4f} ± "
            f"{np.std(metric_values['f1']):.4f}"
        )
    }


def main():
    if not DATASET_PATH.is_file():
        raise FileNotFoundError(f"Preprocessed dataset not found: {DATASET_PATH}")
    dataframe = pd.read_csv(DATASET_PATH)
    required_columns = {"cleaned_text", "severity"}
    if not required_columns.issubset(dataframe.columns):
        raise ValueError(
            "Dataset must contain columns: "
            + ", ".join(sorted(required_columns))
        )
    if dataframe.empty:
        raise ValueError(f"Preprocessed dataset is empty: {DATASET_PATH}")

    summary = pd.DataFrame([
        run_cross_validation(model_name, dataframe)
        for model_name in MODEL_NAMES
    ])
    print("\nFinal benchmark summary (5-fold CV × 3 seeds, mean ± std):")
    print(summary.to_string(index=False))

    results_path = PROJECT_ROOT / "eval" / "cross_val_results.csv"
    results_path.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(results_path, index=False)
    print(f"Saved cross-validation summary to {results_path}")


if __name__ == "__main__":
    main()
