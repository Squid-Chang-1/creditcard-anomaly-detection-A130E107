"""10. LightGBM + SMOTE（輕量梯度提升樹 + 合成少數過採樣）監督式分類模型。

原理說明：
- 先僅在訓練集上使用 SMOTE（Synthetic Minority Over-sampling Technique）在少數詐欺樣本之間內插合成新樣本，
  使訓練資料不再極端失衡（測試集保持原始真實比例不變，絕不對測試集做 SMOTE）。
- 再以直方圖加速的 LightGBM 訓練梯度提升樹進行分類。
- 優點：結合資料採樣與高速 Boosting，能顯著提升少數異常類別的召回率 (Recall)。
- 缺點：過度合成可能使模型對邊界正常樣本產生較多誤報 (FP)，需留意 sampling_strategy 比例。
"""

from __future__ import annotations

from pathlib import Path
import sys

from imblearn.over_sampling import SMOTE
from lightgbm import LGBMClassifier
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.utils import execute_experiment, predict_binary_classifier


def fit_predict(
    X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """僅在訓練集使用 SMOTE 適度過採樣（詐欺:正常 = 1:10）後訓練 LightGBM。"""
    smote = SMOTE(sampling_strategy=0.1, random_state=42)
    X_resampled, y_resampled = smote.fit_resample(X_train, y_train)

    model = LGBMClassifier(
        n_estimators=200,
        learning_rate=0.05,
        num_leaves=31,
        random_state=42,
        n_jobs=-1,
        verbose=-1,
    )
    model.fit(X_resampled, y_resampled)
    return predict_binary_classifier(model, X_test)


def run(data=None) -> dict[str, object]:
    """執行 LightGBM + SMOTE 實驗並回傳評估指標。"""
    return execute_experiment(
        model_name="10_LightGBM_SMOTE",
        category="監督式分類 + 過採樣",
        fit_predict_fn=fit_predict,
        data=data,
    )


if __name__ == "__main__":
    run()
