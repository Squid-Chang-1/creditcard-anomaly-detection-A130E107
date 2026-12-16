"""資料載入、前處理與模型評估共用模組。"""

from __future__ import annotations

from pathlib import Path
import time
from typing import Callable

import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_PATH = PROJECT_ROOT / "data" / "creditcard.csv"


def load_and_split_data(
    data_path: Path | str = DEFAULT_DATA_PATH,
    test_size: float = 0.2,
    random_state: int = 42,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """讀取資料集、分層切分訓練/測試集，並僅以訓練集擬合 StandardScaler 避免資料洩漏。"""
    df = pd.read_csv(data_path)
    X = df.drop(columns=["Class"]).to_numpy(dtype=np.float32)
    y = df["Class"].to_numpy(dtype=np.int64)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, stratify=y, random_state=random_state
    )

    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train).astype(np.float32)
    X_test = scaler.transform(X_test).astype(np.float32)
    return X_train, X_test, y_train, y_test


def sample_normal_train(
    X_train: np.ndarray,
    y_train: np.ndarray,
    max_samples: int | None = None,
    random_state: int = 42,
) -> np.ndarray:
    """只取出訓練集中的正常交易 (Class=0)，供半監督/非監督邊界模型訓練，並支援抽樣加速。"""
    X_normal = X_train[y_train == 0]
    if max_samples is not None and len(X_normal) > max_samples:
        rng = np.random.default_rng(random_state)
        indices = rng.choice(len(X_normal), size=max_samples, replace=False)
        X_normal = X_normal[indices]
    return X_normal


def predict_outlier_detector(
    model: object, X_test: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """轉換 scikit-learn 離群偵測器輸出：1/-1 轉為 0/1，並將分數反號使越高越異常。"""
    raw_pred = model.predict(X_test)
    y_pred = (raw_pred == -1).astype(np.int64)
    anomaly_scores = -model.decision_function(X_test)
    return y_pred, anomaly_scores


def predict_binary_classifier(
    model: object, X_test: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """轉換監督式二元分類器輸出：回傳預測類別與正類 (詐欺=1) 機率分數。"""
    y_pred = model.predict(X_test).astype(np.int64)
    anomaly_scores = model.predict_proba(X_test)[:, 1]
    return y_pred, anomaly_scores


def evaluate_predictions(
    model_name: str,
    category: str,
    y_true: np.ndarray,
    y_pred: np.ndarray,
    anomaly_scores: np.ndarray,
    elapsed_seconds: float,
) -> dict[str, object]:
    """統一計算並印出異常偵測評估指標（PR-AUC、ROC-AUC、Precision、Recall、F1）。"""
    roc_auc = float(roc_auc_score(y_true, anomaly_scores))
    pr_auc = float(average_precision_score(y_true, anomaly_scores))
    precision = float(precision_score(y_true, y_pred, zero_division=0))
    recall = float(recall_score(y_true, y_pred, zero_division=0))
    f1 = float(f1_score(y_true, y_pred, zero_division=0))
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()

    print(f"\n=== {model_name} ({category}) ===")
    print(f"PR-AUC    : {pr_auc:.4f}")
    print(f"ROC-AUC   : {roc_auc:.4f}")
    print(f"Precision : {precision:.4f} | Recall: {recall:.4f} | F1: {f1:.4f}")
    print(f"混淆矩陣  : TN={tn}, FP={fp}, FN={fn}, TP={tp} | 耗時: {elapsed_seconds:.2f}s")

    return {
        "model": model_name,
        "category": category,
        "pr_auc": round(pr_auc, 4),
        "roc_auc": round(roc_auc, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "tp": int(tp),
        "fp": int(fp),
        "fn": int(fn),
        "tn": int(tn),
        "seconds": round(elapsed_seconds, 2),
    }


def execute_experiment(
    model_name: str,
    category: str,
    fit_predict_fn: Callable[
        [np.ndarray, np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray]
    ],
    data: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None = None,
) -> dict[str, object]:
    """統一執行單一模型實驗：準備資料、計時訓練預測與回傳評估結果。"""
    if data is None:
        data = load_and_split_data()
    X_train, X_test, y_train, y_test = data

    start = time.perf_counter()
    y_pred, anomaly_scores = fit_predict_fn(X_train, y_train, X_test)
    elapsed = time.perf_counter() - start

    return evaluate_predictions(
        model_name=model_name,
        category=category,
        y_true=y_test,
        y_pred=y_pred,
        anomaly_scores=anomaly_scores,
        elapsed_seconds=elapsed,
    )
