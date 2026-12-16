"""產出信用卡異常偵測 10 支演算法比較簡報 (PowerPoint .pptx)。"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from src.utils import PROJECT_ROOT

SLIDE_WIDTH = Inches(13.333)
SLIDE_HEIGHT = Inches(7.5)
FONT_NAME = "Microsoft JhengHei"

COLOR_NAVY = RGBColor(15, 23, 42)
COLOR_BLUE = RGBColor(37, 99, 235)
COLOR_TEAL = RGBColor(13, 148, 136)
COLOR_SLATE = RGBColor(71, 85, 105)
COLOR_BG = RGBColor(248, 250, 252)
COLOR_WHITE = RGBColor(255, 255, 255)
COLOR_BORDER = RGBColor(203, 213, 225)
COLOR_BADGE_BG = RGBColor(219, 234, 254)
COLOR_GREEN_BG = RGBColor(204, 251, 241)
COLOR_HIGHLIGHT = RGBColor(239, 246, 255)


def _set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_textbox(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    font_size: int = 14,
    bold: bool = False,
    color: RGBColor = COLOR_NAVY,
    align: PP_ALIGN = PP_ALIGN.LEFT,
) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for idx, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(4)
        run = p.add_run()
        run.text = line
        run.font.name = FONT_NAME
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.color.rgb = color


def _add_header(slide, title: str, subtitle: str, page_num: int) -> None:
    _set_bg(slide, COLOR_BG)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_WIDTH, Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = COLOR_BLUE
    bar.line.fill.background()

    _add_textbox(slide, 0.65, 0.32, 10.8, 0.5, title, font_size=24, bold=True, color=COLOR_NAVY)
    _add_textbox(slide, 0.65, 0.85, 11.5, 0.35, subtitle, font_size=13, color=COLOR_SLATE)
    _add_textbox(
        slide, 12.1, 0.38, 0.65, 0.35, f"{page_num} / 8", font_size=12, color=COLOR_SLATE, align=PP_ALIGN.RIGHT
    )


def _add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    badge: str,
    lines: list[str],
    accent: RGBColor = COLOR_BLUE,
    badge_bg: RGBColor = COLOR_BADGE_BG,
) -> None:
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = COLOR_WHITE
    card.line.color.rgb = COLOR_BORDER
    card.line.width = Pt(1)

    stripe = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.14), Inches(0.08), Inches(height - 0.28)
    )
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent
    stripe.line.fill.background()

    badge_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left + 0.24), Inches(top + 0.18), Inches(width - 0.44), Inches(0.32)
    )
    badge_box.adjustments[0] = 0.2
    badge_box.fill.solid()
    badge_box.fill.fore_color.rgb = badge_bg
    badge_box.line.fill.background()
    _add_textbox(
        slide, left + 0.32, top + 0.21, width - 0.6, 0.28, badge, font_size=11, bold=True, color=accent
    )

    _add_textbox(slide, left + 0.24, top + 0.58, width - 0.42, 0.4, title, font_size=16, bold=True, color=COLOR_NAVY)
    _add_textbox(
        slide,
        left + 0.24,
        top + 1.02,
        width - 0.42,
        height - 1.15,
        "\n".join(lines),
        font_size=12.5,
        color=COLOR_SLATE,
    )


def build_title_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(slide, COLOR_NAVY)

    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(1.5), Inches(1.2), Inches(0.08))
    accent.fill.solid()
    accent.fill.fore_color.rgb = COLOR_BLUE
    accent.line.fill.background()

    _add_textbox(
        slide, 0.9, 1.85, 11.4, 1.3, "信用卡異常偵測模型與\n10 支演算法實測比較", font_size=38, bold=True, color=COLOR_WHITE
    )
    _add_textbox(
        slide,
        0.9,
        3.85,
        11.2,
        0.8,
        "資料集：creditcard.csv（284,807 筆交易｜詐欺樣本 492 筆，占比 0.17%）\n涵蓋 5 支非監督／深度學習模型與 5 支監督式不平衡分類模型",
        font_size=16,
        color=RGBColor(203, 213, 225),
    )
    _add_textbox(
        slide,
        0.9,
        6.35,
        11.4,
        0.5,
        "專案代號：A130E107  |  GitHub：Squid-Chang-1/creditcard-anomaly-detection-A130E107",
        font_size=13,
        color=RGBColor(148, 163, 184),
    )


def build_background_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_header(slide, "資料集特性與實驗設計", "為何信用卡詐欺偵測不能只看準確率 (Accuracy)？", 2)

    _add_card(
        slide,
        0.65,
        1.45,
        5.85,
        2.6,
        "1. 資料集結構與極度不平衡",
        "Dataset Overview",
        [
            "• 總交易筆數：284,807 筆（無缺漏值），共 30 個特徵 + 1 個標籤。",
            "• 特徵組成：Time（秒數）、V1~V28（PCA 降維匿名特徵）、Amount（金額）。",
            "• 類別分布：正常 284,315 筆 (99.83%) vs 詐欺 492 筆 (0.17%)。",
            "• 陷阱：若模型全猜「正常」，Accuracy 仍有 99.83%，卻一筆詐欺都抓不到。",
        ],
        accent=COLOR_BLUE,
    )
    _add_card(
        slide,
        6.8,
        1.45,
        5.88,
        2.6,
        "2. 嚴謹切分與防資料洩漏",
        "Experimental Protocol",
        [
            "• 分層抽樣 (Stratified Split)：80% 訓練集、20% 測試集（測試集 56,962 筆、詐欺 98 筆）。",
            "• 標準化處理：StandardScaler 僅以訓練集擬合，再轉換測試集，避免資料洩漏。",
            "• 過採樣隔離：SMOTE 僅在訓練集執行，測試集維持真實 0.17% 詐欺比例。",
        ],
        accent=COLOR_TEAL,
        badge_bg=COLOR_GREEN_BG,
    )
    _add_card(
        slide,
        0.65,
        4.3,
        12.03,
        2.65,
        "3. 核心評估指標判讀（為何以 PR-AUC 為主）",
        "Evaluation Metrics",
        [
            "• PR-AUC（精準率-召回率曲線下面積）：對極少數正樣本極度敏感，最能反映模型在「抓出詐欺 (Recall)」與「避免誤報擾民 (Precision)」之間的真實實力。",
            "• ROC-AUC：衡量整體排序能力，但因正常樣本基數過大，幾乎所有模型都在 0.90 以上，鑑別度不如 PR-AUC。",
            "• F1-Score：Precision 與 Recall 的調和平均數，適合直接比較二元分類的實戰平衡點。",
        ],
        accent=COLOR_NAVY,
    )


def build_overview_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_header(slide, "10 支演算法全景圖", "橫跨兩大建模策略：無標籤異常偵測 vs 有標籤不平衡分類", 3)

    _add_card(
        slide,
        0.65,
        1.45,
        5.85,
        5.45,
        "流派 A：非監督式／深度學習異常偵測 (01–05)",
        "不依賴詐欺標籤｜學習正常交易結構",
        [
            "適用場景：冷啟動初期、詐欺手法不斷演變、缺乏大量標記資料。",
            "",
            "• 01. Isolation Forest（孤立森林）：隨機切分隔離離群樣本。",
            "• 02. Local Outlier Factor (LOF)：比較鄰居局部密度抓稀疏點。",
            "• 03. One-Class SVM：用 RBF 核包圍正常交易邊界。",
            "• 04. Elliptic Envelope：多變量常態假設 + 馬氏距離。",
            "• 05. PyTorch Autoencoder：神經網路重建正常交易，以誤差 MSE 判異常。",
        ],
        accent=COLOR_TEAL,
        badge_bg=COLOR_GREEN_BG,
    )
    _add_card(
        slide,
        6.8,
        1.45,
        5.88,
        5.45,
        "流派 B：監督式二元分類模型 (06–10)",
        "使用歷史標籤｜結合類別權重或 SMOTE",
        [
            "適用場景：已累積歷史詐欺標記資料，追求最高精準度與低誤報率。",
            "",
            "• 06. Logistic Regression：線性基線 + balanced 類別權重。",
            "• 07. Decision Tree：可解釋規則切分 + 深度限制防過擬合。",
            "• 08. Random Forest：150 棵樹 Bagging 集成穩定判別。",
            "• 09. XGBoost：梯度提升 + scale_pos_weight 補償不平衡。",
            "• 10. LightGBM + SMOTE：訓練集過採樣搭配高速直方圖提升樹。",
        ],
        accent=COLOR_BLUE,
    )


def build_unsupervised_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_header(slide, "非監督式異常偵測模型 (01–04)", "以統計、距離與密度為核心的四種經典異常偵測演算法", 4)

    cards = [
        (
            0.65,
            1.45,
            "01. Isolation Forest（孤立森林）",
            "樹狀隔離｜PR-AUC 0.1717｜耗時 3.30s",
            [
                "• 核心原理：隨機選特徵與切分點建樹，異常點越少見、樹路徑越短。",
                "• 優點：時間複雜度低、可處理大量高維資料。",
                "• 缺點：對局部群聚密度差異較不敏感。",
            ],
        ),
        (
            6.8,
            1.45,
            "02. Local Outlier Factor（LOF）",
            "局部密度｜PR-AUC 0.5391（非監督最佳）",
            [
                "• 核心原理：比較交易與 K 個鄰居的局部密度，稀疏處即異常。",
                "• 優點：非監督模型中效果最好，Recall 達 78.6%、F1 達 0.5442。",
                "• 缺點：KNN 推論較耗時，訓練需抽樣正常樣本 (30,000 筆)。",
            ],
        ),
        (
            0.65,
            4.3,
            "03. One-Class SVM（單類別支持向量機）",
            "核邊界｜Recall 86.7%｜PR-AUC 0.2868",
            [
                "• 核心原理：以 RBF 核在正常交易周圍畫出緊緻邊界，界外為異常。",
                "• 優點：能學習非線性邊界，本次抓出最多非監督詐欺 (85/98 筆)。",
                "• 缺點：訓練複雜度高需抽樣 (15,000 筆)，且誤報率較高。",
            ],
        ),
        (
            6.8,
            4.3,
            "04. Elliptic Envelope（橢圓包絡）",
            "高斯分布｜PR-AUC 0.1513｜耗時 14.93s",
            [
                "• 核心原理：假設正常資料呈多變量高斯分布，用馬氏距離抓離群點。",
                "• 優點：數學意義明確、推論速度快。",
                "• 缺點：若正常交易為多峰或偏態分布，單一橢圓邊界效果有限。",
            ],
        ),
    ]
    for left, top, title, badge, lines in cards:
        _add_card(slide, left, top, 5.85, 2.65, title, badge, lines, accent=COLOR_TEAL, badge_bg=COLOR_GREEN_BG)


def build_mid_models_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_header(slide, "深度學習與線性／單樹基線 (05–07)", "從神經網路重建誤差到可解釋的監督式基礎模型", 5)

    cards = [
        (
            "05. PyTorch Autoencoder",
            "深度學習異常偵測｜ROC-AUC 0.9617",
            COLOR_TEAL,
            COLOR_GREEN_BG,
            [
                "• 架構：30 → 16 → 8 → 16 → 30 對稱自編碼器，只用正常交易訓練 8 epoch。",
                "• 原理：正常交易能被精準還原，異常交易會產生高重建誤差 (MSE)。",
                "• 實測：PR-AUC 0.2495、Recall 46.9%，不需詐欺標籤即可運作。",
            ],
        ),
        (
            "06. Logistic Regression",
            "監督式線性基線｜Recall 91.8%｜0.94s",
            COLOR_BLUE,
            COLOR_BADGE_BG,
            [
                "• 架構：線性加權 + Sigmoid，設定 class_weight='balanced'。",
                "• 原理：放大少數詐欺誤差權重，作為速度最快的基準線。",
                "• 實測：PR-AUC 0.7190、全場最高召回率 91.8% (90/98)，但誤報較多。",
            ],
        ),
        (
            "07. Decision Tree",
            "監督式單樹模型｜PR-AUC 0.4750",
            COLOR_BLUE,
            COLOR_BADGE_BG,
            [
                "• 架構：限制 max_depth=8、min_samples_leaf=5 並平衡類別權重。",
                "• 原理：透過層層條件切分產生人眼可讀的判斷規則。",
                "• 實測：Recall 82.7%，但單棵樹容易過度切分造成誤報，F1 為 0.1279。",
            ],
        ),
    ]
    for idx, (title, badge, accent, badge_bg, lines) in enumerate(cards):
        _add_card(slide, 0.65 + idx * 4.1, 1.45, 3.85, 5.45, title, badge, lines, accent=accent, badge_bg=badge_bg)


def build_ensemble_models_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_header(slide, "集成樹與過採樣進階模型 (08–10)", "本資料集實測表現最強的三支主力模型", 6)

    cards = [
        (
            "08. Random Forest",
            "Precision 83.9% & F1 0.8168 雙冠",
            [
                "• 架構：150 棵決策樹 Bagging 集成，搭配 balanced_subsample。",
                "• 優勢：大幅降低單棵樹方差，誤報僅 15 筆 (FP=15) 為全場最少。",
                "• 實測：PR-AUC 0.8455、Recall 79.6%，適合不希望頻繁打擾正常客戶的風控。",
            ],
        ),
        (
            "09. XGBoost（綜合冠軍）",
            "PR-AUC 0.8762 & ROC-AUC 0.9800 第一",
            [
                "• 架構：200 棵梯度提升樹 + scale_pos_weight 補償正負樣本比。",
                "• 優勢：逐棵修正殘差並具備正則化，兼具極高精度與僅 5.49s 的速度。",
                "• 實測：PR-AUC 0.8762、Recall 84.7%、F1 0.8137，綜合表現最佳。",
            ],
        ),
        (
            "10. LightGBM + SMOTE",
            "PR-AUC 0.8569 第二｜耗時 3.93s",
            [
                "• 架構：僅對訓練集用 SMOTE 過採樣（1:10），再以直方圖 LightGBM 訓練。",
                "• 優勢：透過合成少數詐欺樣本補足特徵邊界，明顯拉高召回率。",
                "• 實測：Recall 達 86.7% (85/98)、F1 0.7870，兼顧速度與高檢出率。",
            ],
        ),
    ]
    for idx, (title, badge, lines) in enumerate(cards):
        _add_card(slide, 0.65 + idx * 4.1, 1.45, 3.85, 5.45, title, badge, lines, accent=COLOR_BLUE)


def build_table_slide(prs: Presentation, df: pd.DataFrame) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_header(slide, "10 支演算法實測數據總表", "測試集 56,962 筆（詐欺 98 筆），依 PR-AUC 由高到低排序", 7)

    cols = ["排名", "模型名稱", "類別", "PR-AUC", "ROC-AUC", "Precision", "Recall", "F1", "耗時(s)"]
    rows = len(df) + 1
    table_shape = slide.shapes.add_table(rows, len(cols), Inches(0.65), Inches(1.45), Inches(12.03), Inches(5.4))
    table = table_shape.table

    widths = [0.65, 2.55, 2.1, 1.1, 1.15, 1.15, 1.1, 1.1, 1.13]
    for idx, w in enumerate(widths):
        table.columns[idx].width = Inches(w)

    for col_idx, col_name in enumerate(cols):
        cell = table.cell(0, col_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_NAVY
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if col_idx not in (1, 2) else PP_ALIGN.LEFT
        run = p.add_run()
        run.text = col_name
        run.font.name = FONT_NAME
        run.font.size = Pt(12)
        run.font.bold = True
        run.font.color.rgb = COLOR_WHITE

    for r_idx, row in df.iterrows():
        values = [
            str(r_idx + 1),
            str(row["model"]),
            str(row["category"]),
            f"{row['pr_auc']:.4f}",
            f"{row['roc_auc']:.4f}",
            f"{row['precision']:.4f}",
            f"{row['recall']:.4f}",
            f"{row['f1']:.4f}",
            f"{row['seconds']:.2f}",
        ]
        bg = COLOR_HIGHLIGHT if r_idx < 3 else COLOR_WHITE
        for c_idx, val in enumerate(values):
            cell = table.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c_idx not in (1, 2) else PP_ALIGN.LEFT
            run = p.add_run()
            run.text = val
            run.font.name = FONT_NAME
            run.font.size = Pt(11.5)
            run.font.bold = r_idx == 0 and c_idx in (1, 3)
            run.font.color.rgb = COLOR_NAVY


def build_conclusion_slide(prs: Presentation, chart_path: Path) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_header(slide, "視覺化比較與實務選型建議", "依不同業務階段與風控目標選擇最適合的模型", 8)

    if chart_path.exists():
        slide.shapes.add_picture(str(chart_path), Inches(0.65), Inches(1.45), width=Inches(7.35))

    _add_card(
        slide,
        8.2,
        1.45,
        4.48,
        5.35,
        "實務模型選型建議",
        "Key Takeaways",
        [
            "1. 綜合能力與線上推論首選：",
            "   → 09_XGBoost（PR-AUC 0.8762，耗時 5.5s）",
            "",
            "2. 要求最低誤報（少打擾正常用戶）：",
            "   → 08_RandomForest（Precision 83.9%，僅誤報 15 筆）",
            "",
            "3. 寧可多攔截不錯放（高召回）：",
            "   → 10_LightGBM_SMOTE（Recall 86.7%，3.9s）",
            "",
            "4. 完全無詐欺標籤（冷啟動異常偵測）：",
            "   → 02_LocalOutlierFactor（PR-AUC 0.5391）或",
            "     05_PyTorchAutoencoder（ROC-AUC 0.9617）",
        ],
        accent=COLOR_BLUE,
    )


def main() -> None:
    csv_path = PROJECT_ROOT / "results" / "model_comparison.csv"
    chart_path = PROJECT_ROOT / "results" / "model_comparison.png"
    output_path = PROJECT_ROOT / "slides" / "creditcard_anomaly_detection.pptx"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(csv_path).sort_values("pr_auc", ascending=False).reset_index(drop=True)

    prs = Presentation()
    prs.slide_width = SLIDE_WIDTH
    prs.slide_height = SLIDE_HEIGHT

    build_title_slide(prs)
    build_background_slide(prs)
    build_overview_slide(prs)
    build_unsupervised_slide(prs)
    build_mid_models_slide(prs)
    build_ensemble_models_slide(prs)
    build_table_slide(prs, df)
    build_conclusion_slide(prs, chart_path)

    prs.save(output_path)
    print(f"簡報已成功生成: {output_path}")


if __name__ == "__main__":
    main()
