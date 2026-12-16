"""04. Elliptic Envelope（橢圓包絡 / 穩健協方差）異常偵測模型。

原理說明：
- 假設正常交易特徵服從多變量常態分布（高斯分布），利用穩健協方差估計（MCD）計算中心與形狀。
- 透過馬氏距離（Mahalanobis Distance）衡量每筆交易偏離中心的程度，越遠則越異常。
- 優點：推論極快、數學意義明確，且因 creditcard.csv 的 V1~V28 為 PCA 特徵，常態性假設有一定效果。
- 缺點：若資料為多峰分布或嚴重偏態，單一橢圓邊界效果會下降。
"""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
from sklearn.covariance import EllipticEnvelope

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.utils import execute_experiment, predict_outlier_detector, sample_normal_train


def fit_predict(
    X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """在抽樣正常交易上擬合穩健協方差橢圓包絡並評估測試集。"""
    X_normal = sample_normal_train(X_train, y_train, max_samples=50_000, random_state=42)
    model = EllipticEnvelope(contamination=0.002, support_fraction=0.9, random_state=42)
    model.fit(X_normal)
    return predict_outlier_detector(model, X_test)


def run(data=None) -> dict[str, object]:
    """執行 Elliptic Envelope 實驗並回傳評估指標。"""
    return execute_experiment(
        model_name="04_EllipticEnvelope",
        category="非監督式異常偵測",
        fit_predict_fn=fit_predict,
        data=data,
    )


if __name__ == "__main__":
    run()
