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
from urllib.parse import quote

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

# ---------------------------------------------------------------- course sources
# 2026-12-26：林軒田《機器學習基石》《機器學習技法》與李宏毅「機器學習 2021 Spring」課程筆記對照表。
# 僅列逐題核對後，題幹／正解／選項主題確實對應之講次或章節者；
# 無明確對應章節（如 LSTM、PCA、CLIP、擴散模型、RAG、LoRA、prompt injection 等）不列。
# 2026-12-29：依使用者指示，林軒田、李宏毅為第一科出題老師，課程對照列只列於第一科題目，
# 作為第一科出處對照；第二科不列。林軒田講義改連官方 MOOC 投影片，本站不儲存 PDF 副本。
COURSE_DATE = '2026-12-26'
COURSE_STATUS = '已列入對照：課程筆記與講義（%s）' % COURSE_DATE
COURSE_BASE = 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/'
LIN_MOOC_BASE = 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/'

LI_CHAPTERS = {
    '01': '01-機器學習基本概念簡介',
    '02.1': '02.1-DeepLearning-General Guidance',
    '02.2': '02.2-DeepLearning-類神經網路優化技巧',
    '02.3': '02.3-DeepLearning-Loss of Classification',
    '03': '03-CNN（卷積神經網路）',
    '04': '04-Self-attention',
    '05': '05-Transformer',
    '06': '06-Generative Adversarial Network（GAN）',
    '07': '07-Self-Supervised Learning（BERT）',
    '08': '08-Auto-encoder',
    '10': '10-Explainable ML',
    '11': '11-Domain Adaptation',
    '12': '12-Reinforcement Learning（強化學習）',
    '13': '13-Life Long Learning（終身學習）',
    '14': '14-Network Compression',
    '15': '15-Meta Learning（元學習）',
}


def li_url(chap, uid):
    folder = LI_CHAPTERS[chap]
    return (COURSE_BASE + 'li-hung-yi-ml2021/' + quote(folder) + '/'
            + quote(folder + '.html') + '#' + uid)


LIN_COURSE_FILES = {
    'F03': ('林軒田《機器學習基石》第 03 講 Types of Learning（監督式／非監督式／半監督式／強化式學習）',
           LIN_MOOC_BASE + '03_handout.pdf'),
    'F09': ('林軒田《機器學習基石》第 09 講 Linear Regression（線性迴歸與平方誤差）',
           LIN_MOOC_BASE + '09_handout.pdf'),
    'F10': ('林軒田《機器學習基石》第 10 講 Logistic Regression（以 sigmoid 輸出 0～1 機率的二元分類）',
           LIN_MOOC_BASE + '10_handout.pdf'),
    'F13': ('林軒田《機器學習基石》第 13 講 Hazard of Overfitting（過擬合與泛化風險）',
           LIN_MOOC_BASE + '13_handout.pdf'),
    'F14': ('林軒田《機器學習基石》第 14 講 Regularization（L1／L2 正則化與稀疏性）',
           LIN_MOOC_BASE + '14_handout.pdf'),
    'F15': ('林軒田《機器學習基石》第 15 講 Validation（驗證集與交叉驗證）',
           LIN_MOOC_BASE + '15_handout.pdf'),
    'F16': ('林軒田《機器學習基石》第 16 講 Three Learning Principles（Data Snooping 等資料使用原則）',
           LIN_MOOC_BASE + '16_handout.pdf'),
    'T01': ('林軒田《機器學習技法》第 01 講 Linear Support Vector Machine（最大間隔 margin 設計）',
           LIN_MOOC_BASE + '201_handout.pdf'),
    'T09': ('林軒田《機器學習技法》第 09 講 Decision Tree（修剪 pruned decision tree 與正則化避免過擬合）',
           LIN_MOOC_BASE + '209_handout.pdf'),
    'T10': ('林軒田《機器學習技法》第 10 講 Random Forest（隨機森林與 permutation feature importance）',
           LIN_MOOC_BASE + '210_handout.pdf'),
    'T13': ('林軒田《機器學習技法》第 13 講 Deep Learning（多層神經網路逐層抽取特徵）',
           LIN_MOOC_BASE + '213_handout.pdf'),
    'F01': ('林軒田《機器學習基石》第 01 講 The Learning Problem（學習問題的組成）',
           LIN_MOOC_BASE + '01_handout.pdf'),
    'F02': ('林軒田《機器學習基石》第 02 講 Learning to Answer Yes/No（感知機 PLA）',
           LIN_MOOC_BASE + '02_handout.pdf'),
    'F04': ('林軒田《機器學習基石》第 04 講 Feasibility of Learning（學習可行性）',
           LIN_MOOC_BASE + '04_handout.pdf'),
    'F05': ('林軒田《機器學習基石》第 05 講 Training versus Testing（訓練與測試分佈）',
           LIN_MOOC_BASE + '05_handout.pdf'),
    'F06': ('林軒田《機器學習基石》第 06 講 Theory of Generalization（泛化理論）',
           LIN_MOOC_BASE + '06_handout.pdf'),
    'F07': ('林軒田《機器學習基石》第 07 講 The VC Dimension',
           LIN_MOOC_BASE + '07_handout.pdf'),
    'F08': ('林軒田《機器學習基石》第 08 講 Noise and Error（雜訊與錯誤衡量）',
           LIN_MOOC_BASE + '08_handout.pdf'),
    'F11': ('林軒田《機器學習基石》第 11 講 Linear Models for Classification（線性分類模型與 softmax）',
           LIN_MOOC_BASE + '11_handout.pdf'),
    'F12': ('林軒田《機器學習基石》第 12 講 Nonlinear Transformation（非線性特徵轉換）',
           LIN_MOOC_BASE + '12_handout.pdf'),
    'T02': ('林軒田《機器學習技法》第 02 講 Dual Support Vector Machine',
           LIN_MOOC_BASE + '202_handout.pdf'),
    'T03': ('林軒田《機器學習技法》第 03 講 Kernel Support Vector Machine（核函數）',
           LIN_MOOC_BASE + '203_handout.pdf'),
    'T04': ('林軒田《機器學習技法》第 04 講 Soft-Margin Support Vector Machine',
           LIN_MOOC_BASE + '204_handout.pdf'),
    'T05': ('林軒田《機器學習技法》第 05 講 Kernel Logistic Regression',
           LIN_MOOC_BASE + '205_handout.pdf'),
    'T06': ('林軒田《機器學習技法》第 06 講 Support Vector Regression',
           LIN_MOOC_BASE + '206_handout.pdf'),
    'T07': ('林軒田《機器學習技法》第 07 講 Blending and Bagging（bootstrap aggregating）',
           LIN_MOOC_BASE + '207_handout.pdf'),
    'T08': ('林軒田《機器學習技法》第 08 講 Adaptive Boosting（AdaBoost）',
           LIN_MOOC_BASE + '208_handout.pdf'),
    'T11': ('林軒田《機器學習技法》第 11 講 Gradient Boosted Decision Tree（梯度提升樹）',
           LIN_MOOC_BASE + '211_handout.pdf'),
    'T12': ('林軒田《機器學習技法》第 12 講 Neural Network（神經網路與反向傳播訓練）',
           LIN_MOOC_BASE + '212_handout.pdf'),
    'T14': ('林軒田《機器學習技法》第 14 講 Radial Basis Function Network（含 k-means clustering）',
           LIN_MOOC_BASE + '214_handout.pdf'),
    'T15': ('林軒田《機器學習技法》第 15 講 Matrix Factorization（矩陣分解與推薦系統、類別特徵編碼）',
           LIN_MOOC_BASE + '215_handout.pdf'),
    'T16': ('林軒田《機器學習技法》第 16 講 Finale（機器學習技法總結）',
           LIN_MOOC_BASE + '216_handout.pdf'),
}

LI_COURSE_SECTIONS = {
    'L01_1.1': ('李宏毅「機器學習 2021 Spring」第 01 章 1.1 Regression（迴歸輸出為一個數值）',
           li_url('01', '975f2bd5-96c2-4974-9f5c-f499134bac41')),
    'L01_1.3': ('李宏毅「機器學習 2021 Spring」第 01 章 1.3 Structured Learning（機器產生有結構的輸出）',
           li_url('01', '0f632c10-367f-4c04-88fd-5026ccc990cb')),
    'L01_step2': ('李宏毅「機器學習 2021 Spring」第 01 章 Step 2：Define Loss from Training Data（MAE、MSE、Cross-entropy 等損失函數）',
           li_url('01', '17f6d6be-7544-40b1-a533-3f328c1ce5be')),
    'L01_step3': ('李宏毅「機器學習 2021 Spring」第 01 章 Step 3：Optimization（以梯度下降最小化 loss 並更新參數）',
           li_url('01', '0f26c415-62a8-4e76-9310-b24b394975ac')),
    'L01_2.4': ('李宏毅「機器學習 2021 Spring」第 01 章 2.4 ReLU（以 ReLU 作為啟動函數）',
           li_url('01', '51375c3b-d5f2-4ee5-8387-a936e728c4e9')),
    'L01_3': ('李宏毅「機器學習 2021 Spring」第 01 章 3. 引入 Deep Learning（多層神經網路自動學習抽象特徵）',
           li_url('01', 'fcdd40f4-8e31-4d07-88ca-45fed7032df4')),
    'L02.1_2.2.1': ('李宏毅「機器學習 2021 Spring」第 02.1 章 2.2.1 Overfitting（以 Data Augmentation 等方式增加訓練資料）',
           li_url('02.1', '928c829d-044c-4413-b8ac-ee4aa843e049')),
    'L02.1_2.4': ('李宏毅「機器學習 2021 Spring」第 02.1 章 2.4 Bias-Complexity Trade-off（模型複雜度與偏差／變異的權衡）',
           li_url('02.1', 'a3ebd3ad-2ff2-435e-8912-7afcca36a9c9')),
    'L02.1_2.5': ('李宏毅「機器學習 2021 Spring」第 02.1 章 2.5 Cross Validation（以 validation set 選模型，避免在 public testing set 上過擬合）',
           li_url('02.1', '6893be40-2e43-49ea-8731-c16a2ce2c3eb')),
    'L02.1_2.6': ('李宏毅「機器學習 2021 Spring」第 02.1 章 2.6 N-fold Cross Validation（切 N 等份輪流驗證）',
           li_url('02.1', '2b29a96b-9a0d-43f6-bc0f-30427f858771')),
    'L02.2_3.1': ('李宏毅「機器學習 2021 Spring」第 02.2 章 3.1 方法三：Adam = RMSProp + Momentum（最常用的策略）',
           li_url('02.2', '9aa3050b-efe2-4420-ae64-95edc7b0b9cd')),
    'L02.2_4': ('李宏毅「機器學習 2021 Spring」第 02.2 章 4. Batch Normalization（批次正規化）',
           li_url('02.2', '754a4abe-63ad-4239-81c7-69258e2894f2')),
    'L02.2_4.1': ('李宏毅「機器學習 2021 Spring」第 02.2 章 4.1 Feature Normalization（對不同特徵的同一維度標準化）',
           li_url('02.2', '4627876a-a03a-4b9e-bbf3-e5c09f718c91')),
    'L02.3_1': ('李宏毅「機器學習 2021 Spring」第 02.3 章 1. Classification as Regression（把類別編號當成迴歸目標的問題）',
           li_url('02.3', '5ebc602d-907e-43d1-8f8e-f92dcec5e75c')),
    'L02.3_2.1': ('李宏毅「機器學習 2021 Spring」第 02.3 章 2.1 Classification with softmax（以 softmax 將輸出轉為機率分佈）',
           li_url('02.3', 'f872fecb-9d4f-4a82-9065-3e61d959347e')),
    'L03_1': ('李宏毅「機器學習 2021 Spring」第 03 章 1. Image Classification（卷積神經網路處理影像分類）',
           li_url('03', '9700e659-59a4-4391-9998-adfa734d0fe3')),
    'L04_3': ('李宏毅「機器學習 2021 Spring」第 04 章 3. Self-attention 運作原理（以注意力直接建立序列前後關聯）',
           li_url('04', 'db84ae0e-ea3a-46eb-b6b3-96b5a8fa7c6c')),
    'L04_5.2': ('李宏毅「機器學習 2021 Spring」第 04 章 5.2 語音（attention matrix 的計算複雜度隨長度呈平方成長）',
           li_url('04', 'af1d5b7a-6e71-4221-afc1-b762c008463b')),
    'L04_5.3.2': ('李宏毅「機器學習 2021 Spring」第 04 章 5.3.2 Self-attention vs RNN（RNN 依序傳遞前一時點輸出的序列處理方式）',
           li_url('04', '2237571b-2c19-4356-87f2-76a8fdd1af33')),
    'L05_3': ('李宏毅「機器學習 2021 Spring」第 05 章 3. Transformer 架構（Encoder／Decoder 與自迴歸生成）',
           li_url('05', '7d26a2d4-95fc-4b84-8587-b2173f441a60')),
    'L05_3.2': ('李宏毅「機器學習 2021 Spring」第 05 章 3.2 Decoder（自迴歸逐詞生成）',
           li_url('05', '71559b18-1fb6-490c-9928-631130474c39')),
    'L06_4.3': ('李宏毅「機器學習 2021 Spring」第 06 章 4.3 Train GAN 的困難之處（對抗訓練不穩定）',
           li_url('06', 'b6a5d89d-621f-4240-85e0-bb29dbb0fc2f')),
    'L06_7.2.1': ('李宏毅「機器學習 2021 Spring」第 06 章 7.2.1 Mode Collapse（生成器只反覆產生相似樣本、缺乏多樣性）',
           li_url('06', '40b8a1a1-c3fa-49d6-935c-5b7b85bacc01')),
    'L07_5': ('李宏毅「機器學習 2021 Spring」第 07 章 5. Multi-lingual BERT（多語言預訓練與跨語言遷移）',
           li_url('07', 'c476cede-b6c1-44d2-9630-5c2a0da00587')),
    'L07_6': ('李宏毅「機器學習 2021 Spring」第 07 章 6. GPT（以 Transformer 架構用已知的詞預測下一個詞的自迴歸模型）',
           li_url('07', '87da1a39-5b86-472c-acb2-62d3a51b0dd9')),
    'L08_1.2': ('李宏毅「機器學習 2021 Spring」第 08 章 1.2 主要架構（encoder 壓縮為低維表示、decoder 重建）',
           li_url('08', 'a317d896-a4ce-4149-842a-dccec5427d15')),
    'L08_4.1': ('李宏毅「機器學習 2021 Spring」第 08 章 4.1 Generator（decoder 作為 generator 產生圖片）',
           li_url('08', '4daab126-b4cf-401b-b812-89fb49b0871f')),
    'L08_4.3': ('李宏毅「機器學習 2021 Spring」第 08 章 4.3 Anomaly Detection（以重建誤差判斷異常，且常只有正常類別資料）',
           li_url('08', '09a27d1c-0f56-4121-9ec4-c5aa6a265945')),
    'L10_1': ('李宏毅「機器學習 2021 Spring」第 10 章 1. 什麼是 Explainable ML？（法律、醫療等需說明決策理由的情境）',
           li_url('10', 'f19ede60-ac49-4838-b21c-87bc52db0636')),
    'L10_3': ('李宏毅「機器學習 2021 Spring」第 10 章 3. Goal of Explainable ML（好的解釋是人能接受的解釋）',
           li_url('10', 'e7ad4eb3-3b0a-47ff-9f47-19937bb296d3')),
    'L10_5': ('李宏毅「機器學習 2021 Spring」第 10 章 5. Outlook（以線性模型模仿黑箱模型局部行為，介紹 LIME）',
           li_url('10', 'a4462a35-3f03-47de-81e1-bc83f9a0e500')),
    'L10_4.1.2': ('李宏毅「機器學習 2021 Spring」第 10 章 4.1.2 Saliency Map：計算梯度（標示輸入中對預測影響較大的區域）',
           li_url('10', '5fbf2af0-0e6f-4fe2-b954-027d78124b53')),
    'L10_4.1.3': ('李宏毅「機器學習 2021 Spring」第 10 章 4.1.3 Saliency Map 的侷限性：Gradient Saturation',
           li_url('10', '6bbe9a19-8d6e-47dc-a804-28fad3d251d8')),
    'L11_2': ('李宏毅「機器學習 2021 Spring」第 11 章 2. Domain Shift（訓練資料與實際輸入分佈不同造成表現下降）',
           li_url('11', '0e80e3c0-ab25-4608-bebe-29634ac792d5')),
    'L11_2.1': ('李宏毅「機器學習 2021 Spring」第 11 章 2.1 輸入分佈不同（輸入特徵分佈與訓練時不同）',
           li_url('11', '60b5aa2d-9c30-48f4-9902-4b9ab6c30621')),
    'L12_1': ('李宏毅「機器學習 2021 Spring」第 12 章 1. 甚麼是 RL？（透過與環境互動的獎勵訊號調整策略）',
           li_url('12', '97bfb8c0-6dc5-452c-bf1d-0f710901f74b')),
    'L12_2.4.2': ('李宏毅「機器學習 2021 Spring」第 12 章 2.4.2 Exploration（增加隨機性探索其他 action）',
           li_url('12', '3ba7f1fa-3402-4e7c-959c-3f2e5c9ce920')),
    'L12_5': ('李宏毅「機器學習 2021 Spring」第 12 章 5. To Learn More：DQN（Deep Q Network）',
           li_url('12', '04097f3b-3abf-4243-8862-a65ccd68fe58')),
    'L13_1.2': ('李宏毅「機器學習 2021 Spring」第 13 章 1.2 Catastrophic Forgetting（學了新任務就忘了舊任務）',
           li_url('13', '0a3fb3b7-cfb6-42a5-ac70-a89c8b93300c')),
    'L13_1.5': ('李宏毅「機器學習 2021 Spring」第 13 章 1.5 Life-long learning vs Transfer Learning（先學任務對新任務的幫助）',
           li_url('13', 'd8e54fc8-bf68-40e8-924a-6d1970bd33e9')),
    'L14_2': ('李宏毅「機器學習 2021 Spring」第 14 章 2. Network Pruning（移除重要性較低的權重參數）',
           li_url('14', 'c3fe7ce6-a106-462a-bd91-eafb658ea6c3')),
    'L14_3': ('李宏毅「機器學習 2021 Spring」第 14 章 3. Knowledge Distillation（小型模型學習大型模型行為）',
           li_url('14', 'b685e458-7736-40f8-a29b-dc180426edbd')),
    'L14_4': ('李宏毅「機器學習 2021 Spring」第 14 章 4. Parameter Quantization（降低參數表示精度以壓縮模型）',
           li_url('14', '68a6c9e7-5dea-4647-ac9e-0f8f8a9359dd')),
    'L15_6.1': ('李宏毅「機器學習 2021 Spring」第 15 章 6.1 Few-shot Image Classification（N-ways K-shot 少樣本設定）',
           li_url('15', 'ca5f59bc-74ae-4183-b609-933055deec1a')),
    'L02.3_2': ('李宏毅「機器學習 2021 Spring」第 02.3 章 2. Class as one-hot vector（以 one-hot 向量表示類別）',
           li_url('02.3', '13dba6f3-9734-42a8-8bcf-55e25c9011e6')),
    'L06_2': ('李宏毅「機器學習 2021 Spring」第 06 章 2. Generative Adversarial Network（GAN 生成器與判別器的對抗訓練）',
           li_url('06', '80372bef-4cff-4ace-ac49-78f9a0136956')),
    'L10_4.3': ('李宏毅「機器學習 2021 Spring」第 10 章 4.3 Global Explanation（模型整體決策機制與行為模式）',
           li_url('10', '4e53b32b-7020-4540-ab5d-9583704998b2')),
}

COURSE_ROWS = {}
COURSE_ROWS.update(LIN_COURSE_FILES)
COURSE_ROWS.update(LI_COURSE_SECTIONS)

LX_ROWS = {
    ('114.4-4.第一科', 4): ['F14'],
    ('114.4-4.第一科', 6): ['F14'],
    ('114.4-4.第一科', 11): ['F03'],
    ('114.4-4.第一科', 13): ['F03'],
    ('114.4-4.第一科', 17): ['F03'],
    ('114.4-4.第一科', 19): ['F09'],
    ('114.4-4.第一科', 20): ['F10'],
    ('114.4-4.第一科', 21): ['T10'],
    ('114.4-4.第一科', 40): ['F03'],
    ('114.4-4.第一科', 44): ['F03'],
    ('115.4-1.第一科', 3): ['F03'],
    ('115.4-1.第一科', 6): ['F16'],
    ('115.4-1.第一科', 30): ['F03'],
    ('115.4-1.第一科', 31): ['F03'],
    ('115.4-1.第一科', 39): ['F03'],
    ('115.4-1.第一科', 43): ['F03'],
    ('115.4-2.第一科', 2): ['F03'],
    ('115.4-2.第一科', 14): ['F15'],
    ('115.4-2.第一科', 15): ['T09'],
    ('115.4-2.第一科', 21): ['T13'],
    ('115.4-2.第一科', 22): ['F03'],
    ('115.4-2.第一科', 23): ['F09'],
    ('115.4-2.第一科', 26): ['F03'],
    ('115.4-2.第一科', 41): ['T01'],
    ('115.4-2.第一科', 45): ['T13'],
    ('115.4-3.第一科', 1): ['F03'],
    ('115.4-3.第一科', 2): ['F03'],
    ('115.4-3.第一科', 20): ['F03'],
    ('115.4-3.第一科', 22): ['F03'],
    ('115.4-3.第一科', 25): ['F15'],
    ('115.4-3.第一科', 28): ['F09'],
    ('115.4-3.第一科', 29): ['F15'],
    ('115.4-3.第一科', 31): ['F09'],
    ('115.4-3.第一科', 36): ['T10'],
    ('115.4-4.第一科', 2): ['F03'],
    ('115.4-4.第一科', 18): ['F03'],
    ('115.4-4.第一科', 19): ['F13', 'F15'],
    ('115.4-4.第一科', 20): ['F09'],
    ('115.4-4.第一科', 22): ['F03'],
    ('115.4-4.第一科', 25): ['F03'],
    ('115.4-4.第一科', 27): ['T01'],
    ('115.4-4.第一科', 28): ['T09'],
}

LH_ROWS = {
    ('114.4-4.第一科', 5): ['L02.1_2.4'],
    ('114.4-4.第一科', 16): ['L04_5.3.2'],
    ('114.4-4.第一科', 17): ['L12_1'],
    ('114.4-4.第一科', 18): ['L12_5'],
    ('114.4-4.第一科', 19): ['L01_step2'],
    ('114.4-4.第一科', 22): ['L08_1.2'],
    ('114.4-4.第一科', 26): ['L13_1.2'],
    ('114.4-4.第一科', 27): ['L14_2'],
    ('114.4-4.第一科', 28): ['L04_5.2'],
    ('114.4-4.第一科', 29): ['L10_5'],
    ('114.4-4.第一科', 30): ['L10_3'],
    ('114.4-4.第一科', 33): ['L08_4.3'],
    ('114.4-4.第一科', 39): ['L01_step2'],
    ('114.4-4.第一科', 41): ['L02.3_2'],
    ('114.4-4.第一科', 43): ['L02.2_4.1'],
    ('114.4-4.第一科', 47): ['L01_2.4'],
    ('114.4-4.第二科', 37): ['L11_2'],
    ('114.4-4.第二科', 41): ['L11_2'],
    ('114.4-4.第二科', 42): ['L14_3'],
    ('115.4-1.第一科', 7): ['L02.3_2'],
    ('115.4-1.第一科', 9): ['L02.3_2.1'],
    ('115.4-1.第一科', 10): ['L08_4.1'],
    ('115.4-1.第一科', 12): ['L05_3', 'L07_6'],
    ('115.4-1.第一科', 19): ['L12_1'],
    ('115.4-1.第一科', 20): ['L02.1_2.2.1'],
    ('115.4-1.第一科', 22): ['L08_4.3'],
    ('115.4-1.第一科', 26): ['L10_5'],
    ('115.4-1.第一科', 29): ['L10_4.1.2'],
    ('115.4-1.第一科', 33): ['L04_5.3.2'],
    ('115.4-1.第一科', 45): ['L01_2.4'],
    ('115.4-1.第一科', 47): ['L01_1.3'],
    ('115.4-1.第一科', 48): ['L03_1'],
    ('115.4-1.第一科', 49): ['L13_1.5'],
    ('115.4-1.第二科', 5): ['L05_3', 'L05_3.2'],
    ('115.4-1.第二科', 10): ['L14_3'],
    ('115.4-1.第二科', 30): ['L15_6.1'],
    ('115.4-1.第二科', 35): ['L05_3', 'L05_3.2', 'L07_6'],
    ('115.4-1.第二科', 48): ['L11_2'],
    ('115.4-2.第一科', 14): ['L02.1_2.5', 'L02.1_2.6'],
    ('115.4-2.第一科', 16): ['L08_4.3'],
    ('115.4-2.第一科', 21): ['L01_3'],
    ('115.4-2.第一科', 23): ['L01_step2'],
    ('115.4-2.第一科', 24): ['L12_2.4.2'],
    ('115.4-2.第一科', 25): ['L04_5.3.2'],
    ('115.4-2.第一科', 27): ['L08_4.3'],
    ('115.4-2.第一科', 28): ['L02.2_4'],
    ('115.4-2.第一科', 30): ['L10_4.1.2'],
    ('115.4-2.第一科', 32): ['L10_5'],
    ('115.4-2.第一科', 36): ['L01_step2', 'L01_step3'],
    ('115.4-2.第一科', 37): ['L10_4.1.2'],
    ('115.4-2.第一科', 38): ['L08_4.3'],
    ('115.4-2.第一科', 40): ['L06_2'],
    ('115.4-2.第一科', 42): ['L10_5'],
    ('115.4-2.第一科', 45): ['L03_1'],
    ('115.4-2.第一科', 47): ['L06_7.2.1'],
    ('115.4-2.第一科', 48): ['L11_2'],
    ('115.4-2.第二科', 27): ['L05_3.2'],
    ('115.4-2.第二科', 50): ['L10_1'],
    ('115.4-3.第一科', 8): ['L03_1'],
    ('115.4-3.第一科', 10): ['L02.2_4.1'],
    ('115.4-3.第一科', 21): ['L04_5.3.2'],
    ('115.4-3.第一科', 23): ['L04_5.3.2'],
    ('115.4-3.第一科', 25): ['L02.1_2.6'],
    ('115.4-3.第一科', 26): ['L01_step3'],
    ('115.4-3.第一科', 27): ['L01_1.1'],
    ('115.4-3.第一科', 28): ['L01_1.1'],
    ('115.4-3.第一科', 29): ['L02.1_2.6'],
    ('115.4-3.第一科', 31): ['L01_step2'],
    ('115.4-3.第一科', 32): ['L04_5.3.2', 'L05_3'],
    ('115.4-3.第一科', 33): ['L01_step2'],
    ('115.4-3.第一科', 35): ['L10_4.3'],
    ('115.4-3.第一科', 40): ['L06_7.2.1'],
    ('115.4-3.第一科', 43): ['L04_5.2'],
    ('115.4-3.第一科', 44): ['L14_4'],
    ('115.4-3.第一科', 45): ['L10_5'],
    ('115.4-3.第一科', 46): ['L10_4.1.2'],
    ('115.4-3.第一科', 47): ['L07_5'],
    ('115.4-3.第二科', 35): ['L11_2', 'L11_2.1'],
    ('115.4-3.第二科', 45): ['L10_5'],
    ('115.4-4.第一科', 9): ['L02.3_2'],
    ('115.4-4.第一科', 19): ['L02.1_2.5'],
    ('115.4-4.第一科', 20): ['L01_1.1', 'L02.3_1'],
    ('115.4-4.第一科', 21): ['L02.2_3.1'],
    ('115.4-4.第一科', 25): ['L12_1'],
    ('115.4-4.第一科', 26): ['L02.3_1'],
    ('115.4-4.第一科', 30): ['L10_5'],
    ('115.4-4.第一科', 31): ['L10_4.1.3'],
    ('115.4-4.第一科', 33): ['L14_4'],
    ('115.4-4.第一科', 36): ['L06_7.2.1', 'L06_4.3'],
    ('115.4-4.第一科', 40): ['L08_1.2'],
    ('115.4-4.第一科', 43): ['L04_5.2'],
}

# 2026-12-29 布丁稽核補充（待人工確認）：第一科 250 題全量對照林軒田／李宏毅，
# 含題幹／正解與選項概念（選項列 claim 以「選項X概念對照」標明用途，不與正解來源混列）；
# 站內課程章節無對應者，補官方網路課程頁／講義（claim 標網路補充與查閱日 2026-12-29）。
# 每筆 (claim, url, category)；category=site 為站內課程列、web 為網路補充列。
EXTRA_COURSE_ROWS = {
    ('114.4-4.第一科', 2): [
        ('題幹／正解對照：林軒田《機器學習基石》第 12 講 Nonlinear Transformation（二次特徵轉換含特徵交互項）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/12_handout.pdf', 'site'),
        ('選項A概念對照：李宏毅「機器學習 2021 Spring」第 02.3 章 2. Class as one-hot vector（以 one-hot 向量表示類別）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.3-DeepLearning-Loss%20of%20Classification/02.3-DeepLearning-Loss%20of%20Classification.html#13dba6f3-9734-42a8-8bcf-55e25c9011e6', 'site'),
        ('選項B概念對照：李宏毅「機器學習 2021 Spring」第 02.2 章 4.1 Feature Normalization（對不同特徵的同一維度標準化）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7.html#4627876a-a03a-4b9e-bbf3-e5c09f718c91', 'site'),
        ('選項A概念對照：林軒田《機器學習技法》第 15 講 Matrix Factorization（類別特徵的 one-hot／binary vector encoding）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/215_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 5): [
        ('題幹／正解對照：林軒田《機器學習基石》第 13 講 Hazard of Overfitting（模型複雜度、雜訊與資料量造成的過擬合／欠擬合）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/13_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 7): [
        ('題幹／正解對照：李宏毅「機器學習 2017 Spring」ML Lecture 4: Classification（Generative Model 與 Naive Bayes Classifier）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/2017-spring.php', 'web'),
    ],
    ('114.4-4.第一科', 8): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 07 章 6. GPT（以 Transformer 用已知詞預測下一個詞的自迴歸語言模型）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/07-Self-Supervised%20Learning%EF%BC%88BERT%EF%BC%89/07-Self-Supervised%20Learning%EF%BC%88BERT%EF%BC%89.html#87da1a39-5b86-472c-acb2-62d3a51b0dd9', 'site'),
        ('選項C概念對照：李宏毅「機器學習 2021 Spring」第 12 章 5. To Learn More：DQN（Deep Q Network）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89.html#04097f3b-3abf-4243-8862-a65ccd68fe58', 'site'),
        ('選項A概念對照：林軒田《機器學習技法》第 09 講 Decision Tree（決策樹分類）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/209_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 11): [
        ('題幹／正解對照：李宏毅「機器學習 2017 Spring」ML Lecture 13: Unsupervised Learning（Clustering 與 Dimension Reduction）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/2017-spring.php', 'web'),
    ],
    ('114.4-4.第一科', 13): [
        ('題幹／正解對照：李宏毅「機器學習 2017 Spring」ML Lecture 13: Unsupervised Learning（Clustering 與 Dimension Reduction）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/2017-spring.php', 'web'),
        ('選項B概念對照：李宏毅「機器學習 2021 Spring」第 12 章 1. 甚麼是 RL？（透過與環境互動的獎勵訊號調整策略）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89.html#97bfb8c0-6dc5-452c-bf1d-0f710901f74b', 'site'),
    ],
    ('114.4-4.第一科', 15): [
        ('題幹／正解對照：林軒田《機器學習技法》第 14 講 Radial Basis Function Network（含 k-means clustering）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/214_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 16): [
        ('題幹／正解對照：林軒田《機器學習技法》第 12 講 Neural Network（反向傳播與梯度傳遞）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/212_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 17): [
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 13 章 1.5 Life-long learning vs Transfer Learning（先學任務對新任務的幫助）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/13-Life%20Long%20Learning%EF%BC%88%E7%B5%82%E8%BA%AB%E5%AD%B8%E7%BF%92%EF%BC%89/13-Life%20Long%20Learning%EF%BC%88%E7%B5%82%E8%BA%AB%E5%AD%B8%E7%BF%92%EF%BC%89.html#d8e54fc8-bf68-40e8-924a-6d1970bd33e9', 'site'),
    ],
    ('114.4-4.第一科', 18): [
        ('題幹／正解對照：林軒田《機器學習基石》第 03 講 Types of Learning（監督式／非監督式／半監督式／強化式學習）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/03_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 19): [
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 08 章 Auto-encoder（VAE 以 KL 散度約束潛在分布接近單位高斯）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/08-Auto-encoder/08-Auto-encoder.html', 'site'),
        ('選項B概念對照：林軒田《機器學習基石》第 10 講 Logistic Regression（cross-entropy 誤差）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/10_handout.pdf', 'site'),
        ('選項C概念對照：林軒田《機器學習技法》第 01 講 Linear Support Vector Machine（hinge／最大間隔誤差設計）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/201_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 20): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 02.3 章 2.1 Classification with softmax（以 softmax 將輸出轉為機率分佈）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.3-DeepLearning-Loss%20of%20Classification/02.3-DeepLearning-Loss%20of%20Classification.html#f872fecb-9d4f-4a82-9065-3e61d959347e', 'site'),
        ('選項D概念對照：李宏毅「機器學習 2017 Spring」ML Lecture 13: Unsupervised Learning（K-means Clustering）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/2017-spring.php', 'web'),
        ('選項B概念對照：林軒田《機器學習技法》第 01 講 Linear Support Vector Machine（最大間隔 margin 設計）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/201_handout.pdf', 'site'),
        ('選項C概念對照：林軒田《機器學習技法》第 09 講 Decision Tree（決策樹分類）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/209_handout.pdf', 'site'),
        ('選項D概念對照：林軒田《機器學習技法》第 14 講 Radial Basis Function Network（含 k-means clustering）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/214_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 21): [
        ('選項A概念對照：林軒田《機器學習基石》第 10 講 Logistic Regression（以 sigmoid 輸出 0～1 機率的二元分類）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/10_handout.pdf', 'site'),
        ('選項B概念對照：林軒田《機器學習技法》第 01 講 Linear Support Vector Machine（最大間隔 margin 設計）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/201_handout.pdf', 'site'),
        ('選項C概念對照：林軒田《機器學習技法》第 09 講 Decision Tree（決策樹分類）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/209_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 22): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 08 章 Auto-encoder（VAE：編碼為潛在分布、解碼重建並可生成）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/08-Auto-encoder/08-Auto-encoder.html', 'site'),
        ('選項D概念對照：林軒田《機器學習技法》第 01 講 Linear Support Vector Machine（最大間隔 margin 設計）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/201_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 24): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 07 章 6. GPT（以 Transformer 架構用已知的詞預測下一個詞的自迴歸模型）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/07-Self-Supervised%20Learning%EF%BC%88BERT%EF%BC%89/07-Self-Supervised%20Learning%EF%BC%88BERT%EF%BC%89.html#87da1a39-5b86-472c-acb2-62d3a51b0dd9', 'site'),
        ('題幹／正解對照：林軒田《機器學習技法》第 13 講 Deep Learning（多層神經網路逐層抽取特徵）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/213_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 25): [
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 02.1 章 General Guidance（Overfitting 解法含 Regularization）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.1-DeepLearning-General%20Guidance/02.1-DeepLearning-General%20Guidance.html', 'site'),
        ('選項D概念對照：林軒田《機器學習基石》第 14 講 Regularization（L1／L2 正則化與稀疏性）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/14_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 26): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 07 章 Self-Supervised Learning（BERT 預訓練後 fine-tune 下游任務）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/07-Self-Supervised%20Learning%EF%BC%88BERT%EF%BC%89/07-Self-Supervised%20Learning%EF%BC%88BERT%EF%BC%89.html', 'site'),
    ],
    ('114.4-4.第一科', 28): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 05 章 3. Transformer 架構（Encoder／Decoder 與自迴歸生成）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/05-Transformer/05-Transformer.html#7d26a2d4-95fc-4b84-8587-b2173f441a60', 'site'),
        ('選項C概念對照：李宏毅「機器學習 2021 Spring」第 02.3 章 2.1 Classification with softmax（以 softmax 將輸出轉為機率分佈）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.3-DeepLearning-Loss%20of%20Classification/02.3-DeepLearning-Loss%20of%20Classification.html#f872fecb-9d4f-4a82-9065-3e61d959347e', 'site'),
    ],
    ('114.4-4.第一科', 33): [
        ('選項A概念對照：李宏毅「機器學習 2021 Spring」第 04 章 5.3.2 Self-attention vs RNN（RNN 依序傳遞前一時點輸出的序列處理方式）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/04-Self-attention/04-Self-attention.html#2237571b-2c19-4356-87f2-76a8fdd1af33', 'site'),
        ('選項B概念對照：林軒田《機器學習技法》第 01 講 Linear Support Vector Machine（最大間隔 margin 設計）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/201_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 34): [
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 02.3 章 2. Class as one-hot vector（以 one-hot 向量表示類別）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.3-DeepLearning-Loss%20of%20Classification/02.3-DeepLearning-Loss%20of%20Classification.html#13dba6f3-9734-42a8-8bcf-55e25c9011e6', 'site'),
        ('選項B概念對照：林軒田《機器學習技法》第 11 講 Gradient Boosted Decision Tree（梯度提升樹）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/211_handout.pdf', 'site'),
        ('選項B概念對照：林軒田《機器學習技法》第 13 講 Deep Learning（多層神經網路逐層抽取特徵）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/213_handout.pdf', 'site'),
        ('選項D概念對照：林軒田《機器學習技法》第 15 講 Matrix Factorization（類別特徵的 one-hot／binary vector encoding）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/215_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 35): [
        ('題幹／正解對照：林軒田《機器學習基石》第 08 講 Noise and Error（Weighted Classification：不同類別錯誤給不同權重）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/08_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 36): [
        ('選項B概念對照：李宏毅「機器學習 2017 Spring」ML Lecture 13: Unsupervised Learning（K-means Clustering）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/2017-spring.php', 'web'),
        ('選項A概念對照：林軒田《機器學習技法》第 10 講 Random Forest（隨機森林與 permutation feature importance）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/210_handout.pdf', 'site'),
        ('選項B概念對照：林軒田《機器學習技法》第 14 講 Radial Basis Function Network（含 k-means clustering）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/214_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 37): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 02.1 章 General Guidance（Mismatch：訓練與測試資料分布不同）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.1-DeepLearning-General%20Guidance/02.1-DeepLearning-General%20Guidance.html', 'site'),
        ('題幹／正解對照：林軒田《機器學習基石》第 15 講 Validation（驗證集與交叉驗證）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/15_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 38): [
        ('題幹／正解對照：李宏毅「生成式 AI 導論 2024」（Retrieval Augmented Generation，RAG）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
    ],
    ('114.4-4.第一科', 39): [
        ('題幹／正解對照：林軒田《機器學習基石》第 09 講 Linear Regression（線性迴歸與平方誤差）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/09_handout.pdf', 'site'),
        ('選項B概念對照：李宏毅「機器學習 2021 Spring」第 02.1 章 2.5 Cross Validation（以 validation set 選模型）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.1-DeepLearning-General%20Guidance/02.1-DeepLearning-General%20Guidance.html#6893be40-2e43-49ea-8731-c16a2ce2c3eb', 'site'),
        ('選項C概念對照：李宏毅「機器學習 2021 Spring」第 02.2 章 4.1 Feature Normalization（對不同特徵的同一維度標準化）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7.html#4627876a-a03a-4b9e-bbf3-e5c09f718c91', 'site'),
        ('選項B概念對照：林軒田《機器學習基石》第 15 講 Validation（驗證集與交叉驗證）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/15_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 40): [
        ('題幹／正解對照：李宏毅「機器學習 2017 Spring」ML Lecture 13: Unsupervised Learning（Clustering 與 Dimension Reduction）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/2017-spring.php', 'web'),
    ],
    ('114.4-4.第一科', 41): [
        ('題幹／正解對照：林軒田《機器學習技法》第 15 講 Matrix Factorization（類別特徵的 one-hot／binary vector encoding）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/215_handout.pdf', 'site'),
        ('選項C概念對照：李宏毅「機器學習 2021 Spring」第 02.2 章 4.1 Feature Normalization（對不同特徵的同一維度標準化）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7.html#4627876a-a03a-4b9e-bbf3-e5c09f718c91', 'site'),
    ],
    ('114.4-4.第一科', 42): [
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 02.1 章 2.6 N-fold Cross Validation（切 N 等份輪流驗證）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.1-DeepLearning-General%20Guidance/02.1-DeepLearning-General%20Guidance.html#2b29a96b-9a0d-43f6-bc0f-30427f858771', 'site'),
        ('選項D概念對照：林軒田《機器學習基石》第 15 講 Validation（驗證集與交叉驗證）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/15_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 43): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 01 章 Step 3：Optimization（以梯度下降最小化 loss 並更新參數）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B.html#0f26c415-62a8-4e76-9310-b24b394975ac', 'site'),
        ('題幹／正解對照：林軒田《機器學習基石》第 10 講 Logistic Regression（以梯度下降學出機率模型）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/10_handout.pdf', 'site'),
        ('選項C概念對照：李宏毅「機器學習 2021 Spring」第 02.3 章 2. Class as one-hot vector（以 one-hot 向量表示類別）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.3-DeepLearning-Loss%20of%20Classification/02.3-DeepLearning-Loss%20of%20Classification.html#13dba6f3-9734-42a8-8bcf-55e25c9011e6', 'site'),
        ('選項C概念對照：林軒田《機器學習技法》第 15 講 Matrix Factorization（類別特徵的 one-hot／binary vector encoding）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/215_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 44): [
        ('題幹／正解對照：李宏毅「機器學習 2017 Spring」ML Lecture 13: Unsupervised Learning（Clustering）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/2017-spring.php', 'web'),
    ],
    ('114.4-4.第一科', 45): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 02.2 章 4.1 Feature Normalization（對不同特徵的同一維度標準化）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7.html#4627876a-a03a-4b9e-bbf3-e5c09f718c91', 'site'),
        ('選項B概念對照：林軒田《機器學習基石》第 12 講 Nonlinear Transformation（非線性特徵轉換）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/12_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 46): [
        ('題幹／正解對照：林軒田《機器學習基石》第 14 講 Regularization（L1 正則化產生稀疏解、篩選特徵）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/14_handout.pdf', 'site'),
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 08 章 Auto-encoder（Dimension Reduction 與 PCA 等非深度降維方法）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/08-Auto-encoder/08-Auto-encoder.html', 'site'),
        ('選項C概念對照：林軒田《機器學習技法》第 10 講 Random Forest（permutation feature importance）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/210_handout.pdf', 'site'),
    ],
    ('114.4-4.第一科', 47): [
        ('題幹／正解對照：林軒田《機器學習技法》第 12 講 Neural Network（神經網路結構與反向傳播）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/212_handout.pdf', 'site'),
        ('選項A概念對照：李宏毅「機器學習 2021 Spring」第 02.1 章 2.2.1 Overfitting（以 Data Augmentation 等方式增加訓練資料）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.1-DeepLearning-General%20Guidance/02.1-DeepLearning-General%20Guidance.html#928c829d-044c-4413-b8ac-ee4aa843e049', 'site'),
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 02.2 章 4.1 Feature Normalization（對不同特徵的同一維度標準化）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7.html#4627876a-a03a-4b9e-bbf3-e5c09f718c91', 'site'),
    ],
    ('115.4-1.第一科', 3): [
        ('題幹／正解對照：李宏毅《機器學習》2017 Spring 課程頁：Unsupervised Learning（無標籤資料學習潛在結構）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~tlkagk/courses_ML17.html', 'web'),
    ],
    ('115.4-1.第一科', 4): [
        ('選項C概念對照：李宏毅「機器學習 2021 Spring」第 02.3 章 2. Class as one-hot vector（以 one-hot 向量表示類別）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.3-DeepLearning-Loss%20of%20Classification/02.3-DeepLearning-Loss%20of%20Classification.html#13dba6f3-9734-42a8-8bcf-55e25c9011e6', 'site'),
    ],
    ('115.4-1.第一科', 5): [
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 02.1 章 2.6 N-fold Cross Validation（切 N 等份輪流驗證）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.1-DeepLearning-General%20Guidance/02.1-DeepLearning-General%20Guidance.html#2b29a96b-9a0d-43f6-bc0f-30427f858771', 'site'),
        ('選項D概念對照：林軒田《機器學習基石》第 15 講 Validation（驗證集與交叉驗證）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/15_handout.pdf', 'site'),
        ('選項C概念對照：林軒田《機器學習基石》第 08 講 Noise and Error（Weighted Classification：不同錯誤給不同權重／成本）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/08_handout.pdf', 'site'),
    ],
    ('115.4-1.第一科', 6): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 02.2 章 4.1 Feature Normalization（對不同特徵的同一維度標準化）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7.html#4627876a-a03a-4b9e-bbf3-e5c09f718c91', 'site'),
        ('題幹／正解對照：林軒田《機器學習基石》第 05 講 Training vs Testing（以訓練資料學習、以測試資料評估泛化）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/05_handout.pdf', 'site'),
    ],
    ('115.4-1.第一科', 7): [
        ('選項A概念對照：林軒田《機器學習基石》第 03 講 Types of Learning（非監督式學習的分群等任務）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/03_handout.pdf', 'site'),
    ],
    ('115.4-1.第一科', 8): [
        ('選項A概念對照：李宏毅「機器學習 2021 Spring」第 01 章 1.1 Regression（迴歸輸出為一個數值）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B.html#975f2bd5-96c2-4974-9f5c-f499134bac41', 'site'),
        ('選項A概念對照：林軒田《機器學習基石》第 09 講 Linear Regression（線性迴歸與平方誤差）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/09_handout.pdf', 'site'),
        ('選項C概念對照：林軒田《機器學習技法》第 01 講 Linear Support Vector Machine（最大間隔 margin 設計）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/201_handout.pdf', 'site'),
        ('選項B概念對照：林軒田《機器學習技法》第 09 講 Decision Tree（決策樹與修剪）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/209_handout.pdf', 'site'),
    ],
    ('115.4-1.第一科', 9): [
        ('題幹／正解對照：林軒田《機器學習基石》第 11 講 Linear Models for Classification（多類別分類與softmax機率輸出）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/11_handout.pdf', 'site'),
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 01 章 2.4 ReLU（以 ReLU 作為啟動函數）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B.html#51375c3b-d5f2-4ee5-8387-a936e728c4e9', 'site'),
        ('選項B概念對照：林軒田《機器學習基石》第 10 講 Logistic Regression（以 sigmoid 輸出 0～1 機率的二元分類）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/10_handout.pdf', 'site'),
    ],
    ('115.4-1.第一科', 10): [
        ('選項B概念對照：林軒田《機器學習技法》第 10 講 Random Forest（隨機森林與 permutation feature importance）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/210_handout.pdf', 'site'),
    ],
    ('115.4-1.第一科', 12): [
        ('選項C概念對照：李宏毅「機器學習 2021 Spring」第 06 章 2. Generative Adversarial Network（GAN 生成器與判別器的對抗訓練）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89.html#80372bef-4cff-4ace-ac49-78f9a0136956', 'site'),
        ('選項A概念對照：林軒田《機器學習技法》第 09 講 Decision Tree（決策樹與修剪）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/209_handout.pdf', 'site'),
    ],
    ('115.4-1.第一科', 19): [
        ('題幹／正解對照：林軒田《機器學習基石》第 03 講 Types of Learning（監督式／非監督式／半監督式／強化式學習）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/03_handout.pdf', 'site'),
    ],
    ('115.4-1.第一科', 20): [
        ('題幹／正解對照：林軒田《機器學習基石》第 13 講 Hazard of Overfitting（過擬合與泛化風險）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/13_handout.pdf', 'site'),
    ],
    ('115.4-1.第一科', 21): [
        ('題幹／正解對照：李宏毅《生成式人工智慧導論》2024「生成的策略」講義：Diffusion Model（由雜訊逐步去噪生成影像）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring-course-data/0517/0517_strategy.pdf', 'web'),
        ('選項B概念對照：李宏毅「機器學習 2021 Spring」第 06 章 2. Generative Adversarial Network（GAN 生成器與判別器的對抗訓練）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89.html#80372bef-4cff-4ace-ac49-78f9a0136956', 'site'),
        ('選項A概念對照：林軒田《機器學習技法》第 01 講 Linear Support Vector Machine（最大間隔 margin 設計）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/201_handout.pdf', 'site'),
        ('選項C概念對照：林軒田《機器學習技法》第 09 講 Decision Tree（決策樹與修剪）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/209_handout.pdf', 'site'),
    ],
    ('115.4-1.第一科', 22): [
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 06 章 2. Generative Adversarial Network（GAN 生成器與判別器的對抗訓練）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89.html#80372bef-4cff-4ace-ac49-78f9a0136956', 'site'),
        ('選項A概念對照：林軒田《機器學習技法》第 01 講 Linear Support Vector Machine（最大間隔 margin 設計）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/201_handout.pdf', 'site'),
        ('選項B概念對照：林軒田《機器學習技法》第 09 講 Decision Tree（決策樹與修剪）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/209_handout.pdf', 'site'),
    ],
    ('115.4-1.第一科', 24): [
        ('題幹／正解對照：李宏毅《生成式人工智慧導論》2024「大型語言模型學習三部曲」講義：Pre-train／Instruction Fine-tuning／RLHF（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring-course-data/0322/0322_LLMtraining_part1.pdf', 'web'),
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 07 章 Self-Supervised Learning（BERT／GPT 以未標註語料預訓練）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/07-Self-Supervised%20Learning%EF%BC%88BERT%EF%BC%89/07-Self-Supervised%20Learning%EF%BC%88BERT%EF%BC%89.html', 'site'),
    ],
    ('115.4-1.第一科', 30): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 01 章 Classification（從預先設定類別中選一的分類任務）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B.html', 'site'),
    ],
    ('115.4-1.第一科', 31): [
        ('題幹／正解對照：李宏毅《機器學習》2017 Spring 課程頁：Semi-supervised Learning（少量標註加大量未標註資料）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~tlkagk/courses_ML17.html', 'web'),
    ],
    ('115.4-1.第一科', 32): [
        ('選項A概念對照：李宏毅「機器學習 2021 Spring」第 03 章 1. Image Classification（卷積神經網路處理影像分類）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89.html#9700e659-59a4-4391-9998-adfa734d0fe3', 'site'),
    ],
    ('115.4-1.第一科', 33): [
        ('題幹／正解對照：李宏毅《機器學習》2017 Spring 課程頁：Recurrent Neural Network（RNN／LSTM序列建模）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~tlkagk/courses_ML17.html', 'web'),
        ('選項A概念對照：李宏毅「機器學習 2021 Spring」第 03 章 1. Image Classification（卷積神經網路處理影像分類）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89.html#9700e659-59a4-4391-9998-adfa734d0fe3', 'site'),
        ('選項B概念對照：李宏毅「機器學習 2021 Spring」第 08 章 1.2 主要架構（encoder 壓縮為低維表示、decoder 重建）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/08-Auto-encoder/08-Auto-encoder.html#a317d896-a4ce-4149-842a-dccec5427d15', 'site'),
        ('選項C概念對照：林軒田《機器學習技法》第 12 講 Neural Network（多層神經元與backpropagation）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/212_handout.pdf', 'site'),
    ],
    ('115.4-1.第一科', 38): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 03 章 1. Image Classification（卷積神經網路處理影像分類）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89.html#9700e659-59a4-4391-9998-adfa734d0fe3', 'site'),
        ('選項D概念對照：林軒田《機器學習技法》第 15 講 Matrix Factorization（以矩陣分解做推薦／評分預測）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/215_handout.pdf', 'site'),
    ],
    ('115.4-1.第一科', 39): [
        ('題幹／正解對照：李宏毅《機器學習》2017 Spring 課程頁：Unsupervised Learning（無標註資料找潛在結構）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~tlkagk/courses_ML17.html', 'web'),
    ],
    ('115.4-1.第一科', 40): [
        ('題幹／正解對照：林軒田《機器學習基石》第 08 講 Noise and Error（Weighted Classification：不同錯誤給不同權重／成本）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/08_handout.pdf', 'site'),
        ('選項B概念對照：李宏毅「機器學習 2021 Spring」第 01 章 Step 2：Define Loss from Training Data（MAE、MSE、Cross-entropy 等損失函數）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B.html#17f6d6be-7544-40b1-a533-3f328c1ce5be', 'site'),
    ],
    ('115.4-1.第一科', 41): [
        ('題幹／正解對照：李宏毅《機器學習》2026 Spring「加快語言模型生成速度」講義：Flash Attention（減少HBM／SRAM資料搬運）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/ml2026-course-data/inference.pdf', 'web'),
    ],
    ('115.4-1.第一科', 42): [
        ('題幹／正解對照：李宏毅《生成式人工智慧與機器學習導論》2025 Fall 課程頁：作業二實作 RAG 系統（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/GenAI-ML/2025-fall.php', 'web'),
    ],
    ('115.4-1.第一科', 43): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 07 章 Self-Supervised Learning（BERT／GPT 以資料本身產生訓練目標）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/07-Self-Supervised%20Learning%EF%BC%88BERT%EF%BC%89/07-Self-Supervised%20Learning%EF%BC%88BERT%EF%BC%89.html', 'site'),
    ],
    ('115.4-1.第一科', 44): [
        ('題幹／正解對照：林軒田《機器學習基石》第 12 講 Nonlinear Transformation（非線性特徵轉換）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/12_handout.pdf', 'site'),
        ('選項C概念對照：李宏毅「機器學習 2021 Spring」第 02.3 章 2. Class as one-hot vector（以 one-hot 向量表示類別）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.3-DeepLearning-Loss%20of%20Classification/02.3-DeepLearning-Loss%20of%20Classification.html#13dba6f3-9734-42a8-8bcf-55e25c9011e6', 'site'),
    ],
    ('115.4-1.第一科', 45): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 02.2 章 類神經網路優化技巧（梯度與啟動函數等訓練問題）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7.html', 'site'),
        ('題幹／正解對照：林軒田《機器學習技法》第 13 講 Deep Learning（深層神經網路與訓練／正則化技巧）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/213_handout.pdf', 'site'),
    ],
    ('115.4-1.第一科', 47): [
        ('題幹／正解對照：林軒田《機器學習基石》第 03 講 Types of Learning（輸出空間含結構化輸出等學習類型）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/03_handout.pdf', 'site'),
    ],
    ('115.4-1.第一科', 49): [
        ('選項B概念對照：李宏毅「機器學習 2021 Spring」第 02.1 章 2.2.1 Overfitting（以 Data Augmentation 等方式增加訓練資料）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.1-DeepLearning-General%20Guidance/02.1-DeepLearning-General%20Guidance.html#928c829d-044c-4413-b8ac-ee4aa843e049', 'site'),
    ],
    ('115.4-1.第一科', 50): [
        ('題幹／正解對照：林軒田《機器學習基石》第 08 講 Noise and Error（false accept／false reject 與 Weighted Classification）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/08_handout.pdf', 'site'),
    ],
    ('115.4-2.第一科', 1): [
        ('選項D概念對照：林軒田《機器學習技法》第15講 Matrix Factorization（以評分矩陣學使用者/物品特徵的推薦系統）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/215_handout.pdf', 'site'),
    ],
    ('115.4-2.第一科', 2): [
        ('選項C概念對照：李宏毅「機器學習 2021 Spring」第 12 章 1. 甚麼是 RL？（透過與環境互動的獎勵訊號調整策略）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89.html#97bfb8c0-6dc5-452c-bf1d-0f710901f74b', 'site'),
    ],
    ('115.4-2.第一科', 3): [
        ('選項C概念對照：李宏毅「機器學習 2021 Spring」第 08 章 4.3 Anomaly Detection（以重建誤差判斷異常，且常只有正常類別資料）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/08-Auto-encoder/08-Auto-encoder.html#09a27d1c-0f56-4121-9ec4-c5aa6a265945', 'site'),
        ('選項C概念對照：林軒田《機器學習基石》第 03 講 Types of Learning（監督式／非監督式／半監督式／強化式學習）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/03_handout.pdf', 'site'),
    ],
    ('115.4-2.第一科', 4): [
        ('選項C概念對照：李宏毅「機器學習 2021 Spring」第 06 章 2. Generative Adversarial Network（GAN 生成器與判別器的對抗訓練）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89.html#80372bef-4cff-4ace-ac49-78f9a0136956', 'site'),
        ('選項D概念對照：林軒田《機器學習技法》第15講 Matrix Factorization（推薦系統）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/215_handout.pdf', 'site'),
    ],
    ('115.4-2.第一科', 13): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 02.3 章 1. Classification as Regression（把類別編號當成迴歸目標的問題）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.3-DeepLearning-Loss%20of%20Classification/02.3-DeepLearning-Loss%20of%20Classification.html#5ebc602d-907e-43d1-8f8e-f92dcec5e75c', 'site'),
        ('題幹／正解對照：林軒田《機器學習技法》第15講 Matrix Factorization（類別特徵須編碼為數值、binary vector encoding）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/215_handout.pdf', 'site'),
    ],
    ('115.4-2.第一科', 15): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 02.2 章 4.1 Feature Normalization（對不同特徵的同一維度標準化）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7.html#4627876a-a03a-4b9e-bbf3-e5c09f718c91', 'site'),
        ('選項A概念對照：林軒田《機器學習基石》第 09 講 Linear Regression（線性迴歸與平方誤差）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/09_handout.pdf', 'site'),
        ('選項B概念對照：林軒田《機器學習技法》第 01 講 Linear Support Vector Machine（最大間隔 margin 設計）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/201_handout.pdf', 'site'),
    ],
    ('115.4-2.第一科', 16): [
        ('題幹／正解對照：林軒田《機器學習基石》第 03 講 Types of Learning（監督式／非監督式／半監督式／強化式學習）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/03_handout.pdf', 'site'),
    ],
    ('115.4-2.第一科', 22): [
        ('選項C概念對照：李宏毅「機器學習 2021 Spring」第 12 章 1. 甚麼是 RL？（透過與環境互動的獎勵訊號調整策略）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89.html#97bfb8c0-6dc5-452c-bf1d-0f710901f74b', 'site'),
    ],
    ('115.4-2.第一科', 24): [
        ('選項B概念對照：李宏毅「機器學習 2021 Spring」第 02.1 章 2.4 Bias-Complexity Trade-off（模型複雜度與偏差／變異的權衡）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.1-DeepLearning-General%20Guidance/02.1-DeepLearning-General%20Guidance.html#a3ebd3ad-2ff2-435e-8912-7afcca36a9c9', 'site'),
        ('選項D概念對照：林軒田《機器學習基石》第 13 講 Hazard of Overfitting（過擬合與泛化風險）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/13_handout.pdf', 'site'),
    ],
    ('115.4-2.第一科', 25): [
        ('選項C概念對照：李宏毅「機器學習 2021 Spring」第 03 章 1. Image Classification（卷積神經網路處理影像分類）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89.html#9700e659-59a4-4391-9998-adfa734d0fe3', 'site'),
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 06 章 2. Generative Adversarial Network（GAN 生成器與判別器的對抗訓練）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89.html#80372bef-4cff-4ace-ac49-78f9a0136956', 'site'),
    ],
    ('115.4-2.第一科', 26): [
        ('題幹／正解對照：李宏毅 ML 2017 Fall：Semi-supervised Learning（少量標註加大量未標註資料）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/2017-fall.php', 'web'),
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 12 章 1. 甚麼是 RL？（透過與環境互動的獎勵訊號調整策略）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89.html#97bfb8c0-6dc5-452c-bf1d-0f710901f74b', 'site'),
    ],
    ('115.4-2.第一科', 27): [
        ('題幹／正解對照：林軒田《機器學習技法》第 13 講 Deep Learning（多層神經網路逐層抽取特徵）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/213_handout.pdf', 'site'),
    ],
    ('115.4-2.第一科', 29): [
        ('題幹／正解對照：李宏毅2025第七講深度思考Reasoning：以結果為導向的強化學習打造推理模型（DeepSeek-R1）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/ml2025-course-data/reasoning.pdf', 'web'),
    ],
    ('115.4-2.第一科', 33): [
        ('選項A概念對照：李宏毅「機器學習 2021 Spring」第 05 章 3. Transformer 架構（Encoder／Decoder 與自迴歸生成）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/05-Transformer/05-Transformer.html#7d26a2d4-95fc-4b84-8587-b2173f441a60', 'site'),
        ('選項C概念對照：李宏毅「機器學習 2021 Spring」第 06 章 2. Generative Adversarial Network（GAN 生成器與判別器的對抗訓練）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89.html#80372bef-4cff-4ace-ac49-78f9a0136956', 'site'),
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 03 章 1. Image Classification（卷積神經網路處理影像分類）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89.html#9700e659-59a4-4391-9998-adfa734d0fe3', 'site'),
    ],
    ('115.4-2.第一科', 34): [
        ('題幹／正解對照：李宏毅 Self-supervised Learning for Speech and Image：影像自監督與contrastive learning（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/ml2022-course-data/SSL_speech_image%20%28v9%29.pdf', 'web'),
    ],
    ('115.4-2.第一科', 35): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 05 章 3. Transformer 架構（Encoder／Decoder 與自迴歸生成）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/05-Transformer/05-Transformer.html#7d26a2d4-95fc-4b84-8587-b2173f441a60', 'site'),
    ],
    ('115.4-2.第一科', 36): [
        ('題幹／正解對照：林軒田《機器學習技法》第12講 Neural Network（backpropagation計算梯度供gradient descent更新權重）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/212_handout.pdf', 'site'),
    ],
    ('115.4-2.第一科', 38): [
        ('題幹／正解對照：林軒田《機器學習基石》第 03 講 Types of Learning（監督式／非監督式／半監督式／強化式學習）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/03_handout.pdf', 'site'),
    ],
    ('115.4-2.第一科', 39): [
        ('題幹／正解對照：李宏毅 Structured Learning: Sequence Labeling（HMM、Conditional Random Field、Structured Perceptron/SVM）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~tlkagk/courses_ML17_2.html', 'web'),
    ],
    ('115.4-2.第一科', 40): [
        ('選項B概念對照：李宏毅「機器學習 2021 Spring」第 08 章 1.2 主要架構（encoder 壓縮為低維表示、decoder 重建）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/08-Auto-encoder/08-Auto-encoder.html#a317d896-a4ce-4149-842a-dccec5427d15', 'site'),
        ('選項D概念對照：林軒田《機器學習技法》第 10 講 Random Forest（隨機森林與 permutation feature importance）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/210_handout.pdf', 'site'),
    ],
    ('115.4-2.第一科', 45): [
        ('選項A概念對照：李宏毅「機器學習 2021 Spring」第 04 章 5.3.2 Self-attention vs RNN（RNN 依序傳遞前一時點輸出的序列處理方式）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/04-Self-attention/04-Self-attention.html#2237571b-2c19-4356-87f2-76a8fdd1af33', 'site'),
        ('選項D概念對照：林軒田《機器學習技法》第12講 Neural Network（多層神經網路）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/212_handout.pdf', 'site'),
    ],
    ('115.4-2.第一科', 47): [
        ('選項A概念對照：李宏毅「機器學習 2021 Spring」第 02.1 章 2.2.1 Overfitting（以 Data Augmentation 等方式增加訓練資料）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.1-DeepLearning-General%20Guidance/02.1-DeepLearning-General%20Guidance.html#928c829d-044c-4413-b8ac-ee4aa843e049', 'site'),
        ('選項A概念對照：林軒田《機器學習基石》第 13 講 Hazard of Overfitting（過擬合與泛化風險）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/13_handout.pdf', 'site'),
    ],
    ('115.4-2.第一科', 48): [
        ('選項C概念對照：李宏毅「機器學習 2021 Spring」第 02.1 章 2.2.1 Overfitting（以 Data Augmentation 等方式增加訓練資料）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.1-DeepLearning-General%20Guidance/02.1-DeepLearning-General%20Guidance.html#928c829d-044c-4413-b8ac-ee4aa843e049', 'site'),
        ('選項C概念對照：林軒田《機器學習基石》第 13 講 Hazard of Overfitting（過擬合與泛化風險）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/13_handout.pdf', 'site'),
    ],
    ('115.4-2.第一科', 49): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 06 章 2. Generative Adversarial Network（GAN 生成器與判別器的對抗訓練）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89.html#80372bef-4cff-4ace-ac49-78f9a0136956', 'site'),
    ],
    ('115.4-2.第一科', 50): [
        ('題幹／正解對照：李宏毅2025秋生成式AI與機器學習導論：第2講Context Engineering/AI Agent，HW2 Build a Basic RAG System（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/GenAI-ML/2025-fall.php', 'web'),
        ('選項A概念對照：李宏毅ML2021第07章Self-Supervised Learning (BERT)：預訓練後以少量標註資料fine-tune下游任務（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/ml2021-course-data/bert_v8.pdf', 'web'),
    ],
    ('115.4-3.第一科', 1): [
        ('選項C概念對照：李宏毅「機器學習 2021 Spring」第 12 章 1. 甚麼是 RL？（透過與環境互動的獎勵訊號調整策略）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89.html#97bfb8c0-6dc5-452c-bf1d-0f710901f74b', 'site'),
    ],
    ('115.4-3.第一科', 8): [
        ('題幹／正解對照：林軒田《機器學習技法》第 13 講 Deep Learning（多層神經網路逐層抽取特徵）；正解 CNN 為深度學習架構，技法第13講 Deep Learning 直接對應；現頁只有李宏毅 CNN', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/213_handout.pdf', 'site'),
        ('選項A概念對照：李宏毅「機器學習 2021 Spring」第 12 章 1. 甚麼是 RL？（透過與環境互動的獎勵訊號調整策略）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89.html#97bfb8c0-6dc5-452c-bf1d-0f710901f74b', 'site'),
        ('選項C概念對照：李宏毅《機器學習》2017 Lecture 13 Unsupervised Learning（Clustering、K-means、PCA）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~tlkagk/courses/ML_2017/Lecture/PCA%20(v3).pdf', 'web'),
        ('選項A概念對照：林軒田《機器學習基石》第 03 講 Types of Learning（監督式／非監督式／半監督式／強化式學習）；錯項A強化學習、C分群皆基石第03講 Types of Learning 範疇，同章只列一次', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/03_handout.pdf', 'site'),
        ('選項B概念對照：林軒田《機器學習技法》第 09 講 Decision Tree（修剪與正則化避免過擬合）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/209_handout.pdf', 'site'),
    ],
    ('115.4-3.第一科', 9): [
        ('題幹／正解對照：林軒田《機器學習基石》第 16 講 Three Learning Principles（Data Snooping 等資料使用原則）；正解要求特徵須為預測當下已知，B用未來資訊屬資料洩漏，基石第16講 Three Learning Principles 的 data snooping 直接對應', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/16_handout.pdf', 'site'),
    ],
    ('115.4-3.第一科', 14): [
        ('題幹／正解對照：李宏毅《機器學習》2017 Lecture 13 Unsupervised Learning: Principal Component Analysis（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~tlkagk/courses/ML_2017/Lecture/PCA%20(v3).pdf', 'web'),
        ('題幹／正解對照：林軒田《機器學習技法》第 13 講 Deep Learning（多層神經網路逐層抽取特徵）；技法第13講 Deep Learning 含 Principal Component Analysis 小節，線性降維直接對應', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/213_handout.pdf', 'site'),
        ('選項C概念對照：李宏毅「機器學習 2021 Spring」第 02.2 章 4.1 Feature Normalization（對不同特徵的同一維度標準化）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7.html#4627876a-a03a-4b9e-bbf3-e5c09f718c91', 'site'),
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 08 章 4.3 Anomaly Detection（以重建誤差判斷異常，且常只有正常類別資料）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/08-Auto-encoder/08-Auto-encoder.html#09a27d1c-0f56-4121-9ec4-c5aa6a265945', 'site'),
        ('選項D概念對照：林軒田《機器學習基石》第 03 講 Types of Learning（監督式／非監督式／半監督式／強化式學習）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/03_handout.pdf', 'site'),
    ],
    ('115.4-3.第一科', 17): [
        ('選項D概念對照：林軒田《機器學習基石》第 16 講 Three Learning Principles（Data Snooping 等資料使用原則）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/16_handout.pdf', 'site'),
    ],
    ('115.4-3.第一科', 20): [
        ('題幹／正解對照：李宏毅《機器學習》2017 Lecture 13 Unsupervised Learning（Clustering、K-means）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~tlkagk/courses/ML_2017/Lecture/PCA%20(v3).pdf', 'web'),
        ('選項B概念對照：李宏毅「機器學習 2021 Spring」第 01 章 1.1 Regression（迴歸輸出為一個數值）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B.html#975f2bd5-96c2-4974-9f5c-f499134bac41', 'site'),
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 12 章 1. 甚麼是 RL？（透過與環境互動的獎勵訊號調整策略）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89.html#97bfb8c0-6dc5-452c-bf1d-0f710901f74b', 'site'),
    ],
    ('115.4-3.第一科', 21): [
        ('選項A概念對照：李宏毅「機器學習 2021 Spring」第 03 章 1. Image Classification（卷積神經網路處理影像分類）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89.html#9700e659-59a4-4391-9998-adfa734d0fe3', 'site'),
        ('選項B概念對照：李宏毅「機器學習 2021 Spring」第 06 章 2. Generative Adversarial Network（GAN 生成器與判別器的對抗訓練）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89.html#80372bef-4cff-4ace-ac49-78f9a0136956', 'site'),
        ('選項C概念對照：林軒田《機器學習技法》第 12 講 Neural Network（神經網路與反向傳播訓練）；錯項具名前饋神經網路，技法第12講 Neural Network', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/212_handout.pdf', 'site'),
    ],
    ('115.4-3.第一科', 22): [
        ('題幹／正解對照：李宏毅《機器學習》2017 Semi-supervised Learning 講次（課程頁）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~tlkagk/courses_ML17.html', 'web'),
        ('選項C概念對照：李宏毅《機器學習》2017 Lecture 13 Unsupervised Learning（Clustering、K-means）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~tlkagk/courses/ML_2017/Lecture/PCA%20(v3).pdf', 'web'),
    ],
    ('115.4-3.第一科', 23): [
        ('題幹／正解對照：李宏毅 Neural Network with Memory（RNN 與 Long Short-term Memory）講義（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~tlkagk/courses/MLDS_2015_2/Lecture/RNN (v4).pdf', 'web'),
    ],
    ('115.4-3.第一科', 24): [
        ('題幹／正解對照：林軒田《機器學習基石》第 08 講 Noise and Error（雜訊與錯誤衡量）；題幹以 Precision/Recall 門檻取捨為核心，基石第08講 Noise and Error 的 error measure 直接對應', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/08_handout.pdf', 'site'),
    ],
    ('115.4-3.第一科', 25): [
        ('選項A概念對照：林軒田《機器學習技法》第 10 講 Random Forest（隨機森林與 permutation feature importance）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/210_handout.pdf', 'site'),
        ('選項D概念對照：林軒田《機器學習技法》第 07 講 Blending and Bagging（bootstrap aggregating）；錯項具名 Bootstrapping，技法第07講 Blending and Bagging 以 bootstrap aggregating 為核心', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/207_handout.pdf', 'site'),
    ],
    ('115.4-3.第一科', 26): [
        ('題幹／正解對照：林軒田《機器學習技法》第 12 講 Neural Network（神經網路與反向傳播訓練）；題幹深度學習以損失梯度更新參數，技法第12講 Neural Network 的訓練直接對應', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/212_handout.pdf', 'site'),
        ('選項B概念對照：李宏毅「機器學習 2021 Spring」第 01 章 2.4 ReLU（以 ReLU 作為啟動函數）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B.html#51375c3b-d5f2-4ee5-8387-a936e728c4e9', 'site'),
    ],
    ('115.4-3.第一科', 27): [
        ('題幹／正解對照：林軒田《機器學習技法》第 11 講 Gradient Boosted Decision Tree（梯度提升樹）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/211_handout.pdf', 'site'),
        ('選項C概念對照：李宏毅《機器學習》2017 Lecture 13 Unsupervised Learning（K-means）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~tlkagk/courses/ML_2017/Lecture/PCA%20(v3).pdf', 'web'),
        ('選項B概念對照：林軒田《機器學習技法》第 09 講 Decision Tree（修剪與正則化避免過擬合）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/209_handout.pdf', 'site'),
        ('選項C概念對照：林軒田《機器學習技法》第 14 講 Radial Basis Function Network（含 k-means clustering）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/214_handout.pdf', 'site'),
        ('選項D概念對照：林軒田《機器學習基石》第 08 講 Noise and Error（雜訊與錯誤衡量）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/08_handout.pdf', 'site'),
    ],
    ('115.4-3.第一科', 28): [
        ('選項A概念對照：李宏毅《機器學習》2017 Lecture 13 Unsupervised Learning（K-means）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~tlkagk/courses/ML_2017/Lecture/PCA%20(v3).pdf', 'web'),
        ('選項B概念對照：李宏毅「機器學習 2021 Spring」第 12 章 1. 甚麼是 RL？（透過與環境互動的獎勵訊號調整策略）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89.html#97bfb8c0-6dc5-452c-bf1d-0f710901f74b', 'site'),
        ('選項D概念對照：李宏毅《機器學習》2017 Support Vector Machine 講次（課程頁）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~tlkagk/courses_ML17.html', 'web'),
        ('選項A概念對照：林軒田《機器學習技法》第 14 講 Radial Basis Function Network（含 k-means clustering）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/214_handout.pdf', 'site'),
        ('選項B概念對照：林軒田《機器學習基石》第 03 講 Types of Learning（監督式／非監督式／半監督式／強化式學習）；錯項具名強化學習與 Q-learning，基石第03講 Types of Learning', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/03_handout.pdf', 'site'),
        ('選項D概念對照：林軒田《機器學習技法》第 01 講 Linear Support Vector Machine（最大間隔 margin 設計）；錯項具名 SVC，技法第01講 Linear SVM 直接對應', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/201_handout.pdf', 'site'),
    ],
    ('115.4-3.第一科', 30): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 08 章 4.3 Anomaly Detection（以重建誤差判斷異常，且常只有正常類別資料）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/08-Auto-encoder/08-Auto-encoder.html#09a27d1c-0f56-4121-9ec4-c5aa6a265945', 'site'),
        ('題幹／正解對照：林軒田《機器學習基石》第 03 講 Types of Learning（監督式／非監督式／半監督式／強化式學習）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/03_handout.pdf', 'site'),
        ('選項C概念對照：李宏毅《機器學習》2017 Lecture 13 Unsupervised Learning（Clustering、K-means）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~tlkagk/courses/ML_2017/Lecture/PCA%20(v3).pdf', 'web'),
    ],
    ('115.4-3.第一科', 31): [
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 02.1 章 2.2.1 Overfitting（以 Data Augmentation 等方式增加訓練資料）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.1-DeepLearning-General%20Guidance/02.1-DeepLearning-General%20Guidance.html#928c829d-044c-4413-b8ac-ee4aa843e049', 'site'),
        ('選項D概念對照：林軒田《機器學習基石》第 13 講 Hazard of Overfitting（過擬合與泛化風險）；錯項具名過擬合，基石第13講 Hazard of Overfitting', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/13_handout.pdf', 'site'),
    ],
    ('115.4-3.第一科', 32): [
        ('選項A概念對照：李宏毅 Neural Network with Memory（RNN 與 Long Short-term Memory）講義（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~tlkagk/courses/MLDS_2015_2/Lecture/RNN (v4).pdf', 'web'),
        ('選項D概念對照：李宏毅「機器學習 2021 Spring」第 03 章 1. Image Classification（卷積神經網路處理影像分類）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89.html#9700e659-59a4-4391-9998-adfa734d0fe3', 'site'),
        ('選項D概念對照：林軒田《機器學習技法》第 13 講 Deep Learning（多層神經網路逐層抽取特徵）；錯項具名 CNN，技法第13講 Deep Learning', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/213_handout.pdf', 'site'),
    ],
    ('115.4-3.第一科', 33): [
        ('題幹／正解對照：林軒田《機器學習基石》第 08 講 Noise and Error（雜訊與錯誤衡量）；正解損失函數量化預測落差，基石第08講 Noise and Error 的誤差衡量直接對應', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/08_handout.pdf', 'site'),
        ('選項C概念對照：李宏毅 ML2021 第 02.2 章 Deep Learning 類神經網路優化技巧（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/2021-spring.php', 'web'),
    ],
    ('115.4-3.第一科', 34): [
        ('題幹／正解對照：李宏毅《生成式AI導論 2024》第1講：生成式AI是什麼？（課程頁）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
    ],
    ('115.4-3.第一科', 35): [
        ('選項A概念對照：李宏毅「機器學習 2021 Spring」第 02.1 章 2.2.1 Overfitting（以 Data Augmentation 等方式增加訓練資料）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.1-DeepLearning-General%20Guidance/02.1-DeepLearning-General%20Guidance.html#928c829d-044c-4413-b8ac-ee4aa843e049', 'site'),
        ('選項A概念對照：林軒田《機器學習基石》第 06 講 Theory of Generalization（泛化理論）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/06_handout.pdf', 'site'),
    ],
    ('115.4-3.第一科', 36): [
        ('題幹／正解對照：李宏毅「機器學習 2021 Spring」第 10 章 4.3 Global Explanation（模型整體決策機制與行為模式）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/10-Explainable%20ML/10-Explainable%20ML.html#4e53b32b-7020-4540-ab5d-9583704998b2', 'site'),
    ],
    ('115.4-3.第一科', 37): [
        ('選項B概念對照：李宏毅「機器學習 2021 Spring」第 03 章 1. Image Classification（卷積神經網路處理影像分類）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89.html#9700e659-59a4-4391-9998-adfa734d0fe3', 'site'),
    ],
    ('115.4-3.第一科', 39): [
        ('題幹／正解對照：李宏毅《生成式AI導論 2024》第18講：經典影像生成方法（VAE, Flow, Diffusion, GAN）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
        ('選項A概念對照：李宏毅「機器學習 2021 Spring」第 06 章 2. Generative Adversarial Network（GAN 生成器與判別器的對抗訓練）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89.html#80372bef-4cff-4ace-ac49-78f9a0136956', 'site'),
        ('選項B概念對照：李宏毅「機器學習 2021 Spring」第 03 章 1. Image Classification（卷積神經網路處理影像分類）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89.html#9700e659-59a4-4391-9998-adfa734d0fe3', 'site'),
        ('選項B概念對照：林軒田《機器學習技法》第 13 講 Deep Learning（多層神經網路逐層抽取特徵）；錯項具名 CNN，技法第13講 Deep Learning', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/213_handout.pdf', 'site'),
    ],
    ('115.4-3.第一科', 40): [
        ('選項A概念對照：李宏毅「機器學習 2021 Spring」第 02.1 章 2.2.1 Overfitting（以 Data Augmentation 等方式增加訓練資料）', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.1-DeepLearning-General%20Guidance/02.1-DeepLearning-General%20Guidance.html#928c829d-044c-4413-b8ac-ee4aa843e049', 'site'),
        ('選項C概念對照：李宏毅 ML2021 第 02.2 章 Deep Learning 類神經網路優化技巧（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/2021-spring.php', 'web'),
        ('選項A概念對照：林軒田《機器學習基石》第 13 講 Hazard of Overfitting（過擬合與泛化風險）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/13_handout.pdf', 'site'),
    ],
    ('115.4-3.第一科', 42): [
        ('題幹／正解對照：李宏毅《生成式AI導論 2024》大型語言模型訓練（Pre-train／Fine-tune／RLHF，課程頁）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
    ],
    ('115.4-3.第一科', 43): [
        ('選項D概念對照：李宏毅《生成式AI導論 2024》第4講：拆解問題與使用工具（RAG）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
    ],
    ('115.4-3.第一科', 48): [
        ('題幹／正解對照：李宏毅《生成式AI導論 2024》第4講：拆解問題與使用工具（RAG）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
        ('選項C概念對照：李宏毅 ML2021 第 07 章 Self-Supervised Learning（BERT 預訓練與 Fine-tune）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/2021-spring.php', 'web'),
    ],
    ('115.4-3.第一科', 49): [
        ('題幹／正解對照：李宏毅《生成式AI導論 2024》第1講：生成式AI是什麼？（課程頁）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
    ],
    ('115.4-3.第一科', 50): [
        ('題幹／正解對照：李宏毅《生成式AI導論 2024》第4講：拆解問題與使用工具（RAG）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
        ('選項A概念對照：李宏毅 ML2021 第 07 章 Self-Supervised Learning（BERT 預訓練與 Fine-tune）（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/2021-spring.php', 'web'),
    ],
    ('115.4-4.第一科', 2): [
        ('題幹／正解對照：李宏毅 ML2021 第01章基本概念：分類輸出類別、迴歸輸出數值（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/2021-spring.php', 'web'),
    ],
    ('115.4-4.第一科', 5): [
        ('題幹／正解對照：李宏毅 ML2021 第11章 Domain Shift：訓練與實際輸入分佈不同造成表現下降', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/11-Domain%20Adaptation/11-Domain%20Adaptation.html#0e80e3c0-ab25-4608-bebe-29634ac792d5', 'site'),
        ('題幹／正解對照：林軒田基石F05 Training vs Testing：訓練與測試資料分佈假設', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/05_handout.pdf', 'site'),
    ],
    ('115.4-4.第一科', 9): [
        ('題幹／正解對照：林軒田基石F12 Nonlinear Transformation：特徵轉換改變表示維度', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/12_handout.pdf', 'site'),
    ],
    ('115.4-4.第一科', 10): [
        ('題幹／正解對照：林軒田基石F08 Noise and Error：雜訊與真實訊號對學習的影響', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/08_handout.pdf', 'site'),
    ],
    ('115.4-4.第一科', 12): [
        ('題幹／正解對照：林軒田基石F14 Regularization：L1稀疏解只保留少數特徵', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/14_handout.pdf', 'site'),
        ('選項D概念對照：李宏毅 ML2021 第02.2章 Feature Normalization：特徵標準化至相近尺度', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7.html#4627876a-a03a-4b9e-bbf3-e5c09f718c91', 'site'),
        ('選項B概念對照：林軒田基石F12 Nonlinear Transformation：特徵轉換／離散化', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/12_handout.pdf', 'site'),
    ],
    ('115.4-4.第一科', 13): [
        ('題幹／正解對照：林軒田基石F16 Three Learning Principles：Data Snooping資料使用原則', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/16_handout.pdf', 'site'),
        ('選項A概念對照：李宏毅 ML2021 第02.1章 Overfitting', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.1-DeepLearning-General%20Guidance/02.1-DeepLearning-General%20Guidance.html#928c829d-044c-4413-b8ac-ee4aa843e049', 'site'),
        ('選項A概念對照：林軒田基石F13 Hazard of Overfitting', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/13_handout.pdf', 'site'),
        ('選項D概念對照：林軒田基石F05 Training vs Testing：抽樣與分佈假設', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/05_handout.pdf', 'site'),
    ],
    ('115.4-4.第一科', 14): [
        ('題幹／正解對照：林軒田基石F12 Nonlinear Transformation', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/12_handout.pdf', 'site'),
        ('選項C概念對照：李宏毅 ML2021 第02.2章 Feature Normalization', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7/02.2-DeepLearning-%E9%A1%9E%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%E5%84%AA%E5%8C%96%E6%8A%80%E5%B7%A7.html#4627876a-a03a-4b9e-bbf3-e5c09f718c91', 'site'),
    ],
    ('115.4-4.第一科', 18): [
        ('題幹／正解對照：李宏毅 ML2021 第01章基本概念：分類任務（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/2021-spring.php', 'web'),
        ('選項C概念對照：李宏毅 ML2021 第12章 RL：獎勵訊號調整策略', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89/12-Reinforcement%20Learning%EF%BC%88%E5%BC%B7%E5%8C%96%E5%AD%B8%E7%BF%92%EF%BC%89.html#97bfb8c0-6dc5-452c-bf1d-0f710901f74b', 'site'),
    ],
    ('115.4-4.第一科', 19): [
        ('題幹／正解對照：林軒田《機器學習基石》第 06 講 Theory of Generalization（泛化理論）', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/06_handout.pdf', 'site'),
    ],
    ('115.4-4.第一科', 20): [
        ('題幹／正解對照：林軒田基石F03 Types of Learning：迴歸輸出數值、分類輸出類別', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/03_handout.pdf', 'site'),
    ],
    ('115.4-4.第一科', 22): [
        ('題幹／正解對照：李宏毅 ML2021 第01章 Regression：輸出一個數值', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B.html#975f2bd5-96c2-4974-9f5c-f499134bac41', 'site'),
    ],
    ('115.4-4.第一科', 23): [
        ('題幹／正解對照：李宏毅 ML2021 第11章 Domain Shift', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/11-Domain%20Adaptation/11-Domain%20Adaptation.html#0e80e3c0-ab25-4608-bebe-29634ac792d5', 'site'),
        ('題幹／正解對照：李宏毅 ML2021 第13章 Catastrophic Forgetting', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/13-Life%20Long%20Learning%EF%BC%88%E7%B5%82%E8%BA%AB%E5%AD%B8%E7%BF%92%EF%BC%89/13-Life%20Long%20Learning%EF%BC%88%E7%B5%82%E8%BA%AB%E5%AD%B8%E7%BF%92%EF%BC%89.html#0a3fb3b7-cfb6-42a5-ac70-a89c8b93300c', 'site'),
        ('題幹／正解對照：林軒田基石F05 Training vs Testing：分佈假設', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/05_handout.pdf', 'site'),
    ],
    ('115.4-4.第一科', 24): [
        ('題幹／正解對照：李宏毅 ML2021 第02.3章 Classification：分類結果評估（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/ml/2021-spring.php', 'web'),
    ],
    ('115.4-4.第一科', 26): [
        ('選項A概念對照：林軒田基石F09 Linear Regression', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/09_handout.pdf', 'site'),
        ('選項B概念對照：林軒田基石F10 Logistic Regression：sigmoid機率二元分類', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/10_handout.pdf', 'site'),
        ('選項C概念對照：林軒田技法T09 Decision Tree', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/209_handout.pdf', 'site'),
        ('選項D概念對照：林軒田技法T10 Random Forest', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/210_handout.pdf', 'site'),
    ],
    ('115.4-4.第一科', 28): [
        ('題幹／正解對照：李宏毅 ML2021 第02.1章 Overfitting', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.1-DeepLearning-General%20Guidance/02.1-DeepLearning-General%20Guidance.html#928c829d-044c-4413-b8ac-ee4aa843e049', 'site'),
        ('題幹／正解對照：林軒田基石F13 Hazard of Overfitting', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/13_handout.pdf', 'site'),
    ],
    ('115.4-4.第一科', 29): [
        ('題幹／正解對照：李宏毅 ML2021 第04章 Self-attention vs RNN：RNN依序傳遞序列資訊', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/04-Self-attention/04-Self-attention.html#2237571b-2c19-4356-87f2-76a8fdd1af33', 'site'),
        ('選項B概念對照：李宏毅 ML2021 第01章 Regression', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B/01-%E6%A9%9F%E5%99%A8%E5%AD%B8%E7%BF%92%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E7%B0%A1%E4%BB%8B.html#975f2bd5-96c2-4974-9f5c-f499134bac41', 'site'),
        ('選項A概念對照：林軒田基石F03 Types of Learning：非監督分群', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/03_handout.pdf', 'site'),
        ('選項B概念對照：林軒田基石F09 Linear Regression', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/09_handout.pdf', 'site'),
        ('選項D概念對照：林軒田技法T09 Decision Tree', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/209_handout.pdf', 'site'),
    ],
    ('115.4-4.第一科', 32): [
        ('題幹／正解對照：李宏毅 ML2021 第10章 Global Explanation：整體決策行為', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/10-Explainable%20ML/10-Explainable%20ML.html#4e53b32b-7020-4540-ab5d-9583704998b2', 'site'),
    ],
    ('115.4-4.第一科', 34): [
        ('選項B概念對照：李宏毅生成式AI導論2024：RAG以檢索文件輔助生成（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
        ('選項C概念對照：李宏毅 ML2021 第05章 Transformer架構', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/05-Transformer/05-Transformer.html#7d26a2d4-95fc-4b84-8587-b2173f441a60', 'site'),
    ],
    ('115.4-4.第一科', 35): [
        ('題幹／正解對照：李宏毅 ML2021 第07章 GPT：以已知詞預測下一個詞', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/07-Self-Supervised%20Learning%EF%BC%88BERT%EF%BC%89/07-Self-Supervised%20Learning%EF%BC%88BERT%EF%BC%89.html#87da1a39-5b86-472c-acb2-62d3a51b0dd9', 'site'),
        ('選項D概念對照：李宏毅 ML2021 第04章 Self-attention運作原理', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/04-Self-attention/04-Self-attention.html#db84ae0e-ea3a-46eb-b6b3-96b5a8fa7c6c', 'site'),
    ],
    ('115.4-4.第一科', 36): [
        ('選項D概念對照：李宏毅生成式AI導論2024第18講：VAE、Flow、Diffusion、GAN影像生成方法（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
    ],
    ('115.4-4.第一科', 38): [
        ('題幹／正解對照：李宏毅 GenAI-ML 2025 Context Engineering：上下文內容管理（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/GenAI-ML/2025-fall-course-data/Agent.pdf', 'web'),
        ('選項D概念對照：李宏毅 ML2021 第13章 Catastrophic Forgetting', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/13-Life%20Long%20Learning%EF%BC%88%E7%B5%82%E8%BA%AB%E5%AD%B8%E7%BF%92%EF%BC%89/13-Life%20Long%20Learning%EF%BC%88%E7%B5%82%E8%BA%AB%E5%AD%B8%E7%BF%92%EF%BC%89.html#0a3fb3b7-cfb6-42a5-ac70-a89c8b93300c', 'site'),
    ],
    ('115.4-4.第一科', 40): [
        ('選項A概念對照：李宏毅 ML2021 第03章 CNN Image Classification', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89/03-CNN%EF%BC%88%E5%8D%B7%E7%A9%8D%E7%A5%9E%E7%B6%93%E7%B6%B2%E8%B7%AF%EF%BC%89.html#9700e659-59a4-4391-9998-adfa734d0fe3', 'site'),
        ('選項B概念對照：李宏毅 ML2021 第06章 GAN生成器與判別器對抗訓練', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89.html#80372bef-4cff-4ace-ac49-78f9a0136956', 'site'),
        ('選項C概念對照：李宏毅生成式AI導論2024第18講：Diffusion影像生成（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
    ],
    ('115.4-4.第一科', 41): [
        ('題幹／正解對照：李宏毅生成式AI導論2024：RAG檢索文件後生成（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
        ('題幹／正解對照：李宏毅 ML2021 第07章 GPT：預測下一個詞', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/07-Self-Supervised%20Learning%EF%BC%88BERT%EF%BC%89/07-Self-Supervised%20Learning%EF%BC%88BERT%EF%BC%89.html#87da1a39-5b86-472c-acb2-62d3a51b0dd9', 'site'),
    ],
    ('115.4-4.第一科', 42): [
        ('題幹／正解對照：李宏毅 ML2021 第02.1章 Cross Validation：以validation set評估', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/02.1-DeepLearning-General%20Guidance/02.1-DeepLearning-General%20Guidance.html#6893be40-2e43-49ea-8731-c16a2ce2c3eb', 'site'),
        ('題幹／正解對照：林軒田基石F15 Validation：驗證集評估未來表現', 'https://www.csie.ntu.edu.tw/~htlin/mooc/doc/15_handout.pdf', 'site'),
    ],
    ('115.4-4.第一科', 43): [
        ('題幹／正解對照：李宏毅 ML2021 第05章 Transformer架構', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/05-Transformer/05-Transformer.html#7d26a2d4-95fc-4b84-8587-b2173f441a60', 'site'),
    ],
    ('115.4-4.第一科', 45): [
        ('題幹／正解對照：李宏毅生成式AI導論2024：微調與Adapter少量調整參數（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
        ('選項C概念對照：李宏毅生成式AI導論2024：提供範例的In-context Learning（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
    ],
    ('115.4-4.第一科', 46): [
        ('題幹／正解對照：李宏毅生成式AI導論2024：In-context Learning依範例完成任務（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
        ('選項C概念對照：李宏毅生成式AI導論2024第6講：大型語言模型自我學習預訓練（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
        ('選項D概念對照：李宏毅生成式AI導論2024：LoRA凍結原權重訓練低秩參數（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
    ],
    ('115.4-4.第一科', 47): [
        ('題幹／正解對照：李宏毅 ML2021 第06章 GAN：判別器判斷生成結果', 'https://johnathaninchliao-droid.github.io/practice_test_IPAS500/course-sources/li-hung-yi-ml2021/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89/06-Generative%20Adversarial%20Network%EF%BC%88GAN%EF%BC%89.html#80372bef-4cff-4ace-ac49-78f9a0136956', 'site'),
    ],
    ('115.4-4.第一科', 48): [
        ('題幹／正解對照：李宏毅生成式AI導論2024第9講：以大型語言模型打造AI Agent（網路補充：官方課程頁／講義，查閱 2026-12-29）', 'https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php', 'web'),
    ],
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
    """Rows emitted by this script on DATE / NEW_DATE / COURSE_DATE (safe to rebuild)."""
    if not line.startswith('|'):
        return False
    if DATE not in line and NEW_DATE not in line and COURSE_DATE not in line:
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
    cr_codes = LX_ROWS.get((set_name, num), []) + LH_ROWS.get((set_name, num), [])
    for code in cr_codes:
        claim, url = COURSE_ROWS[code]
        if url not in urls:
            urls.add(url)
            new_rows.append('| %s | %s | %s |' % (claim, url, COURSE_STATUS))
    existing_claims = '\n'.join(lines)
    for claim, url, category in EXTRA_COURSE_ROWS.get((set_name, num), []):
        if claim in existing_claims:
            continue
        status = ('已列入對照：課程筆記與講義（2026-12-29 稽核補充）' if category == 'site'
                  else '延伸知識：官方課程頁／講義網路補充（查閱 2026-12-29）')
        new_rows.append('| %s | %s | %s |' % (claim, url, status))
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
