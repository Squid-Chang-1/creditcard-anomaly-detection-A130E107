"""01. Isolation Forest（孤立森林）異常偵測模型。

原理說明：
- 透過多棵隨機決策樹隨機挑選特徵與切分點，把資料逐步隔離。
- 異常交易數量少且特徵偏離常態，通常只需要較少的切分次數（較短樹路徑）就能被孤立。
- 優點：非監督式、計算速度快（線性時間複雜度），適合高維大量交易資料。
- 缺點：對局部群聚密度差異較不敏感，且污染率參數 (contamination) 會影響二元閾值。
"""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
from sklearn.ensemble import IsolationForest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.utils import execute_experiment, predict_outlier_detector


def fit_predict(
    X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """以非監督式訓練 Isolation Forest（設定約略詐欺比例 0.002）並預測測試集。"""
    del y_train  # 非監督式模型不使用標籤訓練
    model = IsolationForest(
        n_estimators=200,
        contamination=0.002,
        max_samples=256,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train)
    return predict_outlier_detector(model, X_test)


def run(data=None) -> dict[str, object]:
    """執行 Isolation Forest 實驗並回傳評估指標。"""
    return execute_experiment(
        model_name="01_IsolationForest",
        category="非監督式異常偵測",
        fit_predict_fn=fit_predict,
        data=data,
    )


if __name__ == "__main__":
    run()
