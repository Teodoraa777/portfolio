"""Evaluation utilities: metrics tables, ROC curves, confusion matrices, SHAP."""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    classification_report,
    roc_auc_score,
    roc_curve,
    confusion_matrix,
    ConfusionMatrixDisplay,
)


def classification_report_df(model, X_test, y_test, model_name: str = "Model") -> pd.DataFrame:
    """
    Generate a classification report as a tidy DataFrame with an AUC-ROC row.

    Parameters
    ----------
    model : Fitted estimator with predict / predict_proba.
    X_test : Test feature matrix.
    y_test : True labels.
    model_name : Label for the model column.

    Returns
    -------
    DataFrame with precision, recall, f1-score, support, and AUC-ROC.
    """
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    report_dict = classification_report(y_test, y_pred, output_dict=True)
    report_df = pd.DataFrame(report_dict).T
    report_df["model"] = model_name

    # Append AUC-ROC as an extra row
    auc = roc_auc_score(y_test, y_prob)
    auc_row = pd.DataFrame(
        {"precision": [auc], "recall": [np.nan], "f1-score": [np.nan],
         "support": [np.nan], "model": [model_name]},
        index=["AUC-ROC"],
    )
    report_df = pd.concat([report_df, auc_row])

    return report_df


def plot_roc_curves(models: dict, X_test, y_test, save_path: str | None = None):
    """
    Plot ROC curves for multiple models on the same axes.

    Parameters
    ----------
    models : dict of {name: fitted_model}.
    X_test : Test feature matrix.
    y_test : True labels.
    save_path : Optional path to save the figure.
    """
    fig, ax = plt.subplots(figsize=(8, 6))

    for name, model in models.items():
        y_prob = model.predict_proba(X_test)[:, 1]
        fpr, tpr, _ = roc_curve(y_test, y_prob)
        auc = roc_auc_score(y_test, y_prob)
        ax.plot(fpr, tpr, label=f"{name} (AUC = {auc:.3f})")

    ax.plot([0, 1], [0, 1], "k--", alpha=0.4, label="Random (AUC = 0.500)")
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate")
    ax.set_title("ROC Curves - Model Comparison")
    ax.legend(loc="lower right")
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.show()


def plot_confusion_matrix(model, X_test, y_test, model_name: str = "Model", save_path: str | None = None):
    """
    Plot a confusion matrix heatmap for a single model.

    Parameters
    ----------
    model : Fitted estimator.
    X_test : Test feature matrix.
    y_test : True labels.
    model_name : Title label.
    save_path : Optional path to save the figure.
    """
    y_pred = model.predict(X_test)
    cm = confusion_matrix(y_test, y_pred)

    fig, ax = plt.subplots(figsize=(6, 5))
    sns.heatmap(
        cm, annot=True, fmt="d", cmap="Blues",
        xticklabels=["No Churn", "Churn"],
        yticklabels=["No Churn", "Churn"],
        ax=ax,
    )
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    ax.set_title(f"Confusion Matrix - {model_name}")

    plt.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.show()


def shap_analysis(model, X_test, max_display: int = 15, save_path: str | None = None):
    """
    Run SHAP analysis on a tree-based model and display a summary plot.

    Parameters
    ----------
    model : Fitted tree-based estimator (RF or XGBoost).
    X_test : Test feature matrix (DataFrame preferred for feature names).
    max_display : Number of top features to display.
    save_path : Optional path to save the figure.
    """
    import shap

    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_test)

    # For binary classifiers, shap_values may be a list [class0, class1]
    if isinstance(shap_values, list):
        shap_values = shap_values[1]

    fig, ax = plt.subplots(figsize=(10, 7))
    shap.summary_plot(shap_values, X_test, max_display=max_display, show=False)
    plt.title("SHAP Feature Importance", fontsize=14, pad=20)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.show()
