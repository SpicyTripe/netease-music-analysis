# 🎵 网易云音乐评论数据分析

> 🔥 一键获取网易云音乐排行榜数据，自动清洗 + NLP情感分析 + 7张精美可视化图表
> 
> 从零开始，5分钟跑通整个数据分析流程！

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/SpicyTripe/netease-music-analysis/pulls)

**如果这个项目对你有帮助，请给一个 ⭐ Star 支持一下！**

---

## ✨ 项目亮点

| 功能 | 说明 |
|------|------|
| 🕷️ **自动爬虫** | 自动获取飙升榜/热歌榜/新歌榜/原创榜，400+首歌曲信息 |
| 💬 **评论采集** | 一键获取热门评论+最新评论，含点赞数、用户信息 |
| 🧹 **智能清洗** | 5层数据清洗（去重/反刷屏/去广告/无意义过滤/文本清理） |
| 🧠 **NLP分析** | 基于SnowNLP的情感分析，自动分类积极/中性/消极 |
| 📊 **精美可视化** | 7张专业级图表，支持中文显示，直接用于报告/PPT |
| 📁 **分类管理** | 数据/图片/代码自动分类存放 |

## 📸 效果展示

### 数据清洗
```
原始数据: 878 条评论
  [1/5] 移除完全重复: 52 条
  [2/5] 移除刷屏用户: 47 条 (1个用户)
  [3/5] 移除无意义: 66 条 (太短/纯数字/重复字符)
  [4/5] 移除可疑内容: 1 条 (求关注/广告)
  [5/5] 文本清理完成
最终数据: 724 条 (删除 154 条问题数据)
```

### 分析结果
- 🎯 **情感分布**: 积极60.1% | 消极22.1% | 中性17.8%
- 🔥 **热门评论**平均点赞 5,019 | **最新评论**平均点赞 0.4
- 🌙 **凌晨评论最多** (39.6%)，深夜听歌党最多！
- 💬 **高频词**: 首歌(42)、感觉(36)、喜欢(31)、好听(26)、AI(20)

### 可视化图表

| 图表 | 预览 |
|------|------|
| 情感分析 | ![情感分析](图片/01_情感分析.png) |
| 互动分析 | ![互动分析](图片/02_互动分析.png) |
| 时间分析 | ![时间分析](图片/03_时间分析.png) |
| 内容分析 | ![内容分析](图片/04_内容分析.png) |
| 歌曲排行 | ![歌曲排行](图片/05_歌曲排行.png) |
| 相关性矩阵 | ![相关性矩阵](图片/06_相关性矩阵.png) |
| 词云 | ![词云](图片/07_词云.png) |

## 🚀 快速开始

### 1. 环境要求

- Python 3.8+
- Windows / macOS / Linux

### 2. 安装依赖

```bash
# 克隆项目
git clone https://github.com/SpicyTripe/netease-music-analysis.git
cd netease-music-analysis

# 安装依赖（使用清华镜像加速）
pip install requests beautifulsoup4 pandas jieba snownlp matplotlib wordcloud seaborn \
    -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn
```

### 3. 运行

```bash
# 第一步：爬取歌曲排行榜数据
python 代码/netease_music_crawler.py

# 第二步：爬取评论数据
python 代码/netease_comments_crawler.py

# 第三步：数据清洗 + 分析 + 可视化（一键完成）
python 代码/analysis_v2.py
```

运行完成后，所有结果自动保存到对应文件夹：
```
网易云音乐评论分析/
├── 数据/          ← CSV数据文件
├── 图片/          ← 7张可视化图表
└── 代码/          ← Python脚本
```

**就这么简单！3步完成从数据获取到分析可视化的全流程。**

## 🧹 数据清洗算法

本项目实现了5层数据清洗，确保分析结果准确：

| 层级 | 清洗策略 | 说明 |
|------|---------|------|
| 1 | 完全去重 | 相同用户+相同内容的重复评论 |
| 2 | 刷屏检测 | 评论数>10的用户自动过滤 |
| 3 | 无意义过滤 | 太短(<3字)、纯数字、重复字符(如"啊啊啊啊") |
| 4 | 可疑内容 | 广告营销、求关注、可疑长评论 |
| 5 | 文本清理 | 去除HTML标签、多余空格、特殊字符 |

### 清洗案例
```
发现刷屏用户: 兔崽爱吃菜
  在47首歌下发送完全相同的评论:
  "想找个可以一起陪我听歌的男盆友，有没有🥹🥹"
  → 已自动清除 ✅
```

## 📊 分析方法

### 情感分析
- 使用 **SnowNLP** 进行中文情感分析
- 情感值范围: 0(消极) ~ 1(积极)
- 分类标准: >0.6积极 | 0.4~0.6中性 | <0.4消极

### 高频词分析
- 使用 **jieba** 中文分词
- 自动过滤停用词（的、了、是、我...）
- 生成词云图

### 互动分析
- 对比热门评论 vs 最新评论的点赞数、长度、情感差异
- 分析评论长度与点赞数的关系

## 🛠️ 技术栈

| 技术 | 用途 |
|------|------|
| `requests` + `BeautifulSoup` | 网页爬取与解析 |
| `pandas` | 数据处理 |
| `jieba` | 中文分词 |
| `SnowNLP` | 中文情感分析 |
| `matplotlib` + `seaborn` | 数据可视化 |
| `wordcloud` | 词云生成 |

## 📂 项目结构

```
netease-music-analysis/
├── README.md
├── requirements.txt
├── .gitignore
├── 代码/
│   ├── netease_music_crawler.py      # 爬虫 - 获取排行榜
│   ├── netease_comments_crawler.py   # 爬虫 - 获取评论
│   └── analysis_v2.py                # 数据清洗 + 分析 + 可视化
├── 数据/                              # 运行后自动生成
│   ├── 评论数据_清洗后.csv
│   ├── 评论数据_完整分析.csv
│   └── netease_*.csv
└── 图片/                              # 运行后自动生成
    ├── 01_情感分析.png
    ├── 02_互动分析.png
    └── ...
```

## 🤔 常见问题

**Q: 爬取失败怎么办？**
A: 可能是网络问题或接口变化。尝试：
1. 检查网络连接
2. 降低请求频率（修改脚本中的等待时间）
3. 更换User-Agent

**Q: 图表中文显示为方块？**
A: 修改脚本中的字体路径：
```python
FONT_PATH = 'C:/Windows/Fonts/msyh.ttc'  # Windows微软雅黑
# FONT_PATH = '/System/Library/Fonts/PingFang.ttc'  # macOS
```

**Q: 如何获取更多数据？**
A: 修改爬虫脚本中的歌曲数量参数，但请注意：
- 保持合理的请求频率（建议>5秒/次）
- 仅用于个人学习研究
- 遵守相关法律法规

## ⚠️ 免责声明

本项目仅用于**学习交流**，请遵守相关法律法规：
- 请勿用于商业用途
- 请控制请求频率，不要对服务器造成压力
- 数据版权归网易云音乐所有

## 📝 License

MIT License

## 🙏 支持项目

如果你觉得这个项目有用，欢迎：

1. ⭐ **给一个 Star** - 这是最大的鼓励！
2. 🔱 **Fork 改进** - 欢迎提交PR
3. 🐛 **反馈问题** - 提交Issue
4. 📢 **分享给朋友** - 让更多人受益

---

**Made with ❤️ by [SpicyTripe](https://github.com/SpicyTripe)**
