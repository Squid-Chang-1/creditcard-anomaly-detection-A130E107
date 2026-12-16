"""一次執行全部 10 支信用卡異常偵測演算法並產出比較報表與圖表。"""

from __future__ import annotations

import importlib
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from src.utils import PROJECT_ROOT, load_and_split_data

RESULTS_DIR = PROJECT_ROOT / "results"
MODELS_DIR = PROJECT_ROOT / "models"


def save_comparison_chart(df: pd.DataFrame, output_path: Path) -> None:
    """繪製 10 個模型的 PR-AUC 與 ROC-AUC 水平長條比較圖。"""
    plot_df = df.sort_values("pr_auc", ascending=True)
    y_pos = range(len(plot_df))

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh([y - 0.18 for y in y_pos], plot_df["pr_auc"], height=0.35, label="PR-AUC", color="#2563eb")
    ax.barh([y + 0.18 for y in y_pos], plot_df["roc_auc"], height=0.35, label="ROC-AUC", color="#94a3b8")
    ax.set_yticks(list(y_pos))
    ax.set_yticklabels(plot_df["model"])
    ax.set_xlim(0, 1.05)
    ax.set_xlabel("Score")
    ax.set_title("Credit Card Anomaly Detection - 10 Models Benchmark")
    ax.legend(loc="lower right")
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    plt.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def main() -> None:
    """載入資料一次，依序執行 models/ 下所有模型腳本並輸出統計比較結果。"""
    print("正在讀取與切分 creditcard.csv ...")
    data = load_and_split_data()

    model_files = sorted(
        path for path in MODELS_DIR.glob("[0-9][0-9]_*.py") if path.is_file()
    )
    results: list[dict[str, object]] = []
    for model_file in model_files:
        module = importlib.import_module(f"models.{model_file.stem}")
        results.append(module.run(data=data))

    df = pd.DataFrame(results).sort_values("pr_auc", ascending=False).reset_index(drop=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = RESULTS_DIR / "model_comparison.csv"
    chart_path = RESULTS_DIR / "model_comparison.png"

    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    save_comparison_chart(df, chart_path)

    print("\n================ 10 支演算法綜合比較（依 PR-AUC 排序） ================")
    print(df[["model", "category", "pr_auc", "roc_auc", "precision", "recall", "f1", "seconds"]].to_string(index=False))
    print(f"\n報表已儲存至: {csv_path}")
    print(f"圖表已儲存至: {chart_path}")


if __name__ == "__main__":
    main()
