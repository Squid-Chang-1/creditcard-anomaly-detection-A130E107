"""09. XGBoost（極限梯度提升樹）監督式分類模型。

原理說明：
- 屬於 Gradient Boosting（梯度提升），每一棵新樹都在修正前面所有樹的預測殘差。
- 以 scale_pos_weight = (正常樣本數 / 詐欺樣本數) 直接處理極度類別不平衡。
- 優點：表格資料競賽與實務詐欺偵測的主力模型之一，準確率與 PR-AUC 通常極高且具正則化防過擬合。
- 缺點：超參數較多，且類別權重設過高時可能提高 Precision/Recall 權衡敏感度。
"""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
from xgboost import XGBClassifier

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.utils import execute_experiment, predict_binary_classifier


def fit_predict(
    X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """計算不平衡倍率 scale_pos_weight 並訓練 XGBoost 分類器。"""
    neg_count = int((y_train == 0).sum())
    pos_count = max(int((y_train == 1).sum()), 1)
    model = XGBClassifier(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.08,
        subsample=0.8,
        colsample_bytree=0.8,
        scale_pos_weight=neg_count / pos_count,
        eval_metric="aucpr",
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)
    return predict_binary_classifier(model, X_test)


def run(data=None) -> dict[str, object]:
    """執行 XGBoost 實驗並回傳評估指標。"""
    return execute_experiment(
        model_name="09_XGBoost",
        category="監督式分類模型",
        fit_predict_fn=fit_predict,
        data=data,
    )


if __name__ == "__main__":
    run()
