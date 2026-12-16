"""06. Logistic Regression（邏輯斯迴歸）監督式基線模型。

原理說明：
- 以線性加權組合特徵並透過 Sigmoid 函數輸出詐欺機率。
- 透過 class_weight="balanced" 自動提高少數詐欺樣本的損失權重，避免模型只會全猜正常。
- 優點：訓練極快、模型單純、可解釋每個特徵的正負影響，常作為機器學習實驗的第一個基線 (Baseline)。
- 缺點：只能學到線性決策邊界，無法直接捕捉複雜的非線性交互關係。
"""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.utils import execute_experiment, predict_binary_classifier


def fit_predict(
    X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """以類別平衡權重訓練 Logistic Regression 並預測測試集。"""
    model = LogisticRegression(
        class_weight="balanced",
        max_iter=1000,
        random_state=42,
    )
    model.fit(X_train, y_train)
    return predict_binary_classifier(model, X_test)


def run(data=None) -> dict[str, object]:
    """執行 Logistic Regression 實驗並回傳評估指標。"""
    return execute_experiment(
        model_name="06_LogisticRegression",
        category="監督式分類模型",
        fit_predict_fn=fit_predict,
        data=data,
    )


if __name__ == "__main__":
    run()
