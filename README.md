# creditcard-anomaly-detection - A130E107

信用卡異常偵測模型與 10 支演算法測試專案（資料集：`creditcard.csv`，共 284,807 筆交易，其中詐欺樣本 492 筆、約 0.17%）。

## 專案結構

```text
D:\A130E107
├── data/
│   └── creditcard.csv                # 原始資料集（已由 .gitignore 排除不上傳）
├── models/
│   ├── 01_isolation_forest.py        # 01. 孤立森林（非監督式）
│   ├── 02_local_outlier_factor.py    # 02. 局部異常因子 LOF（非監督式）
│   ├── 03_one_class_svm.py           # 03. 單類別支持向量機（非監督式）
│   ├── 04_elliptic_envelope.py       # 04. 橢圓包絡 / 穩健協方差（非監督式）
│   ├── 05_pytorch_autoencoder.py     # 05. PyTorch 深度自編碼器（深度學習）
│   ├── 06_logistic_regression.py     # 06. 邏輯斯迴歸（監督式基線）
│   ├── 07_decision_tree.py           # 07. 決策樹（監督式）
│   ├── 08_random_forest.py           # 08. 隨機森林（監督式集成）
│   ├── 09_xgboost.py                 # 09. XGBoost（監督式梯度提升）
│   └── 10_lightgbm_smote.py          # 10. LightGBM + SMOTE 過採樣
├── src/
│   └── utils.py                      # 資料讀取、分層切分、StandardScaler 與統一評估指標
├── results/
│   ├── model_comparison.csv          # 10 支模型實測指標報表
│   └── model_comparison.png          # PR-AUC / ROC-AUC 視覺化比較圖
├── slides/
│   └── creditcard_anomaly_detection.pptx  # 10 支演算法說明與實測簡報 (8 頁)
├── logs/
│   └── 20261216_session.log          # 今日指令、執行紀錄與完整程式碼 LOG 檔
├── setup.ps1                         # 學校電腦／新環境一鍵重建腳本 (PowerShell)
├── generate_slides.py                # 產出 PowerPoint 簡報腳本
├── run_all.py                        # 一鍵依序執行全部 10 支模型並輸出比較結果
├── requirements-fast.txt             # 輕量極速版套件清單（約 30 秒安裝）
├── requirements.txt                  # 完整版套件清單（含 PyTorch/Jupyter/PPTX）
└── README.md
```

---

## 環境建置與執行方式

### 1. 建立環境與資料集
在學校電腦或還原後的新環境，可直接執行一鍵建置腳本：
```powershell
# 預設：檢查安裝 VS Code / Node.js / gh / Codex CLI + 輕量極速版套件 (約 30 秒)
powershell -ExecutionPolicy Bypass -File .\setup.ps1

# 完整版：包含 PyTorch Autoencoder、Jupyter 與簡報生成套件
powershell -ExecutionPolicy Bypass -File .\setup.ps1 -Full
```
或者手動建立虛擬環境：
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
請將 `creditcard.csv` 放置於 `data/creditcard.csv`（因檔案約 150.8 MB 超過 GitHub 100 MB 限制，故不上傳至遠端）。

### 2. 執行單支演算法或全部測試
```powershell
# 執行單支模型（可任選 01 ~ 10）
.\.venv\Scripts\python.exe models\01_isolation_forest.py
.\.venv\Scripts\python.exe models\09_xgboost.py

# 一鍵跑完全部 10 支模型並產出比較報表與圖表
.\.venv\Scripts\python.exe run_all.py

# 重新生成 PowerPoint 簡報
.\.venv\Scripts\python.exe generate_slides.py
```

---

## 10 支演算法模型說明

### 一、非監督式／深度學習異常偵測（不依賴詐欺標籤訓練）

1. **Isolation Forest（孤立森林）** — [`models/01_isolation_forest.py`](models/01_isolation_forest.py)
   - **原理**：用隨機特徵與隨機切分點建樹，少數異常交易通常只需較短路徑就能被孤立。
   - **特點**：運算極快、對大量高維資料友善，但對局部密度差異較不敏感。

2. **Local Outlier Factor (LOF，局部異常因子)** — [`models/02_local_outlier_factor.py`](models/02_local_outlier_factor.py)
   - **原理**：比較交易與其 $K$ 個最近鄰居的局部密度；若周圍明顯較稀疏則判定為異常（以抽樣正常交易訓練 `novelty=True`）。
   - **特點**：擅長捕捉局部異常群聚，本次實測在非監督模型中 PR-AUC 最高（0.5391）。

3. **One-Class SVM（單類別支持向量機）** — [`models/03_one_class_svm.py`](models/03_one_class_svm.py)
   - **原理**：透過 RBF 核函數在正常交易資料周圍學習緊緻邊界，超出邊界視為異常（訓練集抽樣 15,000 筆正常交易加速）。
   - **特點**：召回率高（0.8673），但容易將邊界正常交易誤判為異常，精準率較低。

4. **Elliptic Envelope（橢圓包絡 / 穩健協方差）** — [`models/04_elliptic_envelope.py`](models/04_elliptic_envelope.py)
   - **原理**：假設正常交易服從多變量常態分布，利用馬氏距離衡量樣本偏離群體中心的程度。
   - **特點**：數學直觀、推論快，但若正常資料非單峰高斯分布則容易失準。

5. **PyTorch Autoencoder（深度自編碼器）** — [`models/05_pytorch_autoencoder.py`](models/05_pytorch_autoencoder.py)
   - **原理**：僅以正常交易訓練 `30 -> 16 -> 8 -> 16 -> 30` 對稱神經網路重建特徵；異常交易因未學過其模式而產生較高的重建誤差（MSE）。
   - **特點**：能捕捉非線性特徵關聯，不需詐欺標籤即可運作。

### 二、監督式二元分類（使用真實標籤 + 類別不平衡處理）

6. **Logistic Regression（邏輯斯迴歸）** — [`models/06_logistic_regression.py`](models/06_logistic_regression.py)
   - **原理**：線性加權結合 Sigmoid 輸出機率，搭配 `class_weight="balanced"` 放大少數詐欺樣本的損失權重。
   - **特點**：極快（<1 秒）、高召回率（0.9184），適合作為監督式實驗基線，但線性邊界容易產生較多誤報。

7. **Decision Tree（決策樹）** — [`models/07_decision_tree.py`](models/07_decision_tree.py)
   - **原理**：尋找最具區分力的特徵切分條件形成規則樹，限制深度 `max_depth=8` 與 `class_weight="balanced"`。
   - **特點**：規則直觀好解釋，但單棵樹穩定度與泛化能力不如集成模型。

8. **Random Forest（隨機森林）** — [`models/08_random_forest.py`](models/08_random_forest.py)
   - **原理**：以 Bagging + 隨機特徵子集同時訓練 150 棵決策樹並投票，使用 `class_weight="balanced_subsample"`。
   - **特點**：大幅抑制過擬合，Precision（0.8387）與 F1（0.8168）表現非常出色。

9. **XGBoost（極限梯度提升樹）** — [`models/09_xgboost.py`](models/09_xgboost.py)
   - **原理**：逐棵修正殘差的梯度提升樹，透過 `scale_pos_weight` 直接補償正負樣本比例差異。
   - **特點**：本次實測整體表現最佳（PR-AUC **0.8762**、ROC-AUC **0.9800**、F1 **0.8137**），且僅耗時約 5.5 秒。

10. **LightGBM + SMOTE（輕量梯度提升樹 + 過採樣）** — [`models/10_lightgbm_smote.py`](models/10_lightgbm_smote.py)
    - **原理**：僅在訓練集使用 SMOTE 在少數詐欺樣本間內插合成樣本（測試集保持原始真實比例），再以高速直方圖模型 LightGBM 訓練。
    - **特點**：在維持高 PR-AUC（0.8569）同時進一步提高召回率（0.8673），且訓練速度極快（約 3.9 秒）。

---

## 實測比較結果（測試集 56,962 筆，詐欺 98 筆）

| 排名 | 模型 | 類別 | PR-AUC | ROC-AUC | Precision | Recall | F1 | 耗時 (s) |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1 | `09_XGBoost` | 監督式分類模型 | **0.8762** | **0.9800** | 0.7830 | 0.8469 | 0.8137 | 5.49 |
| 2 | `10_LightGBM_SMOTE` | 監督式分類 + 過採樣 | 0.8569 | 0.9777 | 0.7203 | 0.8673 | 0.7870 | 3.93 |
| 3 | `08_RandomForest` | 監督式分類模型 | 0.8455 | 0.9685 | **0.8387** | 0.7959 | **0.8168** | 48.71 |
| 4 | `06_LogisticRegression` | 監督式分類模型 | 0.7190 | 0.9721 | 0.0610 | **0.9184** | 0.1144 | **0.94** |
| 5 | `02_LocalOutlierFactor` | 非監督式異常偵測 | 0.5391 | 0.9583 | 0.4162 | 0.7857 | 0.5442 | 8.39 |
| 6 | `07_DecisionTree` | 監督式分類模型 | 0.4750 | 0.9075 | 0.0693 | 0.8265 | 0.1279 | 9.41 |
| 7 | `03_OneClassSVM` | 非監督式異常偵測 | 0.2868 | 0.9566 | 0.0421 | 0.8673 | 0.0804 | 6.35 |
| 8 | `05_PyTorchAutoencoder` | 深度學習異常偵測 | 0.2495 | 0.9617 | 0.2659 | 0.4694 | 0.3395 | 8.31 |
| 9 | `01_IsolationForest` | 非監督式異常偵測 | 0.1717 | 0.9539 | 0.2712 | 0.3265 | 0.2963 | 3.30 |
| 10 | `04_EllipticEnvelope` | 非監督式異常偵測 | 0.1513 | 0.9489 | 0.1806 | 0.2857 | 0.2213 | 14.93 |

![10 Models Benchmark](results/model_comparison.png)

> **指標判讀重點**：信用卡詐欺樣本僅占 0.17%，幾乎所有模型的 `ROC-AUC` 都在 0.90 以上；在極度類別不平衡任務中，**`PR-AUC` 與 `F1`** 更能真實反映模型「抓出詐欺而不至於大量誤殺正常交易」的實用性。
