"""03. One-Class SVM（單類別支持向量機）異常偵測模型。

原理說明：
- 在高維特徵空間中（透過 RBF 核函數）學習一個緊緻的邊界，把絕大多數正常交易包起來。
- 落在邊界之外的新交易，會被判定為異常（負距離）。
- 優點：適合邊界形狀非線性、僅有單一正常類別樣本的情境。
- 缺點：核函數訓練時間隨樣本數呈平方到立方成長，因此訓練集取樣 15,000 筆正常交易訓練。
"""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
from sklearn.svm import OneClassSVM

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.utils import execute_experiment, predict_outlier_detector, sample_normal_train


def fit_predict(
    X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """以抽樣正常交易訓練 RBF 核 One-Class SVM（nu=0.005）並預測測試集。"""
    X_normal = sample_normal_train(X_train, y_train, max_samples=15_000, random_state=42)
    model = OneClassSVM(kernel="rbf", gamma="scale", nu=0.005)
    model.fit(X_normal)
    return predict_outlier_detector(model, X_test)


def run(data=None) -> dict[str, object]:
    """執行 One-Class SVM 實驗並回傳評估指標。"""
    return execute_experiment(
        model_name="03_OneClassSVM",
        category="非監督式異常偵測",
        fit_predict_fn=fit_predict,
        data=data,
    )


if __name__ == "__main__":
    run()
