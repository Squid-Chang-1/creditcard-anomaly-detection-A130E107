"""02. Local Outlier Factor（LOF，局部異常因子）異常偵測模型。

原理說明：
- 比較每個樣本點與其 K 個最近鄰居的「局部可達密度」。
- 若某筆交易周圍的密度明顯低於鄰居，代表它落入稀疏異常區，LOF 分數越高。
- 優點：能偵測局部密度異常，不需假設資料服從特定分布。
- 缺點：KNN 計算複雜度高，本實作僅在抽樣後的正常交易上訓練 (novelty=True) 以兼顧速度。
"""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
from sklearn.neighbors import LocalOutlierFactor

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.utils import execute_experiment, predict_outlier_detector, sample_normal_train


def fit_predict(
    X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """只以正常交易抽樣訓練 LOF (novelty=True)，再對測試集進行新穎度偵測。"""
    X_normal = sample_normal_train(X_train, y_train, max_samples=30_000, random_state=42)
    model = LocalOutlierFactor(
        n_neighbors=20,
        contamination=0.002,
        novelty=True,
        n_jobs=-1,
    )
    model.fit(X_normal)
    return predict_outlier_detector(model, X_test)


def run(data=None) -> dict[str, object]:
    """執行 Local Outlier Factor 實驗並回傳評估指標。"""
    return execute_experiment(
        model_name="02_LocalOutlierFactor",
        category="非監督式異常偵測",
        fit_predict_fn=fit_predict,
        data=data,
    )


if __name__ == "__main__":
    run()
