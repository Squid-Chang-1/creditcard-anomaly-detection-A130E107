"""07. Decision Tree（決策樹）監督式分類模型。

原理說明：
- 依序尋找最能區分正常與詐欺交易的特徵切分條件（如 Gini 不純度最小化），形成樹狀規則。
- 搭配 max_depth=8 與 class_weight="balanced"，防止過擬合並重視少數異常交易。
- 優點：決策邏輯可視覺化、不需特徵縮放、能自動處理非線性特徵。
- 缺點：單棵樹容易受雜訊影響而不穩定，通常需要結合集成學習（隨機森林或提升樹）。
"""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
from sklearn.tree import DecisionTreeClassifier

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.utils import execute_experiment, predict_binary_classifier


def fit_predict(
    X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """訓練限制深度的類別平衡決策樹並預測測試集。"""
    model = DecisionTreeClassifier(
        max_depth=8,
        min_samples_leaf=5,
        class_weight="balanced",
        random_state=42,
    )
    model.fit(X_train, y_train)
    return predict_binary_classifier(model, X_test)


def run(data=None) -> dict[str, object]:
    """執行 Decision Tree 實驗並回傳評估指標。"""
    return execute_experiment(
        model_name="07_DecisionTree",
        category="監督式分類模型",
        fit_predict_fn=fit_predict,
        data=data,
    )


if __name__ == "__main__":
    run()
