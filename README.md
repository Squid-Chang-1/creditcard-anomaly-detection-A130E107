# creditcard-anomaly-detection - A130E107

信用卡異常偵測模型與演算法測試專案（資料集：`creditcard.csv`）。

## 環境需求

- Python 3.10+
- 虛擬環境與套件安裝：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 資料集準備

因 `creditcard.csv`（約 150.8 MB）超過 GitHub 單檔 100 MB 上限，本儲存庫已透過 `.gitignore` 排除原始資料檔。
請將 `creditcard.csv` 放置於本專案的 `data/creditcard.csv`。
