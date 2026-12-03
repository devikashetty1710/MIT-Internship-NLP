import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.metrics import classification_report, confusion_matrix


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = PROJECT_ROOT / "eval" / "results"
METRICS_PATH = PROJECT_ROOT / "eval" / "cross_val_results.csv"
PREDICTIONS_PATH = RESULTS_DIR / "roberta_cv_predictions.csv"
LABELS = ["Low", "Medium", "High"]


def metric_mean(value):
    match = re.match(r"\s*(-?\d+(?:\.\d+)?)", str(value))
    if match is None:
        raise ValueError(f"Could not parse metric value: {value!r}")
    return float(match.group(1))


def load_metrics():
    if not METRICS_PATH.is_file():
        raise FileNotFoundError(f"Cross-validation summary not found: {METRICS_PATH}")

    results = pd.read_csv(METRICS_PATH)
    model_names = {
        "bert-base-uncased": "BERT",
        "roberta-base": "RoBERTa",
        "distilbert-base-uncased": "DistilBERT"
    }
    missing = set(model_names) - set(results["Model"])
    if missing:
        raise ValueError(
            "Cross-validation summary is missing models: "
            + ", ".join(sorted(missing))
        )

    results = results.set_index("Model")
    return pd.DataFrame({
        "Model": list(model_names.values()),
        "Accuracy": [
            metric_mean(results.loc[model, "Accuracy"])
            for model in model_names
        ],
        "Macro F1-Score": [
            metric_mean(results.loc[model, "F1-Score (Macro)"])
            for model in model_names
        ]
    })


def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    if not PREDICTIONS_PATH.is_file():
        raise FileNotFoundError(
            f"Cross-validation predictions not found: {PREDICTIONS_PATH}. "
            "Run `python eval/train_models.py` to generate held-out "
            "predictions before plotting the confusion matrix and report."
        )

    predictions = pd.read_csv(PREDICTIONS_PATH)
    required_columns = {"true_label", "predicted_label"}
    if not required_columns.issubset(predictions.columns):
        raise ValueError(
            f"{PREDICTIONS_PATH} must contain columns: "
            + ", ".join(sorted(required_columns))
        )
    if predictions.empty:
        raise ValueError(f"No cross-validation predictions in {PREDICTIONS_PATH}")

    y_true = predictions["true_label"]
    y_pred = predictions["predicted_label"]
    matrix = confusion_matrix(y_true, y_pred, labels=LABELS)

    sns.set_theme(style="white")
    fig, axis = plt.subplots(figsize=(7, 6))
    sns.heatmap(
        matrix,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=LABELS,
        yticklabels=LABELS,
        cbar=False,
        ax=axis
    )
    axis.set_title("RoBERTa: 5-Fold Stratified CV × 3 Seeds")
    axis.set_xlabel("Predicted severity")
    axis.set_ylabel("True severity")
    fig.tight_layout()
    confusion_path = RESULTS_DIR / "roberta_confusion_matrix.png"
    fig.savefig(confusion_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    comparison = load_metrics().melt(
        id_vars="Model",
        var_name="Metric",
        value_name="Score"
    )
    fig, axis = plt.subplots(figsize=(9, 6))
    sns.barplot(
        data=comparison,
        x="Model",
        y="Score",
        hue="Metric",
        palette="Set2",
        ax=axis
    )
    axis.set_ylim(0, 1)
    axis.set_ylabel("Mean cross-validation score")
    axis.set_title("Transformer Model Comparison")
    axis.legend(title="")
    fig.tight_layout()
    comparison_path = RESULTS_DIR / "model_comparison.png"
    fig.savefig(comparison_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    print("RoBERTa classification report (aggregated held-out CV predictions):")
    print(classification_report(
        y_true,
        y_pred,
        labels=LABELS,
        target_names=LABELS,
        zero_division=0,
        digits=4
    ))
    print(f"Saved confusion matrix: {confusion_path}")
    print(f"Saved model comparison: {comparison_path}")


if __name__ == "__main__":
    main()
