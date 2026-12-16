"""08. Random Forest（隨機森林）監督式集成模型。

原理說明：
- 透過 Bagging（自助抽樣）與隨機挑選特徵子集，同時訓練上百棵決策樹再進行投票平均。
- 使用 class_weight="balanced_subsample" 讓每棵樹依自身抽樣比例調整詐欺權重。
- 優點：大幅降低單棵決策樹的過擬合風險，在表格型詐欺資料集上表現非常穩健。
- 缺點：模型體積較大、單筆推論比線性模型慢。
"""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
from sklearn.ensemble import RandomForestClassifier

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.utils import execute_experiment, predict_binary_classifier


def fit_predict(
    X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """訓練 150 棵樹的隨機森林分類器並預測測試集。"""
    model = RandomForestClassifier(
        n_estimators=150,
        max_depth=14,
        class_weight="balanced_subsample",
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)
    return predict_binary_classifier(model, X_test)


def run(data=None) -> dict[str, object]:
    """執行 Random Forest 實驗並回傳評估指標。"""
    return execute_experiment(
        model_name="08_RandomForest",
        category="監督式分類模型",
        fit_predict_fn=fit_predict,
        data=data,
    )


if __name__ == "__main__":
    run()
