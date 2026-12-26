# -*- coding: utf-8 -*-
"""Append related-knowledge / code-source rows to OpenCode text-confirmation Markdown.

Rules:
- Existing rows are kept untouched.
- Appended rows are idempotent (deduped by URL already present in the file).
- Main focus: code-source official sites (scikit-learn, PyTorch, Hugging Face,
  OpenAI, LangChain, MCP, etc.) plus Chen Chao-Ming's book/code repositories.
- Never claims "一致" for a book or a supplementary reading link.
- The weekly automation can re-run this script safely.

Usage:
  python src/update_opencode_sources.py            # update all 500 md files
  python src/update_opencode_sources.py --dry-run  # report only
"""
import io
import os
import re
import sys
import json
import argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = '2026-12-23'
NEW_DATE = '2026-12-25'
BUCKET_PREFIX = 'extracted(各代理生成區'
BASE_REL = '詳解.文字.推論.來源出處確認與補充並列(opencode)'


def find_base():
    for name in sorted(os.listdir(os.path.join(ROOT, 'data'))):
        if name.startswith(BUCKET_PREFIX):
            p = os.path.join(ROOT, 'data', name, BASE_REL)
            if os.path.isdir(p):
                return p
    raise SystemExit('OpenCode text-confirmation folder not found')


def load_stems():
    """Load set/q -> stem and set/q -> choices from docs/data/extracted/questions.js."""
    p = os.path.join(ROOT, 'docs', 'data', 'extracted', 'questions.js')
    text = open(p, encoding='utf-8').read()
    data = json.loads(text[text.find('{'):text.rfind('}') + 1])
    out = {}
    choices = {}
    for q in data['questions']:
        m = re.match(r'^第\s*4-(\d)\s*次', q.get('session', ''))
        if not m:
            continue
        subj = '第一科' if q.get('subject') == 'first' else '第二科'
        set_name = '%s.4-%s.%s' % (q['year'], m.group(1), subj)
        num = int(q['number'])
        out[(set_name, num)] = (q.get('question') or '')
        choices[(set_name, num)] = dict(q.get('choices') or {})
    return out, choices


STEMS, CHOICES = load_stems()


# ---------------------------------------------------------------- status kinds
def st(kind):
    if kind == 'code':
        return '延伸知識：程式碼官網（%s）' % DATE
    if kind == 'doc':
        return '延伸知識：官方文件（%s）' % DATE
    if kind == 'paper':
        return '延伸知識：公開論文／文件（%s）' % DATE
    if kind == 'book':
        return '已列入對照：書目與程式碼（%s）' % DATE
    return '延伸知識：公開網頁（%s）' % DATE


# ---------------------------------------------------------------- code sources
SK = 'https://scikit-learn.org/stable/'
SK_BOOK = 'https://github.com/mc6666/Scikit_learn_Book'
DL_BOOK = 'https://github.com/mc6666/DL_Book2'
PT_BOOK = 'https://github.com/mc6666/PyTorch_Book'
GPT_BOOK = 'https://github.com/mc6666/ChatGPT_Book'
AIE_BOOK = 'https://github.com/mc6666/AI_Engineering'

# 2026-12-25：《開發者傳授 PyTorch 秘笈》精確對照表。
# 僅列 OpenCode 逐題核對後，題幹／正解／選項主題確實對應書中章節與官方程式碼者；
# 無真實對應課題（異常偵測、模式崩潰、Z-Score 特徵標準化、CLIP、XAI 全域解釋等）不列。
PT_TITLE = '陳昭明《開發者傳授 PyTorch 秘笈》'
PT_ROWS = {
    # 114.4-4.第一科
    ('114.4-4.第一科', 16): (PT_TITLE + '第 12 章 12-1 循環神經網路(RNN)／12-3 長短期記憶網路(LSTM)（書附程式碼 12_01_RNN_test、12_05_LSTM_IMDB_Sentiment_Analysis 對照）', PT_BOOK),
    ('114.4-4.第一科', 17): (PT_TITLE + '第 15 章 15-1 強化學習的基礎（書附程式碼 RL_15_18_Q_learning 對照）', PT_BOOK),
    ('114.4-4.第一科', 18): (PT_TITLE + '第 15 章 15-9 時序差分(Temporal Difference)／15-11 連續型狀態變數與 Deep Q-Learning 演算法（書附程式碼 RL_15_18_Q_learning、RL_15_19_DQN 對照）', PT_BOOK),
    ('114.4-4.第一科', 19): (PT_TITLE + '第 4 章 4-5 損失函數(Loss Functions)（書附程式碼 04_13_損失函數 對照）', PT_BOOK),
    ('114.4-4.第一科', 22): (PT_TITLE + '第 9 章 9-2 自動編碼器(AutoEncoder)（書附程式碼 09_02_MNIST_VAE 對照）', PT_BOOK),
    ('114.4-4.第一科', 28): (PT_TITLE + '第 12 章 12-8 注意力機制(Attention Mechanism)／12-9 Transformer 架構（書附程式碼 12_11_seq2seq_translation 注意力機制範例對照）', PT_BOOK),
    ('114.4-4.第一科', 47): (PT_TITLE + '第 4 章 4-4 激勵函數(Activation Functions)（書附程式碼 04_12_Activation_Functions 對照）', PT_BOOK),
    # 115.4-1.第一科
    ('115.4-1.第一科', 9): (PT_TITLE + '第 4 章 4-4 激勵函數(Activation Functions)（書附程式碼 04_12_Activation_Functions 對照）', PT_BOOK),
    ('115.4-1.第一科', 10): (PT_TITLE + '第 9 章 9-2 自動編碼器(AutoEncoder)（書附程式碼 09_02_MNIST_VAE 對照）', PT_BOOK),
    ('115.4-1.第一科', 19): (PT_TITLE + '第 15 章 15-1 強化學習的基礎／15-6 動態規劃(Dynamic Programming)（書附程式碼 RL_15_10_Policy_Evaluation、RL_15_11_Policy_Iteration 對照）', PT_BOOK),
    ('115.4-1.第一科', 20): (PT_TITLE + '第 6 章 6-6 影像資料增補(Data Augmentation)（書附程式碼 06_05_Data_Augmentation_MNIST、06_06_Data_Augmentation_CIFAR 對照）', PT_BOOK),
    ('115.4-1.第一科', 27): (PT_TITLE + '第 6 章 6-7 可解釋的AI(eXplainable AI, XAI)（書附程式碼 06_08_Shap_MNIST 對照）', PT_BOOK),
    ('115.4-1.第一科', 29): (PT_TITLE + '第 6 章 6-7 可解釋的AI(eXplainable AI, XAI)（書附程式碼 06_09_XAI_FlashTorch 對照）', PT_BOOK),
    ('115.4-1.第一科', 32): (PT_TITLE + '第 9 章 9-1 語義分割(Semantic Segmentation)介紹／9-3 語義分割實作（書附程式碼 09_03_unet_resnet18、09_04_brain_segmentation_unet 對照）', PT_BOOK),
    ('115.4-1.第一科', 33): (PT_TITLE + '第 12 章 12-3 長短期記憶網路(LSTM)／12-5 時間序列預測（書附程式碼 12_07_LSTM_Time_Series 對照）', PT_BOOK),
    ('115.4-1.第一科', 45): (PT_TITLE + '第 4 章 4-4 激勵函數(Activation Functions)（書附程式碼 04_12_Activation_Functions 對照）', PT_BOOK),
    ('115.4-1.第一科', 48): (PT_TITLE + '第 6 章 卷積神經網路(CNN) 6-1～6-5（書附程式碼 06_02_MNIST_CNN、06_04_CIFAR_RGB_CNN 對照）', PT_BOOK),
    ('115.4-1.第一科', 49): (PT_TITLE + '第 7 章 7-4 轉移學習(Transfer Learning)（書附程式碼 07_04_transfer_learning 對照）', PT_BOOK),
    ('115.4-1.第一科', 50): (PT_TITLE + '第 4 章 4-7 效能衡量指標(Performance Metrics)（書附程式碼 04_15_效能衡量指標 對照）', PT_BOOK),
    # 115.4-1.第二科
    ('115.4-1.第二科', 5): (PT_TITLE + '第 12 章 12-9 Transformer 架構／12-11 Transformers 套件（書附程式碼 12_15_Text_Generation 對照）', PT_BOOK),
    # 115.4-2.第一科
    ('115.4-2.第一科', 19): (PT_TITLE + '第 4 章 4-7 效能衡量指標(Performance Metrics)（書附程式碼 04_15_效能衡量指標 對照）', PT_BOOK),
    ('115.4-2.第一科', 21): (PT_TITLE + '第 1 章 1-1 人工智慧的三波浪潮～1-4 機器學習開發流程、第 2 章 2-3 神經網路（深度學習導論對照）', PT_BOOK),
    ('115.4-2.第一科', 23): (PT_TITLE + '第 4 章 4-5 損失函數(Loss Functions)／4-7 效能衡量指標(Performance Metrics)（書附程式碼 04_13_損失函數、04_15_效能衡量指標 對照）', PT_BOOK),
    ('115.4-2.第一科', 24): (PT_TITLE + '第 15 章 15-1 強化學習的基礎（ε-greedy 探索與利用；書附程式碼 RL_15_17_SARSA、RL_15_18_Q_learning 對照）', PT_BOOK),
    ('115.4-2.第一科', 25): (PT_TITLE + '第 12 章 12-3 長短期記憶網路(LSTM)（書附程式碼 12_05_LSTM_IMDB_Sentiment_Analysis、12_07_LSTM_Time_Series 對照）', PT_BOOK),
    ('115.4-2.第一科', 28): (PT_TITLE + '第 7 章 7-5 Batch Normalization 說明（書附程式碼 06_02_MNIST_CNN、09_01_MNIST_Autoencoder 對照）', PT_BOOK),
    ('115.4-2.第一科', 36): (PT_TITLE + '第 4 章 4-6 優化器(Optimizer)（書附程式碼 04_14_優化器 對照）', PT_BOOK),
    ('115.4-2.第一科', 37): (PT_TITLE + '第 6 章 6-7 可解釋的AI(eXplainable AI, XAI)（書附程式碼 06_09_XAI_FlashTorch 對照）', PT_BOOK),
    ('115.4-2.第一科', 40): (PT_TITLE + '第 10 章 10-1 生成對抗網路介紹／10-3 DCGAN（書附程式碼 10_01_DCGAN_MNIST 對照）', PT_BOOK),
    ('115.4-2.第一科', 43): (PT_TITLE + '第 6 章 6-7 可解釋的AI(eXplainable AI, XAI)（書附程式碼 06_08_Shap_MNIST 對照）', PT_BOOK),
    ('115.4-2.第一科', 45): (PT_TITLE + '第 6 章 卷積神經網路(CNN) 6-1～6-5（書附程式碼 06_02_MNIST_CNN、06_04_CIFAR_RGB_CNN 對照）', PT_BOOK),
    # 115.4-2.第二科
    ('115.4-2.第二科', 27): (PT_TITLE + '第 12 章 12-8 注意力機制(Attention Mechanism)／12-9 Transformer 架構（書附程式碼 12_11_seq2seq_translation Encoder-Decoder／Attention Decoder 對照）', PT_BOOK),
    # 115.4-3.第一科
    ('115.4-3.第一科', 8): (PT_TITLE + '第 6 章 卷積神經網路(CNN) 6-1～6-5（書附程式碼 06_02_MNIST_CNN、06_04_CIFAR_RGB_CNN 對照）', PT_BOOK),
    ('115.4-3.第一科', 13): (PT_TITLE + '第 11 章 11-2 詞彙前置處理（停用詞、標點與小寫轉換；書附程式碼 11_03_字詞前置處理 對照）', PT_BOOK),
    ('115.4-3.第一科', 21): (PT_TITLE + '第 12 章 12-1 循環神經網路(RNN)／12-5 時間序列預測（書附程式碼 12_01_RNN_test 對照）', PT_BOOK),
    ('115.4-3.第一科', 23): (PT_TITLE + '第 12 章 12-3 長短期記憶網路(LSTM)／12-5 時間序列預測（書附程式碼 12_07_LSTM_Time_Series 對照）', PT_BOOK),
    ('115.4-3.第一科', 24): (PT_TITLE + '第 4 章 4-7 效能衡量指標(Performance Metrics)（精確率、召回率與 ROC 決策門檻；書附程式碼 04_15_效能衡量指標 對照）', PT_BOOK),
    ('115.4-3.第一科', 26): (PT_TITLE + '第 3 章 3-3 自動微分(Automatic Differentiation)／第 4 章 4-5 損失函數、4-6 優化器（書附程式碼 03_02_自動微分、04_14_優化器 對照）', PT_BOOK),
    ('115.4-3.第一科', 31): (PT_TITLE + '第 4 章 4-5 損失函數(Loss Functions)（書附程式碼 04_13_損失函數 對照）', PT_BOOK),
    ('115.4-3.第一科', 32): (PT_TITLE + '第 12 章 12-8 注意力機制(Attention Mechanism)／12-9 Transformer 架構（書附程式碼 12_11_seq2seq_translation 注意力機制範例對照）', PT_BOOK),
    ('115.4-3.第一科', 33): (PT_TITLE + '第 4 章 4-5 損失函數(Loss Functions)（書附程式碼 04_13_損失函數 對照）', PT_BOOK),
    ('115.4-3.第一科', 37): (PT_TITLE + '第 9 章 9-1 語義分割(Semantic Segmentation)介紹／9-3 語義分割實作（書附程式碼 09_03_unet_resnet18、09_04_brain_segmentation_unet 對照）', PT_BOOK),
    ('115.4-3.第一科', 41): (PT_TITLE + '第 8 章 8-1 圖像辨識模型的發展～8-11 SSD 演算法（物件偵測；書附程式碼 08_03_Object_Detection、08_07_YOLO5、08_09_SSD 對照）', PT_BOOK),
    ('115.4-3.第一科', 43): (PT_TITLE + '第 12 章 12-8 注意力機制(Attention Mechanism)／12-9 Transformer 架構（書附程式碼 12_11_seq2seq_translation 注意力機制範例對照）', PT_BOOK),
    ('115.4-3.第一科', 46): (PT_TITLE + '第 6 章 6-7 可解釋的AI(eXplainable AI, XAI)（書附程式碼 06_09_XAI_FlashTorch 對照）', PT_BOOK),
    # 115.4-4.第一科
    ('115.4-4.第一科', 21): (PT_TITLE + '第 4 章 4-6 優化器(Optimizer)（書附程式碼 04_14_優化器 對照）', PT_BOOK),
    ('115.4-4.第一科', 24): (PT_TITLE + '第 4 章 4-7 效能衡量指標(Performance Metrics)（書附程式碼 04_15_效能衡量指標 對照）', PT_BOOK),
    ('115.4-4.第一科', 25): (PT_TITLE + '第 15 章 15-1 強化學習的基礎（書附程式碼 RL_15_03_simple_game_with_state_value 對照）', PT_BOOK),
    ('115.4-4.第一科', 29): (PT_TITLE + '第 12 章 12-3 長短期記憶網路(LSTM)（書附程式碼 12_05_LSTM_IMDB_Sentiment_Analysis、12_07_LSTM_Time_Series 對照）', PT_BOOK),
    ('115.4-4.第一科', 40): (PT_TITLE + '第 9 章 9-2 自動編碼器(AutoEncoder)（書附程式碼 09_02_MNIST_VAE 對照）', PT_BOOK),
    ('115.4-4.第一科', 43): (PT_TITLE + '第 12 章 12-8 注意力機制(Attention Mechanism)／12-9 Transformer 架構（書附程式碼 12_11_seq2seq_translation 注意力機制範例對照）', PT_BOOK),
}

# (regex, entries[(claim, url, kind)], sk_chapter)
RULES = [
    # ---------- classical ML / scikit-learn ----------
    (r'偏差.{0,4}變異|Bias.?Variance', [
        ('scikit-learn：過擬合／欠擬合與偏差變異示例', SK + 'auto_examples/model_selection/plot_underfitting_overfitting.html', 'code')], '5'),
    (r'Lasso', [
        ('scikit-learn：Lasso L1 正則化 API', SK + 'modules/generated/sklearn.linear_model.Lasso.html', 'code')], '5'),
    (r'正則化|L1|L2|Ridge', [
        ('scikit-learn：線性模型與正則化', SK + 'modules/linear_model.html', 'code')], '5'),
    (r'貝氏分類|Naive Bayes|樸素貝氏', [
        ('scikit-learn：樸素貝氏分類器', SK + 'modules/naive_bayes.html', 'code')], '6'),
    (r'K-?近鄰|KNN|KNeighbors', [
        ('scikit-learn：最近鄰分類器', SK + 'modules/neighbors.html', 'code')], '6'),
    (r'邏輯迴歸|Logistic Regression|羅吉斯', [
        ('scikit-learn：邏輯迴歸 API', SK + 'modules/generated/sklearn.linear_model.LogisticRegression.html', 'code')], '6'),
    (r'線性迴歸|Linear Regression', [
        ('scikit-learn：線性迴歸 API', SK + 'modules/generated/sklearn.linear_model.LinearRegression.html', 'code')], '5'),
    (r'支援向量機|SVM|Support Vector', [
        ('scikit-learn：支援向量機（SVM）', SK + 'modules/svm.html', 'code')], '7'),
    (r'決策樹|Decision Tree', [
        ('scikit-learn：決策樹分類器', SK + 'modules/tree.html', 'code')], '7'),
    (r'隨機森林|Random Forest|ExtraTrees|整體學習|集成學習|Boosting|Bagging|Stacking|Voting|XGBoost|LightGBM', [
        ('scikit-learn：集成學習（隨機森林／Boosting）', SK + 'modules/ensemble.html', 'code')], '10'),
    (r'叢集|分群|Clustering|K-?Means|DBSCAN|階層分群|GMM|高斯混合|客戶區隔', [
        ('scikit-learn：叢集方法總覽', SK + 'modules/clustering.html', 'code')], '9'),
    (r'PCA|主成分|降維', [
        ('scikit-learn：主成分分析（PCA）與降維', SK + 'modules/decomposition.html', 'code')], '4'),
    (r'特徵選擇|Feature Selection|特徵篩選', [
        ('scikit-learn：特徵選擇', SK + 'modules/feature_selection.html', 'code')], '4'),
    (r'特徵工程|Feature Engineering|特徵萃取|特徵轉換|多項式特徵|交互特徵|特徵組合|欄位結合', [
        ('scikit-learn：特徵萃取與轉換', SK + 'modules/feature_extraction.html', 'code')], '4'),
    (r'多項式|PolynomialFeatures|交互特徵|特徵組合|欄位結合|星期幾|24 小時', [
        ('scikit-learn：PolynomialFeatures 多項式特徵', SK + 'modules/generated/sklearn.preprocessing.PolynomialFeatures.html', 'code')], '4'),
    (r'預測性分析|描述性分析|診斷性分析|指示性分析|Prescriptive|Predictive Analysis', [
        ('scikit-learn：使用者指南（預測分析流程）', SK + 'user_guide.html', 'code')], '1'),
    (r'正規化|標準化|Standardization|Normalization|Z-Score|特徵縮放|數值範圍差異', [
        ('scikit-learn：特徵縮放與標準化', SK + 'modules/preprocessing.html', 'code')], '2'),
    (r'獨熱|One-?hot|類別編碼|類別型特徵|Ordinal|名目類別|順序類別|編碼方式|編碼處理', [
        ('scikit-learn：類別特徵編碼', SK + 'modules/preprocessing.html#encoding-categorical-features', 'code')], '2'),
    (r'遺漏值|缺失值|Missing Value|補值|填補', [
        ('scikit-learn：遺漏值填補', SK + 'modules/impute.html', 'code')], '2'),
    (r'離群值|極端值|Outlier', [
        ('scikit-learn：離群值偵測', SK + 'modules/outlier_detection.html', 'code')], '2'),
    (r'異常偵測|異常檢測|Anomaly Detection|孤立森林|Isolation Forest', [
        ('scikit-learn：異常偵測與孤立森林', SK + 'modules/outlier_detection.html', 'code')], '2'),
    (r'SMOTE|不平衡|樣本比例極低|類別不平衡|少數類', [
        ('imbalanced-learn：SMOTE 與過取樣文件', 'https://imbalanced-learn.org/stable/over_sampling.html', 'code')], '2'),
    (r'交叉驗證|Cross-?Validation|k-?fold|KFold|資料切分|訓練集|測試集|驗證集|TimeSeriesSplit', [
        ('scikit-learn：交叉驗證與資料切分', SK + 'modules/cross_validation.html', 'code')], '8'),
    (r'時間序列|Time Series|時序|TimeSeriesSplit', [
        ('scikit-learn：TimeSeriesSplit 時序切分', SK + 'modules/generated/sklearn.model_selection.TimeSeriesSplit.html', 'code')], '8'),
    (r'混淆矩陣|Confusion Matrix|精確率|召回率|Precision|Recall|(?<![A-Za-z])F1(?![A-Za-z])|(?<![A-Za-z])ROC(?![A-Za-z])|(?<![A-Za-z])AUC(?![A-Za-z])|準確率|Accuracy|評估指標', [
        ('scikit-learn：模型評估指標', SK + 'modules/model_evaluation.html', 'code')], '8'),
    (r'均方誤差|MSE|MAE|RMSE|R2|R²|迴歸.*評估', [
        ('scikit-learn：迴歸評估指標', SK + 'modules/model_evaluation.html#regression-metrics', 'code')], '8'),
    (r'超參數|Hyperparameter|網格搜尋|GridSearch|調校|調參', [
        ('scikit-learn：網格搜尋與超參數調校', SK + 'modules/grid_search.html', 'code')], '8'),
    (r'半監督|Semi-?supervised|少量標註|部分標註|未標註', [
        ('scikit-learn：半監督學習', SK + 'modules/semi_supervised.html', 'code')], '11'),
    (r'部分依賴圖|Partial Dependence|PDP', [
        ('scikit-learn：部分依賴圖（PDP）', SK + 'modules/partial_dependence.html', 'code')], '11'),
    (r'排列特徵重要性|Permutation Feature Importance|特徵重要性', [
        ('scikit-learn：排列特徵重要性', SK + 'modules/permutation_importance.html', 'code')], '11'),
    (r'資料洩漏|Data Leakage', [
        ('scikit-learn：常見陷阱（資料洩漏）', SK + 'common_pitfalls.html', 'code')], '2'),
    (r'資料整合|ETL|資料倉儲|資料清理|Data Integration|資料前處理|資料治理', [
        ('pandas：資料讀取、清理與整合', 'https://pandas.pydata.org/docs/user_guide/io.html', 'code')], '2'),
    (r'敘述性統計|描述統計|平均數|標準差|偏態|常態分布|峰度|統計推論|顯著水準|p 值|假設檢定|抽樣', [
        ('SciPy：統計函式與檢定', 'https://docs.scipy.org/doc/scipy/reference/stats.html', 'code')], '3'),
    (r'探索性資料分析|EDA|直方圖|Histogram|散佈圖|Scatter|視覺化|長條圖|盒鬚圖', [
        ('Matplotlib：直方圖等統計繪圖', 'https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.hist.html', 'code')], '3'),
    (r'特徵工程|對數轉換|Log Transformation|偏態', [
        ('scikit-learn：特徵轉換與前處理', SK + 'modules/preprocessing.html', 'code')], '4'),
    (r'遺漏值.*時間|時序.*遺漏|時間連續性', [
        ('pandas：時間序列資料填補', 'https://pandas.pydata.org/docs/user_guide/missing_data.html', 'code')], '2'),
    (r'二分搜尋|二元搜尋|排序演算法|時間複雜度|資料結構|陣列|堆疊|佇列|遞迴|雜湊|鏈結串列|Big-?O', [
        ('Python 官方教學：資料結構與程式碼範例', 'https://docs.python.org/3/tutorial/', 'code')], ''),
    (r'推薦|推薦系統|推薦模型', [
        ('Microsoft Recommenders：推薦系統範例程式', 'https://github.com/recommenders-team/recommenders', 'code')], '9'),
    (r'大數據|5V|串流|即時處理|感測器.*資料|資料量.*增長', [
        ('Apache Spark：大數據處理文件', 'https://spark.apache.org/docs/latest/', 'code')], '1'),
    (r'結構化|非結構化|半結構化|JSON|XML|關聯式資料庫', [
        ('pandas：資料結構入門', 'https://pandas.pydata.org/docs/user_guide/dsintro.html', 'code')], '1'),

    # ---------- deep learning / PyTorch / Hugging Face ----------
    (r'循環神經網路|\bRNN\b|LSTM|GRU|長短期記憶', [
        ('TensorFlow/Keras：RNN 與 LSTM 教學', 'https://www.tensorflow.org/guide/keras/working_with_rnns', 'code')], ''),
    (r'卷積神經網路|\bCNN\b|卷積|影像分類|電腦視覺|瑕疵檢測|影像檢測|X 光|X光|葉片|害蟲|PCB|晶圓|布料', [
        ('PyTorch：torchvision 影像模型與教學', 'https://pytorch.org/tutorials/beginner/blitz/cifar10_tutorial.html', 'code')], ''),
    (r'物件偵測|物件類型識別|車輛類型|標示位置|邊界框', [
        ('Ultralytics YOLO：物件偵測文件', 'https://docs.ultralytics.com/', 'code')], ''),
    (r'影像分割|語意分割|每個像素|像素標示|受損區域', [
        ('torchvision：語意分割模型', 'https://pytorch.org/vision/stable/models.html#semantic-segmentation', 'code')], ''),
    (r'Transformer|自注意力|注意力機制|Encoder.?Decoder|Decoder-only|大型語言模型|\bLLM\b', [
        ('Hugging Face Transformers：模型與架構文件', 'https://huggingface.co/docs/transformers/index', 'code')], ''),
    (r'Flash ?Attention|FlashAttention', [
        ('Dao-AILab FlashAttention：官方實作', 'https://github.com/Dao-AILab/flash-attention', 'code')], ''),
    (r'長篇|超長|長距離|上下文|Context Window|上下文視窗|RLM|Recursive Language Model', [
        ('Hugging Face Transformers：長文本與注意力實作', 'https://github.com/huggingface/transformers', 'code')], ''),
    (r'強化式學習|Reinforcement Learning|Q-?Learning|Deep Q|GRPO|獎勵|探索.*利用|Exploration|Exploitation', [
        ('Gymnasium：強化學習環境文件', 'https://gymnasium.farama.org/', 'code')], ''),
    (r'變分自編碼|VAE|Variational Autoencoder|自編碼器|Autoencoder', [
        ('PyTorch Examples：VAE 自編碼器程式碼', 'https://github.com/pytorch/examples/tree/main/vae', 'code')], ''),
    (r'生成對抗|GAN|生成器|鑑別器|模式崩潰|Mode Collapse', [
        ('PyTorch：DCGAN 教學程式碼', 'https://pytorch.org/tutorials/beginner/dcgan_faces_tutorial.html', 'code')], ''),
    (r'擴散模型|Diffusion Model|去噪|去除雜訊|雜訊影像|影像生成|文字生成影片|生成式影像', [
        ('Hugging Face Diffusers：擴散模型程式庫', 'https://github.com/huggingface/diffusers', 'code')], ''),
    (r'CLIP', [
        ('OpenAI CLIP：官方程式碼與模型', 'https://github.com/openai/CLIP', 'code')], ''),
    (r'DINO', [
        ('Meta DINO：官方程式碼', 'https://github.com/facebookresearch/dino', 'code')], ''),
    (r'自監督|Self-?supervised', [
        ('Hugging Face：自監督模型訓練文件', 'https://huggingface.co/docs/transformers/training', 'code')], ''),
    (r'微調|Fine-?tuning|PEFT|LoRA|參數高效|SFT|RFT|強化微調', [
        ('Hugging Face PEFT：參數高效微調文件', 'https://huggingface.co/docs/peft/index', 'code')], ''),
    (r'RLHF|人類回饋強化學習|獎勵模型|人類反饋', [
        ('Hugging Face TRL：RLHF 與語言模型訓練', 'https://huggingface.co/docs/trl/index', 'code')], ''),
    (r'GRPO', [
        ('Hugging Face TRL：GRPO Trainer', 'https://huggingface.co/docs/trl/main/en/grpo_trainer', 'code')], ''),
    (r'災難性遺忘|Catastrophic Forgetting', [
        ('Overcoming catastrophic forgetting（EWC 論文）', 'https://arxiv.org/abs/1612.00796', 'paper')], ''),
    (r'剪枝|Pruning', [
        ('PyTorch：模型剪枝教學', 'https://pytorch.org/tutorials/intermediate/pruning_tutorial.html', 'code')], ''),
    (r'模型量化|量化模型|量化技術|量化壓縮|量化後|Quantization|邊緣裝置|本機端|裝置記憶體|推論速度', [
        ('Hugging Face Transformers：量化文件', 'https://huggingface.co/docs/transformers/main/en/quantization/overview', 'code')], ''),
    (r'知識蒸餾|Knowledge Distillation|蒸餾', [
        ('Hugging Face Optimum：模型壓縮與蒸餾', 'https://huggingface.co/docs/optimum/index', 'code')], ''),
    (r'Batch Normalization|批次正規化|梯度消失|梯度爆炸|Adam|最佳化器|Optimizer', [
        ('PyTorch：最佳化器與訓練文件', 'https://pytorch.org/docs/stable/optim.html', 'code')], ''),
    (r'顯著性圖|Saliency Map', [
        ('Captum：PyTorch 可解釋性程式庫', 'https://captum.ai/', 'code')], ''),
    (r'LIME', [
        ('LIME：官方程式碼（GitHub）', 'https://github.com/marcotcr/lime', 'code')], ''),
    (r'SHAP', [
        ('SHAP：官方程式碼（GitHub）', 'https://github.com/shap/shap', 'code')], ''),
    (r'反事實解釋|Counterfactual', [
        ('DiCE：反事實解釋程式庫', 'https://github.com/interpretml/DiCE', 'code')], ''),
    (r'可解釋|Explainable|XAI|黑箱', [
        ('InterpretML：可解釋機器學習程式庫', 'https://github.com/interpretml/interpret', 'code')], ''),

    # ---------- LLM applications / prompt / RAG / agents ----------
    (r'提示工程|Prompt|少樣本|Few-?shot|Zero-?shot|思維鏈|Chain-of-Thought|CoT|Tree of Thoughts|ReAct|角色設定|System Prompt|情境感知|Vibe Coding', [
        ('OpenAI Cookbook：提示與應用範例程式', 'https://github.com/openai/openai-cookbook', 'code')], ''),
    (r'RAG|檢索增強|檢索|Retrieval|向量資料庫|Embedding|Chunking|文本切分|索引', [
        ('LangChain：RAG 與檢索官方文件', 'https://python.langchain.com/docs/tutorials/rag/', 'code')], ''),
    (r'RAG|檢索增強|文件切分|Chunking|重排序|Rerank|Multi-vector', [
        ('LlamaIndex：檢索與 RAG 官方文件', 'https://docs.llamaindex.ai/', 'code')], ''),
    (r'AI ?Agent|Agentic|多代理|Multi-?Agent|Solution Graph|A2A|Agent-to-Agent|Client Agent|Remote Agent|Tool Calling|工具呼叫', [
        ('OpenAI Agents SDK：代理程式碼與文件', 'https://github.com/openai/openai-agents-python', 'code')], ''),
    (r'AI ?Agent|Agentic|多代理|Multi-?Agent|ReAct|Tool Calling|工具呼叫|Solution Graph', [
        ('LangGraph：多代理與狀態流程程式庫', 'https://langchain-ai.github.io/langgraph/', 'code')], ''),
    (r'MCP|Model Context Protocol|模型內容協定|模型上下文協定', [
        ('Model Context Protocol：官方網站與規格', 'https://modelcontextprotocol.io/introduction', 'code')], ''),
    (r'MCP|Model Context Protocol|模型內容協定|模型上下文協定', [
        ('Model Context Protocol：官方 GitHub', 'https://github.com/modelcontextprotocol', 'code')], ''),
    (r'Guardrail|防護機制|提示注入|Prompt Injection|越獄|Jailbreak|系統提示外洩|敏感資訊|間接提示注入', [
        ('OWASP GenAI：LLM Top 10 風險', 'https://genai.owasp.org/llm-top-10/', 'doc')], ''),
    (r'Guardrail|防護機制|提示注入|Prompt Injection|越獄|Jailbreak', [
        ('NVIDIA NeMo Guardrails：防護機制程式庫', 'https://github.com/NVIDIA/NeMo-Guardrails', 'code')], ''),
    (r'幻覺|Hallucination|虛構|不實資訊|引用來源|可追溯|引用文獻|忠實度', [
        ('Ragas：RAG 評估（含忠實度與答案相關性）', 'https://docs.ragas.io/', 'code')], ''),
    (r'評測|Benchmark|LLM-as-a-Judge|模型評估|基準測試|回應一致性', [
        ('EleutherAI lm-evaluation-harness：LLM 評測程式', 'https://github.com/EleutherAI/lm-evaluation-harness', 'code')], ''),
    (r'Token|計費|TCO|ROI|投資報酬|API 成本|API 費用|API 價格|推論成本|運算成本|模型成本|使用成本|訂閱費用|計價', [
        ('OpenAI：API 計價與 Token 說明', 'https://openai.com/api/pricing/', 'doc')], ''),
    (r'Token|計費|Token 成本|Token 用量|Tokenization|斷詞|分詞', [
        ('OpenAI tiktoken：Token 計算程式庫', 'https://github.com/openai/tiktoken', 'code')], ''),
    (r'批次推論|即時推論|Batch Inference|Real-time Inference|高併發|部署|延遲|Latency|吞吐|API 服務|可擴展|批次處理', [
        ('vLLM：高效率 LLM 推論服務文件', 'https://docs.vllm.ai/', 'code')], ''),
    (r'本地部署|地端|開源.*模型|GPT-OSS|自行部署|企業可管理環境', [
        ('OpenAI GPT-OSS：開源模型程式碼', 'https://github.com/openai/gpt-oss', 'code')], ''),
    (r'多模態|Multimodal', [
        ('Hugging Face Transformers：多模態模型文件', 'https://huggingface.co/docs/transformers/tasks/idefics', 'code')], ''),
    (r'語音辨識|\bASR\b|語音轉文字|語音助理|語音輸入', [
        ('Hugging Face Transformers：語音辨識任務', 'https://huggingface.co/docs/transformers/tasks/asr', 'code')], ''),
    (r'擴散模型|Diffusion|影像生成|文字生成影片', [
        ('Hugging Face Diffusers：生成模型程式庫', 'https://github.com/huggingface/diffusers', 'code')], ''),
    (r'AgentKit|GPT-Realtime|(?<![A-Za-z])Realtime(?![A-Za-z])', [
        ('OpenAI：Realtime API 文件', 'https://platform.openai.com/docs/guides/realtime', 'doc')], ''),
    (r'SynthID|Veo', [
        ('Google SynthID：AI 內容水印技術', 'https://deepmind.google/technologies/synthid/', 'doc')], ''),
    (r'Sora|出處證明|C2PA|內容憑證', [
        ('C2PA：內容出處與真實性標準官方網站', 'https://c2pa.org/', 'doc')], ''),
    (r'人在迴圈|Human-(?:in|on|over|out)-the-loop|人類監督|Human oversight|人工智慧基本法|AI 倫理|AI治理|透明度|可問責|可解釋性治理', [
        ('NIST AI 風險管理框架（AI RMF）', 'https://www.nist.gov/itl/ai-risk-management-framework', 'doc')], ''),
    (r'人在迴圈|Human-(?:in|on|over|out)-the-loop|人類監督|Human oversight|人工智慧基本法|AI 倫理|AI治理', [
        ('OECD AI 原則：以人為本與透明度', 'https://oecd.ai/en/ai-principles', 'doc')], ''),
    (r'歐盟|EU AI Act|創新實驗環境|監理沙盒', [
        ('EU AI Act 官方資訊網站', 'https://artificialintelligenceact.eu/', 'doc')], ''),
    (r'偏見|偏差.*(?:族群|性別|歧視|公平)|公平|Fairness|歧視|族群|資料分布偏差|演算法偏見', [
        ('Fairlearn：公平性與偏見評估程式庫', 'https://fairlearn.org/', 'code')], ''),
    (r'偏見|偏差.*(?:族群|性別|歧視|公平)|公平|Fairness|歧視', [
        ('AI Fairness 360：偏見檢測工具', 'https://github.com/Trusted-AI/AIF360', 'code')], ''),
    (r'隱私|個資(?!料)|去識別|差分隱私|Differential Privacy|聯邦學習|Federated Learning|加密|敏感資料|PII|資料保護|匿名化', [
        ('OpenDP：差分隱私程式庫與文件', 'https://opendp.org/', 'code')], ''),
    (r'隱私|個資(?!料)|去識別|敏感資料|PII|匿名化|資料保護', [
        ('Microsoft Presidio：PII 辨識與去識別化', 'https://github.com/microsoft/presidio', 'code')], ''),
    (r'聯邦學習|Federated Learning|跨院|資料不外流', [
        ('Flower：聯邦學習框架文件', 'https://flower.ai/docs/', 'code')], ''),
    (r'模型漂移|Data Drift|Concept Drift|概念漂移|資料漂移|模型監控|MLOps|模型維運', [
        ('Evidently AI：資料漂移與模型監控文件', 'https://docs.evidentlyai.com/', 'code')], ''),
    (r'AutoML|自動機器學習|自動特徵|自動調參|自動超參數', [
        ('auto-sklearn：AutoML 程式碼與文件', 'https://github.com/automl/auto-sklearn', 'code')], ''),
    (r'No[- ]?Code|Low[- ]?Code|低程式碼|無程式碼|視覺化開發|平台元件|Webhook|(?<![A-Za-z])ERP(?![A-Za-z])|系統整合|資料串接|(?<![A-Za-z])RPA(?![A-Za-z])|流程自動化|表單|簽核', [
        ('n8n：工作流程自動化官方文件', 'https://docs.n8n.io/', 'code')], ''),
    (r'No[- ]?Code|Low[- ]?Code|低程式碼|無程式碼|AI 應用平台|Dify', [
        ('Dify：LLM 應用開發平台文件', 'https://docs.dify.ai/', 'code')], ''),
    (r'GitHub Copilot|Cursor|Claude Code|AI 程式設計助手|程式碼輔助|Copilot|Vibe Coding|Agentic Coding', [
        ('GitHub Copilot：官方文件', 'https://docs.github.com/en/copilot', 'code')], ''),
    (r'Claude Code|Agentic Coding|Claude', [
        ('Claude Code：官方文件', 'https://code.claude.com/docs', 'code')], ''),
    (r'多代理|Multi-?Agent|A2A|Agent-to-Agent', [
        ('Microsoft AutoGen：多代理程式庫', 'https://github.com/microsoft/autogen', 'code')], ''),
    (r'統計|顯著水準|p 值|假設檢定|偏誤|推估|抽樣|信賴區間', [
        ('SciPy：統計檢定與分布文件', 'https://docs.scipy.org/doc/scipy/reference/stats.html', 'code')], ''),
    (r'最佳化|排程|路線|調度|資源配置|線性規劃|作業研究', [
        ('Google OR-Tools：最佳化程式庫', 'https://developers.google.com/optimization', 'code')], ''),
    (r'時間序列|Time Series|到站時間|用電量|需求量|車流量|銷量|銷售預測|股價|房價|住院日數|預測未來', [
        ('statsmodels：時間序列與統計模型', 'https://www.statsmodels.org/stable/index.html', 'code')], ''),
    (r'神經網路|深度學習|反向傳播|損失函數|Loss Function|最佳化器|Optimizer|梯度', [
        ('PyTorch：官方教學與 API 文件', 'https://pytorch.org/tutorials/', 'code')], ''),
]

# Broad fallbacks so every question gets at least one code-source supplement.
FALLBACK_FIRST = [
    ('OpenAI Cookbook：生成式 AI 應用範例程式', 'https://github.com/openai/openai-cookbook', 'code'),
]
FALLBACK_SECOND = [
    ('OpenAI Cookbook：生成式 AI 應用範例程式', 'https://github.com/openai/openai-cookbook', 'code'),
]

# ---------------------------------------------- answer / option code sources
# (regex, concept label, code-source title, url). First match wins per option.
CODE_RULES = [
    # --- classical ML / scikit-learn (specific before generic) ---
    (r'邏輯迴歸|邏輯回歸|Logistic', '邏輯迴歸',
     'scikit-learn：邏輯迴歸 LogisticRegression',
     SK + 'modules/generated/sklearn.linear_model.LogisticRegression.html'),
    (r'線性迴歸|線性回歸|Linear Regression', '線性迴歸',
     'scikit-learn：線性迴歸 LinearRegression',
     SK + 'modules/generated/sklearn.linear_model.LinearRegression.html'),
    (r'Lasso', 'Lasso 正則化',
     'scikit-learn：Lasso L1 正則化',
     SK + 'modules/generated/sklearn.linear_model.Lasso.html'),
    (r'Ridge|脊迴歸', 'Ridge 迴歸',
     'scikit-learn：Ridge 迴歸',
     SK + 'modules/generated/sklearn.linear_model.Ridge.html'),
    (r'彈性網路|ElasticNet', 'ElasticNet',
     'scikit-learn：ElasticNet 迴歸',
     SK + 'modules/generated/sklearn.linear_model.ElasticNet.html'),
    (r'隨機森林|Random Forest', '隨機森林',
     'scikit-learn：隨機森林',
     SK + 'modules/ensemble.html#forest'),
    (r'梯度提升|Gradient Boosting|XGBoost|LightGBM', '梯度提升',
     'scikit-learn：梯度提升與集成學習',
     SK + 'modules/ensemble.html'),
    (r'AdaBoost|Bagging|Stacking|Voting|集成學習|整體學習|Ensemble', '集成學習',
     'scikit-learn：集成學習總覽',
     SK + 'modules/ensemble.html'),
    (r'決策樹|Decision Tree', '決策樹',
     'scikit-learn：決策樹',
     SK + 'modules/tree.html'),
    (r'支援向量機|支持向量機|SVM|Support Vector', '支援向量機',
     'scikit-learn：支援向量機（SVM）',
     SK + 'modules/svm.html'),
    (r'K-?近鄰|KNN|KNeighbors', 'K 近鄰',
     'scikit-learn：最近鄰分類器',
     SK + 'modules/neighbors.html'),
    (r'樸素貝氏|貝氏分類|Naive Bayes', '樸素貝氏',
     'scikit-learn：樸素貝氏分類器',
     SK + 'modules/naive_bayes.html'),
    (r'隨機梯度|SGD', '隨機梯度下降',
     'scikit-learn：SGD 分類器',
     SK + 'modules/generated/sklearn.linear_model.SGDClassifier.html'),
    (r'K-?Means|K 平均|K平均', 'K-Means',
     'scikit-learn：KMeans 叢集',
     SK + 'modules/generated/sklearn.cluster.KMeans.html'),
    (r'階層分群|凝聚分群|Agglomerative', '階層分群',
     'scikit-learn：階層分群',
     SK + 'modules/clustering.html#hierarchical-clustering'),
    (r'DBSCAN', 'DBSCAN',
     'scikit-learn：DBSCAN 叢集',
     SK + 'modules/generated/sklearn.cluster.DBSCAN.html'),
    (r'高斯混合|GMM|GaussianMixture', '高斯混合',
     'scikit-learn：高斯混合模型',
     SK + 'modules/mixture.html'),
    (r'主成分|PCA', '主成分分析',
     'scikit-learn：PCA 降維',
     SK + 'modules/decomposition.html#principal-component-analysis-pca'),
    (r'奇異值分解|SVD', '奇異值分解',
     'scikit-learn：TruncatedSVD',
     SK + 'modules/decomposition.html#truncated-singular-value-decomposition-and-latent-semantic-analysis'),
    (r'線性判別|LDA', '線性判別分析',
     'scikit-learn：LDA 與 QDA',
     SK + 'modules/lda_qda.html'),
    (r't-SNE|流形學習|Manifold', '流形學習',
     'scikit-learn：流形學習',
     SK + 'modules/manifold.html'),
    (r'多項式特徵|PolynomialFeatures|多項式迴歸', '多項式特徵',
     'scikit-learn：PolynomialFeatures',
     SK + 'modules/generated/sklearn.preprocessing.PolynomialFeatures.html'),
    (r'獨熱|One-?hot', '獨熱編碼',
     'scikit-learn：類別特徵編碼（One-hot／Ordinal）',
     SK + 'modules/preprocessing.html#encoding-categorical-features'),
    (r'標籤編碼|Label Encoding|LabelEncoder|Ordinal', '標籤／順序編碼',
     'scikit-learn：LabelEncoder 與順序編碼',
     SK + 'modules/preprocessing.html#encoding-categorical-features'),
    (r'標準化|Z-?Score|StandardScaler', '標準化',
     'scikit-learn：StandardScaler 標準化',
     SK + 'modules/preprocessing.html#standardization-or-mean-removal-and-variance-scaling'),
    (r'正規化|Min-?Max|MinMaxScaler|Normalization', '正規化',
     'scikit-learn：MinMaxScaler 縮放',
     SK + 'modules/preprocessing.html#scaling-features-to-a-range'),
    (r'遺漏值|缺失值|填補|SimpleImputer|Imputer', '遺漏值填補',
     'scikit-learn：遺漏值填補',
     SK + 'modules/impute.html'),
    (r'離群值|極端值|Outlier', '離群值',
     'scikit-learn：離群值偵測',
     SK + 'modules/outlier_detection.html'),
    (r'異常偵測|異常檢測|孤立森林|Isolation Forest', '異常偵測',
     'scikit-learn：異常偵測與孤立森林',
     SK + 'modules/outlier_detection.html'),
    (r'SMOTE|過取樣|不平衡', '不平衡資料',
     'imbalanced-learn：SMOTE 過取樣',
     'https://imbalanced-learn.org/stable/over_sampling.html'),
    (r'特徵選擇|特徵篩選|SelectKBest|RFE', '特徵選擇',
     'scikit-learn：特徵選擇',
     SK + 'modules/feature_selection.html'),
    (r'特徵工程|特徵萃取|特徵轉換|特徵組合', '特徵工程',
     'scikit-learn：特徵工程與前處理',
     SK + 'modules/preprocessing.html'),
    (r'交叉驗證|K-?Fold|KFold|Cross-?Validation', '交叉驗證',
     'scikit-learn：交叉驗證',
     SK + 'modules/cross_validation.html'),
    (r'訓練集|測試集|train_test_split|資料切分', '資料切分',
     'scikit-learn：train_test_split',
     SK + 'modules/generated/sklearn.model_selection.train_test_split.html'),
    (r'時間序列|TimeSeriesSplit', '時間序列切分',
     'scikit-learn：TimeSeriesSplit',
     SK + 'modules/generated/sklearn.model_selection.TimeSeriesSplit.html'),
    (r'網格搜尋|GridSearch|超參數|調參|Hyperparameter', '超參數調校',
     'scikit-learn：網格搜尋與超參數調校',
     SK + 'modules/grid_search.html'),
    (r'混淆矩陣|Confusion Matrix', '混淆矩陣',
     'scikit-learn：confusion_matrix',
     SK + 'modules/generated/sklearn.metrics.confusion_matrix.html'),
    (r'ROC|AUC', 'ROC-AUC',
     'scikit-learn：roc_auc_score',
     SK + 'modules/generated/sklearn.metrics.roc_auc_score.html'),
    (r'精確率|召回率|Precision|Recall|F1', '精確率／召回率',
     'scikit-learn：precision_recall_fscore_support',
     SK + 'modules/generated/sklearn.metrics.precision_recall_fscore_support.html'),
    (r'均方誤差|MSE|RMSE|MAE|平均絕對誤差', '迴歸誤差指標',
     'scikit-learn：mean_squared_error',
     SK + 'modules/generated/sklearn.metrics.mean_squared_error.html'),
    (r'R2|R²|決定係數', '決定係數',
     'scikit-learn：r2_score',
     SK + 'modules/generated/sklearn.metrics.r2_score.html'),
    (r'過擬合|欠擬合|偏差.{0,4}變異', '偏差變異權衡',
     'scikit-learn：過擬合／欠擬合示例',
     SK + 'auto_examples/model_selection/plot_underfitting_overfitting.html'),
    (r'半監督|LabelPropagation|LabelSpreading|SelfTraining', '半監督學習',
     'scikit-learn：半監督學習',
     SK + 'modules/semi_supervised.html'),
    (r'部分依賴|PDP|Partial Dependence', '部分依賴圖',
     'scikit-learn：部分依賴圖（PDP）',
     SK + 'modules/partial_dependence.html'),
    (r'特徵重要性|Permutation', '特徵重要性',
     'scikit-learn：排列特徵重要性',
     SK + 'modules/permutation_importance.html'),
    (r'Pipeline|管線', '管線',
     'scikit-learn：Pipeline',
     SK + 'modules/compose.html'),
    (r'資料洩漏|Data Leakage', '資料洩漏',
     'scikit-learn：常見陷阱',
     SK + 'common_pitfalls.html'),
    (r'對數轉換|Log Transformation|對數', '對數轉換',
     'scikit-learn：特徵工程與前處理',
     SK + 'modules/preprocessing.html'),
    (r'鑑別式|分類模型|分類器|監督式分類|二元分類|多類分類|分類任務|判斷／分類', '分類模型',
     'scikit-learn：監督式學習總覽',
     SK + 'supervised_learning.html'),
    (r'迴歸', '迴歸',
     'scikit-learn：線性模型與迴歸',
     SK + 'modules/linear_model.html'),
    (r'叢集|分群|聚類', '叢集分析',
     'scikit-learn：叢集方法總覽',
     SK + 'modules/clustering.html'),
    (r'模型評估|正確率|準確率|Accuracy|客群分層|分層評估|校準', '模型評估',
     'scikit-learn：模型評估與指標',
     SK + 'modules/model_evaluation.html'),
    # --- deep learning / generative AI ---
    (r'影像分類|視覺檢測|電腦視覺|影像辨識', '影像分類',
     'torchvision：影像分類模型與範例',
     'https://pytorch.org/vision/stable/models.html'),
    (r'影像描述|圖像描述|Image Captioning', '影像描述',
     'Hugging Face Transformers：影像描述任務',
     'https://huggingface.co/docs/transformers/tasks/image_captioning'),
    (r'情緒分析|情緒偵測|Sentiment', '情緒分析',
     'Hugging Face Transformers：序列分類任務',
     'https://huggingface.co/docs/transformers/tasks/sequence_classification'),
    (r'跨語言|多語言|Multilingual', '多語言模型',
     'Hugging Face Transformers：多語言模型文件',
     'https://huggingface.co/docs/transformers/en/multilingual'),
    (r'CRF|條件隨機域', '條件隨機域',
     'python-crfsuite：CRF 程式庫（GitHub）',
     'https://github.com/scrapinghub/python-crfsuite'),
    (r'MoE|混合專家|Mixture-of-Experts|稀疏混合', '混合專家模型',
     'Hugging Face Transformers：Mixtral（MoE）文件',
     'https://huggingface.co/docs/transformers/model_doc/mixtral'),
    (r'出處證明|Provenance|C2PA', '內容出處證明',
     'C2PA：內容來源與真實性標準官方網站',
     'https://c2pa.org/'),
    (r'卷積神經網路|CNN|卷積', '卷積神經網路',
     'PyTorch：CIFAR-10 影像分類教學',
     'https://pytorch.org/tutorials/beginner/blitz/cifar10_tutorial.html'),
    (r'循環神經網路|RNN|LSTM|GRU', '循環神經網路',
     'TensorFlow/Keras：RNN 與 LSTM 教學',
     'https://www.tensorflow.org/guide/keras/working_with_rnns'),
    (r'Transformer|自注意力|注意力機制|BERT', 'Transformer',
     'Hugging Face Transformers：模型與架構文件',
     'https://huggingface.co/docs/transformers/index'),
    (r'微調|Fine-?tuning|PEFT|LoRA', '微調',
     'Hugging Face PEFT：參數高效微調',
     'https://huggingface.co/docs/peft/index'),
    (r'RLHF|人類回饋', 'RLHF',
     'Hugging Face TRL：RLHF 與語言模型訓練',
     'https://huggingface.co/docs/trl/index'),
    (r'擴散模型|Diffusion|去噪|雜訊影像', '擴散模型',
     'Hugging Face Diffusers：擴散模型程式庫',
     'https://github.com/huggingface/diffusers'),
    (r'生成對抗|GAN', '生成對抗網路',
     'PyTorch：DCGAN 教學程式碼',
     'https://pytorch.org/tutorials/beginner/dcgan_faces_tutorial.html'),
    (r'變分自編碼|VAE|自編碼器|Autoencoder', '自編碼器',
     'PyTorch Examples：VAE 自編碼器程式碼',
     'https://github.com/pytorch/examples/tree/main/vae'),
    (r'強化學習|強化式學習|Q-?Learning|Deep Q', '強化學習',
     'Gymnasium：強化學習環境文件',
     'https://gymnasium.farama.org/'),
    (r'物件偵測|YOLO', '物件偵測',
     'Ultralytics YOLO：物件偵測文件',
     'https://docs.ultralytics.com/'),
    (r'影像分割|語意分割', '影像分割',
     'torchvision：語意分割模型',
     'https://pytorch.org/vision/stable/models.html#semantic-segmentation'),
    (r'剪枝|Pruning', '模型剪枝',
     'PyTorch：模型剪枝教學',
     'https://pytorch.org/tutorials/intermediate/pruning_tutorial.html'),
    (r'模型量化|量化模型|Quantization', '模型量化',
     'Hugging Face Transformers：量化文件',
     'https://huggingface.co/docs/transformers/main/en/quantization/overview'),
    (r'知識蒸餾|Knowledge Distillation', '知識蒸餾',
     'Hugging Face Optimum：模型壓縮與蒸餾',
     'https://huggingface.co/docs/optimum/index'),
    (r'Batch Normalization|批次正規化|梯度消失|梯度爆炸|Adam|Optimizer|最佳化器', '訓練最佳化',
     'PyTorch：最佳化器與訓練文件',
     'https://pytorch.org/docs/stable/optim.html'),
    (r'神經網路|深度學習|反向傳播|損失函數|梯度', '深度學習',
     'PyTorch：官方教學與 API 文件',
     'https://pytorch.org/tutorials/'),
    (r'語音辨識|ASR|語音轉文字', '語音辨識',
     'Hugging Face Transformers：語音辨識任務',
     'https://huggingface.co/docs/transformers/tasks/asr'),
    # --- XAI / governance ---
    (r'LIME', 'LIME',
     'LIME：官方程式碼（GitHub）', 'https://github.com/marcotcr/lime'),
    (r'SHAP', 'SHAP',
     'SHAP：官方程式碼（GitHub）', 'https://github.com/shap/shap'),
    (r'反事實|Counterfactual', '反事實解釋',
     'DiCE：反事實解釋程式庫', 'https://github.com/interpretml/DiCE'),
    (r'可解釋|XAI|Explainable', '可解釋 AI',
     'InterpretML：可解釋機器學習程式庫', 'https://github.com/interpretml/interpret'),
    (r'公平|偏見|Fairness', '公平性',
     'Fairlearn：公平性與偏見評估程式庫', 'https://fairlearn.org/'),
    (r'隱私|差分隱私|Differential Privacy', '隱私保護',
     'OpenDP：差分隱私程式庫與文件', 'https://opendp.org/'),
    (r'去識別|PII|匿名化', '去識別化',
     'Microsoft Presidio：PII 辨識與去識別化', 'https://github.com/microsoft/presidio'),
    (r'聯邦學習|Federated Learning', '聯邦學習',
     'Flower：聯邦學習框架文件', 'https://flower.ai/docs/'),
    (r'模型漂移|Data Drift|概念漂移|MLOps|模型監控', '模型監控',
     'Evidently AI：資料漂移與模型監控文件', 'https://docs.evidentlyai.com/'),
    (r'人在迴圈|Human-in-the-loop|HITL', '人在迴圈',
     'OpenAI Agents SDK：人在迴圈（Human-in-the-loop）',
     'https://openai.github.io/openai-agents-python/human_in_the_loop/'),
    (r'治理|風險管理|法遵|合規|透明|問責|AI 基本法|人工智慧基本法|監理沙盒|創新實驗環境', 'AI 治理',
     'NIST AI 風險管理框架（AI RMF）',
     'https://www.nist.gov/itl/ai-risk-management-framework'),
    (r'個資|目的外利用|當事人同意|公開照片', '隱私保護',
     'Microsoft Presidio：PII 辨識與去識別化',
     'https://github.com/microsoft/presidio'),
    (r'AutoML|自動機器學習|自動調參', 'AutoML',
     'auto-sklearn：AutoML 程式碼與文件', 'https://github.com/automl/auto-sklearn'),
    # --- LLM applications ---
    (r'提示工程|提示詞|提示維護|Prompt|Few-?shot|Zero-?shot|思維鏈|CoT|ReAct|System Prompt', '提示工程',
     'OpenAI Cookbook：提示與應用範例程式', 'https://github.com/openai/openai-cookbook'),
    (r'RAG|檢索增強|檢索|Embedding|向量資料庫|Chunking|文件切分|知識庫', 'RAG 檢索',
     'LangChain：RAG 與檢索官方文件', 'https://python.langchain.com/docs/tutorials/rag/'),
    (r'LlamaIndex', 'LlamaIndex',
     'LlamaIndex：檢索與 RAG 官方文件', 'https://docs.llamaindex.ai/'),
    (r'AI ?Agent|Agentic|多代理|Multi-?Agent|Tool Calling|工具呼叫|Function Calling', 'AI Agent',
     'OpenAI Agents SDK：代理程式碼與文件', 'https://github.com/openai/openai-agents-python'),
    (r'MCP|Model Context Protocol|模型內容協定', 'MCP 協定',
     'Model Context Protocol：官方網站與規格', 'https://modelcontextprotocol.io/introduction'),
    (r'Guardrail|防護機制|提示注入|Prompt Injection|越獄|Jailbreak', '防護機制',
     'NVIDIA NeMo Guardrails：防護機制程式庫', 'https://github.com/NVIDIA/NeMo-Guardrails'),
    (r'幻覺|Hallucination|忠實度|引用來源|引用|Citation|依據段落', '幻覺與忠實度',
     'Ragas：RAG 評估（含忠實度）', 'https://docs.ragas.io/'),
    (r'MMLU|GSM8K|C-Eval|(?<![A-Za-z])MATH(?![A-Za-z])|基準測試|Benchmark|LLM-as-a-Judge|模型評測|評測', '模型評測',
     'EleutherAI lm-evaluation-harness：LLM 評測程式', 'https://github.com/EleutherAI/lm-evaluation-harness'),
    (r'Token|斷詞|分詞', 'Token',
     'OpenAI tiktoken：Token 計算程式庫', 'https://github.com/openai/tiktoken'),
    (r'批次推論|即時推論|部署|延遲|吞吐|vLLM', '推論部署',
     'vLLM：高效率 LLM 推論服務文件', 'https://docs.vllm.ai/'),
    (r'本地部署|地端|開源.*模型|自行部署', '本地部署',
     'OpenAI GPT-OSS：開源模型程式碼', 'https://github.com/openai/gpt-oss'),
    (r'No[- ]?Code|Low[- ]?Code|低程式碼|無程式碼|工作流程自動化|表單|簽核', 'No-Code／Low-Code',
     'n8n：工作流程自動化官方文件', 'https://docs.n8n.io/'),
    (r'Skill|SKILL\.md|代理技能|技能包', 'Agent Skill',
     'Claude Agent Skills：官方文件',
     'https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview'),
    (r'Dify|LLM 應用平台', 'LLM 應用平台',
     'Dify：LLM 應用開發平台文件', 'https://docs.dify.ai/'),
    (r'Copilot|Vibe Coding|程式碼輔助', 'AI 程式設計助手',
     'GitHub Copilot：官方文件', 'https://docs.github.com/en/copilot'),
    (r'Claude Code|Agentic Coding', 'Claude Code',
     'Claude Code：官方文件', 'https://code.claude.com/docs'),
    # --- data / statistics / tools ---
    (r'資料清理|資料前處理|ETL|資料倉儲|資料整合|pandas', '資料清理',
     'pandas：資料讀取、清理與整合', 'https://pandas.pydata.org/docs/user_guide/io.html'),
    (r'結構化|非結構化|半結構化|JSON|XML', '資料結構',
     'pandas：資料結構入門', 'https://pandas.pydata.org/docs/user_guide/dsintro.html'),
    (r'統計|假設檢定|p 值|信賴區間|抽樣|常態分布|標準差|平均數', '統計分析',
     'SciPy：統計函式與檢定', 'https://docs.scipy.org/doc/scipy/reference/stats.html'),
    (r'二分搜尋|二元搜尋|Binary Search|已排序陣列', '二分搜尋',
     'Python：bisect 模組文件', 'https://docs.python.org/3/library/bisect.html'),
    (r'排序|Sorting', '排序',
     'Python：Sorting HOW TO', 'https://docs.python.org/3/howto/sorting.html'),
    (r'時間複雜度|Big-?O|O\(n', '時間複雜度',
     'Python Wiki：TimeComplexity', 'https://wiki.python.org/moin/TimeComplexity'),
    (r'視覺化|直方圖|散佈圖|長條圖|盒鬚圖|Histogram|Scatter', '資料視覺化',
     'Matplotlib：直方圖等統計繪圖', 'https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.hist.html'),
    (r'時間序列|銷售預測|房價|股價|需求量|預測未來', '時間序列預測',
     'statsmodels：時間序列與統計模型', 'https://www.statsmodels.org/stable/index.html'),
    (r'最佳化|排程|路線|調度|線性規劃|資源配置', '最佳化',
     'Google OR-Tools：最佳化程式庫', 'https://developers.google.com/optimization'),
    (r'大數據|5V|串流|即時處理|Spark', '大數據',
     'Apache Spark：大數據處理文件', 'https://spark.apache.org/docs/latest/'),
    (r'推薦系統|推薦模型|協同過濾', '推薦系統',
     'Microsoft Recommenders：推薦系統範例程式', 'https://github.com/recommenders-team/recommenders'),
]

# ---------------------------------------------------------------- book rules
BOOK_SK = {
    '1': '第 1 章 入門',
    '2': '第 2 章 資料前置處理',
    '3': '第 3 章 資料探索與分析',
    '4': '第 4 章 特徵工程',
    '5': '第 5 章 迴歸',
    '6': '第 6 章 分類一（羅吉斯／KNN／貝氏）',
    '7': '第 7 章 分類二（SVM／決策樹／隨機森林）',
    '8': '第 8 章 模型效能評估與調校',
    '9': '第 9 章 集群',
    '10': '第 10 章 整體學習',
    '11': '第 11 章 其他課題',
}


def choose_book(subj, text, matched_rules):
    """Pick at most one Chen Chao-Ming book/code repo row."""
    # second subject: AI Engineering / ChatGPT book / DL book by topic
    if subj == '第二科':
        if re.search(r'隱私|個資(?!料)|去識別|敏感資料|資料保護|資安|合規|安全|權限|治理|風險', text) and not re.search(r'提示|Prompt|RAG|檢索增強|Few-?shot|CoT|微調|Fine-?tun|RLHF', text):
            return ('陳昭明《AI Engineering 實戰》書附程式碼（企業 AI 工程與治理實務對照）', AIE_BOOK)
        if re.search(r'AI ?Agent|Agentic|MCP|Model Context|Solution Graph|A2A|Vibe Coding|Claude Code|Copilot|Cursor|Skill|Tool Calling|多代理|Context Engineering|上下文工程|提示鏈|Prompt Chaining', text):
            return ('陳昭明《AI Engineering 實戰》書附程式碼（代理／協定／軟體工程對照）', AIE_BOOK)
        if re.search(r'生成式|LLM|大型語言模型|提示|Prompt|RAG|檢索增強|微調|Fine-?tun|Token|API|ChatGPT|Few-?shot|CoT|思維鏈|SFT|RFT|RLHF|語言模型|文字生成', text):
            return ('陳昭明《ChatGPT 完整解析：API 實測與企業應用實戰》書附程式碼（提示／API 對照）', GPT_BOOK)
        if re.search(r'擴散|Diffusion|影像|語音|多模態|CLIP|DINO|深度學習|神經網路|GAN|VAE', text):
            return ('陳昭明《深度學習 -- 最佳入門邁向 AI 專題實戰 2/e》書附程式碼（模型實作對照）', DL_BOOK)
        if re.search(r'AutoML|自動特徵|自動調參|機器學習|分類|迴歸|叢集', text):
            return ('陳昭明《Scikit-learn 詳解與企業應用》書附程式碼（模型與調校對照）', SK_BOOK)
        return ('陳昭明《AI Engineering 實戰》書附程式碼（AI 工程實務對照）', AIE_BOOK)

    # first subject: Agent / governance -> AI Engineering; LLM -> ChatGPT;
    # deep learning -> DL book; classical ML -> Scikit-learn book by chapter.
    if re.search(r'AI ?Agent|Agentic|MCP|Model Context|Solution Graph|A2A|Vibe Coding|Claude Code|Copilot|Cursor|Tool Calling|多代理|Context Engineering|上下文工程', text):
        return ('陳昭明《AI Engineering 實戰》書附程式碼（代理／協定／軟體工程對照）', AIE_BOOK)
    if re.search(r'AI ?治理|AI治理|人在迴圈|Human-.{0,4}-the-loop|人類監督|監督機制|透明|可問責|倫理|隱私|個資(?!料)|資安|風險管理|法規|監理|沙盒|實驗環境|公平|偏見|歧視|永續|社會責任|可信賴', text):
        return ('陳昭明《AI Engineering 實戰》書附程式碼（企業 AI 工程與治理實務對照）', AIE_BOOK)
    if re.search(r'Transformer|Flash ?Attention|大型語言模型|\bLLM\b|生成式|RAG|檢索增強|提示|Prompt|Few-?shot|CoT|思維鏈|微調|Fine-?tun|PEFT|LoRA|RLHF|GRPO|SFT|RFT|Token|ChatGPT|幻覺|Hallucination|語音辨識|\bASR\b', text):
        if re.search(r'擴散|Diffusion|(?<![A-Za-z])GAN(?![A-Za-z])|生成對抗|(?<![A-Za-z])VAE(?![A-Za-z])|變分自編碼|Autoencoder|自編碼|(?<![A-Za-z])CLIP(?![A-Za-z])|(?<![A-Za-z])DINO(?![A-Za-z])|自監督|剪枝|Pruning|模型量化|量化模型|Quantization|災難性遺忘|顯著性圖|Saliency|電腦視覺|CNN|卷積|RNN|LSTM|循環神經網路|深度學習|神經網路|強化式學習|Reinforcement|Q-?Learning|知識蒸餾|多模態', text):
            return ('陳昭明《深度學習 -- 最佳入門邁向 AI 專題實戰 2/e》書附程式碼（深度學習與應用對照）', DL_BOOK)
        return ('陳昭明《ChatGPT 完整解析：API 實測與企業應用實戰》書附程式碼（提示／API 對照）', GPT_BOOK)
    if re.search(r'擴散|Diffusion|(?<![A-Za-z])GAN(?![A-Za-z])|生成對抗|(?<![A-Za-z])VAE(?![A-Za-z])|變分自編碼|Autoencoder|自編碼|(?<![A-Za-z])CLIP(?![A-Za-z])|(?<![A-Za-z])DINO(?![A-Za-z])|自監督|RLHF|GRPO|微調|PEFT|LoRA|剪枝|Pruning|模型量化|量化模型|Quantization|災難性遺忘|顯著性圖|Saliency|電腦視覺|CNN|卷積|RNN|LSTM|循環神經網路|深度學習|神經網路|強化式學習|Reinforcement|Q-?Learning|知識蒸餾|多模態', text):
        return ('陳昭明《深度學習 -- 最佳入門邁向 AI 專題實戰 2/e》書附程式碼（深度學習與應用對照）', DL_BOOK)
    ch = None
    for _, _, sk_ch in matched_rules:
        if sk_ch:
            ch = sk_ch
            break
    if ch:
        chap = BOOK_SK.get(ch, '第 1 章 入門')
        return ('陳昭明《Scikit-learn 詳解與企業應用》%s（書附程式碼對照）' % chap, SK_BOOK)
    return None


def parse_sections(text):
    """Return (table_start, table_end) line indices of 查證來源 table rows."""
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.startswith('### 查證來源'):
            start = i
            break
    if start is None:
        return lines, None, None
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if lines[j].startswith('## ') or lines[j].startswith('### '):
            end = j
            break
    row_start = None
    last_row = None
    for j in range(start + 1, end):
        if lines[j].startswith('|'):
            if row_start is None:
                row_start = j
            last_row = j
    return lines, row_start, last_row


def existing_urls(lines):
    urls = set()
    for line in lines:
        if line.startswith('|') and 'http' in line:
            for u in re.findall(r'https?://[^\s|;；)）]+', line):
                urls.add(u.rstrip('.,'))
    return urls


def code_matches(text):
    out = []
    for regex, concept, title, url in CODE_RULES:
        if re.search(regex, text, re.I):
            out.append((concept, title, url))
    return out


def build_code_rows(set_name, num, stem_core, kw_line, text, chosen, subj):
    """Code-source rows for the answer and each option (copy-paste starting points)."""
    choices = CHOICES.get((set_name, num), {})
    m = re.search(r'官方答案[：:]\s*\**\s*([A-D])', text)
    ans = m.group(1) if m else ''
    rows = []
    used = set()
    if ans:
        ctext = (choices.get(ans) or '').strip()
        pick = None
        for c in code_matches(stem_core + ' ' + ctext):
            if c[2] not in used:
                pick = c
                break
        if not pick:
            for c in code_matches(stem_core + ' ' + kw_line):
                if c[2] not in used:
                    pick = c
                    break
        if not pick:
            if chosen:
                pick = ('延伸範例', chosen[0][0], chosen[0][1])
        if not pick:
            fb = FALLBACK_FIRST if subj == '第一科' else FALLBACK_SECOND
            pick = ('延伸範例', fb[0][0], fb[0][1])
        used.add(pick[2])
        rows.append(('正解 %s' % ans, pick[0], pick[1], pick[2]))
    for L in 'ABCD':
        if L == ans:
            continue
        ctext = (choices.get(L) or '').strip()
        if not ctext:
            continue
        pick = None
        for c in code_matches(ctext):
            if c[2] not in used:
                pick = c
                break
        if not pick:
            continue
        used.add(pick[2])
        rows.append(('選項 %s' % L, pick[0], pick[1], pick[2]))
    return rows


def strip_code_section(lines):
    out = []
    skip = False
    for l in lines:
        if l.startswith('## 程式碼來源'):
            skip = True
            continue
        if skip:
            if l.startswith('## '):
                skip = False
            else:
                continue
        out.append(l)
    return out


def is_generated_row(line):
    """Rows emitted by this script on DATE or NEW_DATE (safe to rebuild)."""
    if not line.startswith('|'):
        return False
    if DATE not in line and NEW_DATE not in line:
        return False
    return ('延伸知識：' in line or '已列入對照：' in line)


def process_file(path, set_name, num, dry_run=False):
    text = open(path, encoding='utf-8', newline='').read()
    lines = text.splitlines()
    # Drop rows generated by this script on DATE / NEW_DATE (re-added deterministically below).
    lines = [l for l in lines if not is_generated_row(l)]
    lines = strip_code_section(lines)
    joined = '\n'.join(lines)
    l2, row_start, last_row = parse_sections(joined)
    if row_start is None:
        return 0, ['no 查證來源 table']
    lines = l2
    urls = existing_urls(lines)
    stem = STEMS.get((set_name, num), '')
    # Ignore option text when it is embedded in the stem, to avoid keyword false hits.
    stem_core = re.split(r'\s*[-–—]?\s*[（(]A[）)]', stem)[0].strip()
    subj = '第一科' if '第一科' in set_name else '第二科'
    kw_line = ''
    for i, l in enumerate(lines):
        if l.startswith('## 1. 場景與關鍵字'):
            first = ''
            for k in range(i + 1, len(lines)):
                s = lines[k].strip()
                if s.startswith('## '):
                    break
                if not s:
                    continue
                if not first:
                    first = s
                if '關鍵字' in s:
                    kw_line = s
                    break
            if not kw_line:
                kw_line = first
            break
    search_text = stem_core + ' ' + kw_line

    matched = []
    seen_rule_urls = set()
    candidates = []
    for regex, entries, sk_ch in RULES:
        if re.search(regex, search_text, re.I):
            matched.append((regex, entries, sk_ch))
            for claim, url, kind in entries:
                if url in seen_rule_urls:
                    continue
                seen_rule_urls.add(url)
                candidates.append((claim, url, kind))

    # pick up to 2 new code-source supplements (prefer first matching specific rules)
    chosen = []
    for claim, url, kind in candidates:
        if url in urls:
            continue
        if any(url == u for _, u, _ in chosen):
            continue
        chosen.append((claim, url, kind))
        if len(chosen) >= 2:
            break
    if not chosen and not matched:
        fb = FALLBACK_FIRST if subj == '第一科' else FALLBACK_SECOND
        for claim, url, kind in fb:
            if url not in urls:
                chosen.append((claim, url, kind))

    new_rows = []
    book = choose_book(subj, search_text, matched)
    if book and book[1] not in urls:
        claim, url = book
        new_rows.append('| %s | %s | %s |' % (claim, url, st('book')))
    pt = PT_ROWS.get((set_name, num))
    if pt:
        pt_claim, pt_url = pt
        if pt_url not in urls:
            pt_status = '已列入對照：書目與程式碼（%s）' % NEW_DATE
            new_rows.append('| %s | %s | %s |' % (pt_claim, pt_url, pt_status))
    for claim, url, kind in chosen:
        new_rows.append('| %s | %s | %s |' % (claim, url, st(kind)))
    if new_rows:
        lines[last_row + 1:last_row + 1] = new_rows

    code_rows = build_code_rows(set_name, num, stem_core, kw_line,
                                joined, chosen, subj)
    code_lines = ['## 程式碼來源（答案與選項）', '',
                  '| 對應 | 概念 | 程式碼來源 | URL |', '|---|---|---|---|']
    for who, concept, title, url in code_rows:
        code_lines.append('| %s | %s | %s | %s |' % (who, concept, title, url))
    code_lines.append('')
    # insert before the closing 限制聲明 section when present
    ins = None
    for i, l in enumerate(lines):
        if l.startswith('## 限制聲明'):
            ins = i
            break
    if ins is None:
        lines.extend(code_lines)
    else:
        lines[ins:ins] = code_lines

    out = '\n'.join(lines)
    if text.endswith('\n') or True:
        out += '\n'
    if out == text:
        return 0, []
    all_rows = new_rows + ['CODE | %s | %s | %s' % (w, t, u) for w, c, t, u in code_rows]
    if dry_run:
        return len(all_rows), all_rows
    open(path, 'w', encoding='utf-8', newline='\n').write(out)
    return len(all_rows), all_rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--report', default='')
    args = ap.parse_args()
    base = find_base()
    total_rows = 0
    total_files = 0
    changed_files = 0
    report = []
    for set_name in sorted(os.listdir(base)):
        sp = os.path.join(base, set_name)
        if not os.path.isdir(sp):
            continue
        for f in sorted(os.listdir(sp)):
            if not f.endswith('.md'):
                continue
            m = re.match(r'^\((\d+)\)', f)
            if not m:
                continue
            num = int(m.group(1))
            total_files += 1
            n, rows = process_file(os.path.join(sp, f), set_name, num, args.dry_run)
            if n:
                changed_files += 1
                total_rows += n
                report.append({'set': set_name, 'q': num, 'rows': rows})
    print('files scanned: %d, files changed: %d, rows added: %d' % (total_files, changed_files, total_rows))
    if args.report:
        json.dump(report, open(args.report, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    main()
