# 🎵 网易云音乐评论数据分析

> 🔥 一键获取网易云音乐排行榜数据，**专业级数据清洗** + **交互式可视化**
>
> v2.0 升级版：TF-IDF智能去重 + 多维度垃圾检测 + Plotly交互图表

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/SpicyTripe/netease-music-analysis/pulls)

**如果这个项目对你有帮助，请给一个 ⭐ Star 支持一下！**

---

## ✨ 项目亮点

| 功能 | v1.0 基础版 | v2.0 专业版 |
|------|------------|------------|
| 🕷️ **自动爬虫** | ✅ 400+首歌曲 | ✅ 支持断点续传 |
| 🧹 **数据清洗** | 基础去重 | ✅ **TF-IDF智能去重 + 多维度垃圾检测** |
| 🧠 **NLP分析** | SnowNLP情感分析 | ✅ + 繁简转换 + 文本标准化 |
| 📊 **可视化** | 静态PNG图表 | ✅ **Plotly交互式仪表板** |
| ☁️ **词云** | 静态图片 | ✅ **Pyecharts交互式词云** |
| 📈 **分析** | 基础统计 | ✅ **歌曲多维对比 + 情感趋势** |
| 📁 **管理** | 手动分类 | ✅ 自动创建项目目录 |

## 🆕 v2.0 新功能

### 1. 专业数据清洗算法

```
[1/6] 基础清洗...
  ✓ 删除 52 条

[2/6] 智能去重（模糊匹配）...
  计算文本相似度...
  聚类相似评论...
  ✓ 删除 23 条相似评论

[3/6] 垃圾评论检测...
  ✓ 删除 15 条垃圾评论

[4/6] 异常值检测...
  ✓ 检测到 8 个点赞数异常值（已标记）
  ✓ 检测到 3 个长度异常值（已标记）

[5/6] 文本标准化...
  ✓ 繁体转简体
  ✓ 表情符号标准化
  ✓ 中文分词

[6/6] 数据质量评估...
  数据质量报告:
    完整性: 98.5%
    唯一性: 100.0%
    平均长度: 24.3字符
    有效评论: 89.2%
    质量评分: 92.3/100
```

**核心算法**：
- **TF-IDF + DBSCAN**: 字符级n-gram计算相似度，聚类去除重复评论
- **多维度垃圾评分**: 广告关键词、求关注、重复字符、异常长度等7个维度
- **异常值检测**: IQR方法检测点赞数异常，Z-score检测长度异常
- **质量评估**: 完整性、唯一性、有效性、平均长度4个指标

### 2. 交互式可视化

生成的HTML文件支持：
- 🖱️ **鼠标悬停**显示详细信息
- 🔍 **缩放/拖拽**查看细节
- 📊 **点击图例**筛选数据
- 🎨 **动态交互**探索数据

**可视化类型**：
1. **交互式仪表板** - 6个子图联动分析
2. **交互式词云** - 鼠标悬停显示词频
3. **歌曲多维对比** - 平行坐标图对比分析
4. **情感趋势图** - 时间序列分析

---

## 🚀 快速开始

### 1. 安装依赖

```bash
# 克隆项目
git clone https://github.com/SpicyTripe/netease-music-analysis.git
cd netease-music-analysis

# 安装依赖（使用清华镜像加速）
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2. 运行分析

**一键运行完整流程**：
```bash
# 完整流程：爬虫 → 清洗 → 可视化
python 代码/main.py
```

**分步运行**：
```bash
# 1. 爬取数据
python 代码/netease_music_crawler.py
python 代码/netease_comments_crawler.py

# 2. 专业清洗
python 代码/professional_cleaner.py 数据/评论数据.csv

# 3. 交互式可视化
python 代码/interactive_visualizer.py 数据/comments_cleaned.csv
```

**跳过爬虫（已有数据）**：
```bash
python 代码/main.py --skip-crawl --input 你的数据.csv
```

### 3. 查看结果

运行完成后，打开 `输出/` 文件夹：
```bash
# 用浏览器打开HTML文件
open 输出/dashboard.html        # Mac
start 输出/dashboard.html       # Windows
xdg-open 输出/dashboard.html    # Linux
```

**就这么简单！3步完成从数据获取到交互式可视化的全流程。**

---

## 📊 效果展示

### 数据清洗对比

| 清洗方法 | 简单版 | 专业版 |
|---------|--------|--------|
| **去重** | 完全匹配 | TF-IDF + DBSCAN聚类 |
| **垃圾检测** | 关键词匹配 | 7维度评分(0-1) |
| **异常检测** | 无 | IQR + Z-score |
| **文本处理** | 去空格 | 繁简转换+标准化+分词 |
| **质量评估** | 无 | 4指标评分系统 |
| **可视化** | 静态PNG | 交互式HTML |

### 可视化效果

**交互式仪表板** - 6个图表联动：
- 情感分布饼图（悬停显示数值）
- 情感值分布直方图（可缩放）
- 评论长度vs点赞散点图（颜色表示情感）
- 高频词柱状图（悬停显示次数）
- 点赞数箱线图（显示异常值）
- 评论时间热力图（按星期/小时）

**交互式词云** - Pyecharts渲染：
- 鼠标悬停显示词频
- 可配置字体大小
- 自适应布局

**歌曲对比分析** - 平行坐标图：
- 评论数、平均点赞、平均情感、平均长度
- 颜色映射情感值
- 多维度对比TOP20歌曲

---

## 📁 项目结构

```
网易云音乐评论分析/
├── README.md                          # 项目说明
├── requirements.txt                   # 依赖列表
├── .gitignore
│
├── 代码/
│   ├── main.py                        # 主入口（一键运行）
│   ├── professional_cleaner.py        # 专业清洗算法
│   ├── interactive_visualizer.py      # 交互式可视化
│   ├── netease_music_crawler.py       # 爬虫 - 歌曲
│   ├── netease_comments_crawler.py    # 爬虫 - 评论
│   └── analysis_v2.py                 # 基础版分析
│
├── 数据/                              # 自动生成
│   ├── songs.csv                      # 歌曲数据
│   ├── comments_raw.csv               # 原始评论
│   └── comments_cleaned.csv           # 清洗后数据
│
└── 输出/                              # 自动生成
    ├── dashboard.html                 # 交互式仪表板
    ├── wordcloud_interactive.html     # 交互式词云
    ├── song_comparison.html           # 歌曲对比图
    └── sentiment_trend.html           # 情感趋势图
```

---

## 🧹 专业清洗算法详解

### 1. TF-IDF智能去重

```python
# 使用字符级n-gram计算文本相似度
vectorizer = TfidfVectorizer(analyzer='char', ngram_range=(2, 4))
tfidf_matrix = vectorizer.fit_transform(texts)

# DBSCAN聚类相似评论
clustering = DBSCAN(eps=0.3, min_samples=2, metric='cosine', n_jobs=-1)
clusters = clustering.fit_predict(tfidf_matrix)

# 每个聚类保留最长的一条
```

**优势**：可以检测改写、微调的重复评论，而不仅仅是完全相同的文本。

### 2. 多维度垃圾评分

```python
def _calculate_spam_score(self, row):
    score = 0.0
    content = str(row.get('content', ''))

    # 7个维度评分
    if any(kw in content for kw in ad_keywords):        score += 0.5  # 广告
    if any(kw in content for kw in follow_keywords):    score += 0.4  # 求关注
    if re.match(r'^(\[.*?\])+$', content):              score += 0.3  # 纯表情
    if unique_ratio < 0.3:                              score += 0.4  # 重复字符
    if len(content) < 3:                                score += 0.6  # 太短
    if len(content) > 100 and liked_count < 5:          score += 0.3  # 可疑长评

    return min(score, 1.0)

# 分数>0.7判定为垃圾评论
```

### 3. 异常值检测

```python
# IQR方法检测点赞数异常
Q1 = df['liked_count'].quantile(0.25)
Q3 = df['liked_count'].quantile(0.75)
IQR = Q3 - Q1
outliers = (df['liked_count'] < Q1 - 1.5*IQR) | (df['liked_count'] > Q3 + 1.5*IQR)

# Z-score检测长度异常
z_score = abs((length - mean) / std)
length_outliers = z_score > 3
```

### 4. 数据质量评估

```python
质量评分 = (
    完整性 * 0.3 +      # 非空值比例
    唯一性 * 0.3 +      # 不重复比例
    长度合理性 * 0.2 +  # 平均长度/50
    有效率 * 0.2        # 长度>10的比例
)
```

---

## 🛠️ 技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| `requests` | 2.28+ | 网页爬取 |
| `pandas` | 1.5+ | 数据处理 |
| `jieba` | 0.42+ | 中文分词 |
| `SnowNLP` | 0.12+ | 情感分析 |
| `scikit-learn` | 1.0+ | TF-IDF + DBSCAN |
| `plotly` | 5.14+ | 交互式可视化 |
| `pyecharts` | 2.0+ | 交互式词云 |
| `zhconv` | 1.7+ | 繁简转换 |

---

## 🤔 常见问题

**Q: 图表中文显示为方块？**
A: 修改字体路径：
```python
# Windows
FONT_PATH = 'C:/Windows/Fonts/msyh.ttc'
# macOS
FONT_PATH = '/System/Library/Fonts/PingFang.ttc'
```

**Q: 如何获取10万级数据？**
A: 修改爬虫参数，增加爬取时间：
```python
# 在netease_comments_crawler.py中
for song in songs[:200]:  # 改为200首
    ...
```

**Q: 交互式HTML文件太大？**
A: 减少采样数量：
```python
# 在interactive_visualizer.py中
sample_size = min(500, len(self.df))  # 改为500
```

**Q: 如何自定义清洗规则？**
A: 编辑 `professional_cleaner.py` 中的 `_calculate_spam_score` 方法。

---

## 📝 更新日志

### v2.0 (2026-06-11)
- ✨ 新增 TF-IDF + DBSCAN 智能去重
- ✨ 新增 7维度垃圾评论评分
- ✨ 新增 IQR + Z-score 异常检测
- ✨ 新增 繁简转换 + 文本标准化
- ✨ 新增 数据质量评估系统
- ✨ 新增 Plotly 交互式仪表板
- ✨ 新增 Pyecharts 交互式词云
- ✨ 新增 歌曲多维对比分析
- ✨ 新增 情感趋势分析
- 🐛 修复 中文字体显示问题
- 🐛 修复 文件路径管理

### v1.0 (2026-06-11)
- 🎉 首次发布
- 基础爬虫 + 数据清洗 + 静态可视化

---

## ⚠️ 免责声明

本项目仅用于**学习交流**，请遵守相关法律法规：
- 请勿用于商业用途
- 请控制请求频率，不要对服务器造成压力
- 数据版权归网易云音乐所有

---

## 🙏 支持项目

如果你觉得这个项目有用，欢迎：

1. ⭐ **给一个 Star** - 这是最大的鼓励！
2. 🔱 **Fork 改进** - 欢迎提交PR
3. 🐛 **反馈问题** - 提交Issue
4. 📢 **分享给朋友** - 让更多人受益

---

**Made with ❤️ by [SpicyTripe](https://github.com/SpicyTripe)**
