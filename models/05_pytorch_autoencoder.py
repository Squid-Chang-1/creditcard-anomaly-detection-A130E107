"""05. PyTorch Autoencoder（深度自編碼器）異常偵測模型。

原理說明：
- 僅使用「正常交易」訓練一個對稱的神經網路（編碼器壓縮至低維瓶頸層，解碼器再還原回原始維度）。
- 網路學會如何精準重建正常交易的結構；遇到未見過的異常詐欺交易時，重建誤差 (MSE) 會明顯偏高。
- 本實作以正常訓練集 MSE 的 99.8% 分位數作為異常判定閾值，並直接以 MSE 作為異常分數。
- 優點：可捕捉複雜的非線性特徵關聯，不依賴詐欺標籤。
- 缺點：訓練時間比傳統統計方法長，且需要調整網路架構與閾值。
"""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.utils import execute_experiment, sample_normal_train


class FraudAutoencoder(nn.Module):
    """對稱式多層感知器自編碼器 (30 -> 16 -> 8 -> 16 -> 30)。"""

    def __init__(self, input_dim: int) -> None:
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 16),
            nn.ReLU(),
            nn.Linear(16, 8),
            nn.ReLU(),
        )
        self.decoder = nn.Sequential(
            nn.Linear(8, 16),
            nn.ReLU(),
            nn.Linear(16, input_dim),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.decoder(self.encoder(x))


def _reconstruction_mse(model: FraudAutoencoder, features: np.ndarray) -> np.ndarray:
    """批次計算每筆樣本的重建均方誤差 (MSE)。"""
    model.eval()
    scores: list[np.ndarray] = []
    tensor_x = torch.from_numpy(features)
    with torch.no_grad():
        for start in range(0, len(features), 4096):
            batch = tensor_x[start : start + 4096]
            recon = model(batch)
            mse = torch.mean((batch - recon) ** 2, dim=1)
            scores.append(mse.numpy())
    return np.concatenate(scores)


def fit_predict(
    X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """僅以正常交易訓練 Autoencoder 8 個 epoch，並以重建 MSE 判定異常。"""
    torch.manual_seed(42)
    X_normal = sample_normal_train(X_train, y_train, max_samples=100_000, random_state=42)

    model = FraudAutoencoder(input_dim=X_normal.shape[1])
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    criterion = nn.MSELoss()
    loader = DataLoader(TensorDataset(torch.from_numpy(X_normal)), batch_size=512, shuffle=True)

    model.train()
    for _ in range(8):
        for (batch_x,) in loader:
            optimizer.zero_grad()
            loss = criterion(model(batch_x), batch_x)
            loss.backward()
            optimizer.step()

    train_scores = _reconstruction_mse(model, X_normal)
    threshold = float(np.quantile(train_scores, 0.998))
    test_scores = _reconstruction_mse(model, X_test)
    y_pred = (test_scores > threshold).astype(np.int64)
    return y_pred, test_scores


def run(data=None) -> dict[str, object]:
    """執行 PyTorch Autoencoder 實驗並回傳評估指標。"""
    return execute_experiment(
        model_name="05_PyTorchAutoencoder",
        category="深度學習異常偵測",
        fit_predict_fn=fit_predict,
        data=data,
    )


if __name__ == "__main__":
    run()
