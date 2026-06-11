#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网易云音乐评论数据清洗与高级分析 v2
- 修复中文字体显示
- 所有文件输出到项目文件夹
"""

import pandas as pd
import numpy as np
import jieba
from collections import Counter
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import re
from snownlp import SnowNLP
import sys
import os

sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# 配置
# ============================================================
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_DIR, '数据')
IMG_DIR = os.path.join(PROJECT_DIR, '图片')

for d in [DATA_DIR, IMG_DIR]:
    os.makedirs(d, exist_ok=True)

# 修复中文字体：直接用字体文件路径
FONT_PATH = 'C:/Windows/Fonts/msyh.ttc'  # 微软雅黑
font_prop = fm.FontProperties(fname=FONT_PATH)
fm.fontManager.addfont(FONT_PATH)

plt.rcParams['font.family'] = font_prop.get_name()
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.sans-serif'] = [font_prop.get_name()]

# 高DPI设置
DPI = 150

# 配色方案
COLORS = {
    'primary': '#2D599A',
    'positive': '#27AE60',
    'neutral': '#F39C12',
    'negative': '#E74C3C',
    'hot': '#E74C3C',
    'latest': '#3498DB',
    'accent': '#8E44AD',
    'bg': '#FAFAFA',
    'grid': '#E0E0E0',
    'palette': ['#2D599A', '#27AE60', '#E74C3C', '#F39C12', '#8E44AD',
                '#1ABC9C', '#E67E22', '#3498DB', '#95A5A6', '#34495E']
}


def set_ax_style(ax, title='', xlabel='', ylabel=''):
    """统一设置图表样式"""
    if title:
        ax.set_title(title, fontproperties=font_prop, fontsize=16, fontweight='bold', pad=15)
    if xlabel:
        ax.set_xlabel(xlabel, fontproperties=font_prop, fontsize=12)
    if ylabel:
        ax.set_ylabel(ylabel, fontproperties=font_prop, fontsize=12)
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontproperties(font_prop)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.set_facecolor(COLORS['bg'])


# ============================================================
# 数据清洗
# ============================================================
class CommentCleaner:
    def __init__(self, df):
        self.df = df.copy()
        self.stats = {}

    def clean_all(self):
        print("\n" + "=" * 60)
        print("数据清洗流程")
        print("=" * 60)
        print(f"\n  原始数据: {len(self.df)} 条")

        self.remove_exact_duplicates()
        self.remove_spam_users()
        self.remove_meaningless()
        self.remove_suspicious()
        self.clean_text()

        print(f"\n  最终数据: {len(self.df)} 条")
        print(f"  总计删除: {self.stats.get('total_removed', 0)} 条")
        return self.df

    def remove_exact_duplicates(self):
        before = len(self.df)
        self.df = self.df.drop_duplicates(subset=['user', 'content'], keep='first')
        removed = before - len(self.df)
        self.stats['duplicates'] = removed
        print(f"\n  [1/5] 移除完全重复: {removed} 条")

    def remove_spam_users(self):
        user_counts = self.df['user'].value_counts()
        spam_users = user_counts[user_counts > 10].index
        before = len(self.df)
        if len(spam_users) > 0:
            self.df = self.df[~self.df['user'].isin(spam_users)]
        removed = before - len(self.df)
        self.stats['spam_users'] = removed
        print(f"  [2/5] 移除刷屏用户: {removed} 条 ({len(spam_users)} 个用户)")
        for u in spam_users:
            print(f"         - {u}: {user_counts[u]} 条")

    def remove_meaningless(self):
        before = len(self.df)
        self.df['length'] = self.df['clean_content'].str.len()

        # 纯数字
        mask_num = self.df['clean_content'].str.match(r'^\d+$', na=False)
        # 重复字符 (如"啊啊啊啊")
        def is_repetitive(t):
            if not isinstance(t, str) or len(t) < 4:
                return False
            return len(set(t)) <= 2
        mask_rep = self.df['clean_content'].apply(is_repetitive)
        # 太短
        mask_short = self.df['length'] < 3
        # 纯表情
        mask_emoji = self.df['content'].str.match(r'^(\[.*?\])+$', na=False)

        mask_all = mask_num | mask_rep | mask_short | mask_emoji
        self.df = self.df[~mask_all]
        removed = before - len(self.df)
        self.stats['meaningless'] = removed
        print(f"  [3/5] 移除无意义: {removed} 条")
        print(f"         - 太短: {mask_short.sum()}, 纯数字: {mask_num.sum()}, 纯表情: {mask_emoji.sum()}, 重复字符: {mask_rep.sum()}")

    def remove_suspicious(self):
        before = len(self.df)
        ad_kw = ['加微信', '加QQ', '兼职', '赚钱', '推广', '代购']
        mask_ad = self.df['content'].apply(lambda x: any(k in str(x) for k in ad_kw))
        mask_follow = self.df['content'].str.contains('互粉|求粉|回粉|关注', na=False)
        mask_suspicious_long = (self.df['length'] > 100) & (self.df['liked_count'] < 5)

        mask_all = mask_ad | mask_follow | mask_suspicious_long
        self.df = self.df[~mask_all]
        removed = before - len(self.df)
        self.stats['suspicious'] = removed
        print(f"  [4/5] 移除可疑内容: {removed} 条")
        print(f"         - 广告: {mask_ad.sum()}, 求关注: {mask_follow.sum()}, 可疑长评: {mask_suspicious_long.sum()}")

    def clean_text(self):
        self.df['clean_content'] = self.df['clean_content'].str.strip()
        self.df['clean_content'] = self.df['clean_content'].str.replace(r'\s+', ' ', regex=True)
        self.df['clean_content'] = self.df['clean_content'].str.replace(r'<.*?>', '', regex=True)
        total = sum(self.stats.values())
        self.stats['total_removed'] = total
        print(f"  [5/5] 文本清理完成")


# ============================================================
# 数据分析
# ============================================================
class Analyzer:
    def __init__(self, df):
        self.df = df.copy()

    def analyze(self):
        print("\n" + "=" * 60)
        print("数据分析")
        print("=" * 60)
        self.basic_stats()
        self.sentiment_stats()
        self.engagement_stats()
        self.time_stats()
        self.content_stats()
        return self.df

    def basic_stats(self):
        print(f"\n  评论总数: {len(self.df)}")
        print(f"  独立用户: {self.df['user'].nunique()}")
        print(f"  歌曲数量: {self.df['song_name'].nunique()}")

    def sentiment_stats(self):
        print(f"\n  【情感分布】")
        for label, count in self.df['sentiment_label'].value_counts().items():
            bar = '#' * int(count / len(self.df) * 50)
            print(f"    {label}: {count:4d} ({count/len(self.df)*100:5.1f}%) {bar}")
        print(f"    平均值: {self.df['sentiment'].mean():.3f}")

    def engagement_stats(self):
        print(f"\n  【互动统计】")
        for t, label in [('hot', '热门'), ('latest', '最新')]:
            s = self.df[self.df['type'] == t]
            print(f"    {label}评论 ({len(s)}条): 均赞={s['liked_count'].mean():.1f}, 情感={s['sentiment'].mean():.3f}")

    def time_stats(self):
        self.df['comment_time'] = pd.to_datetime(self.df['time'], unit='ms')
        self.df['hour'] = self.df['comment_time'].dt.hour
        print(f"\n  【时段分布】")
        for period, (start, end) in [('凌晨(0-6)', (0,7)), ('上午(7-12)', (7,12)), ('下午(12-18)', (12,18)), ('晚上(18-24)', (18,24))]:
            cnt = len(self.df[(self.df['hour'] >= start) & (self.df['hour'] < end)])
            print(f"    {period}: {cnt} ({cnt/len(self.df)*100:.1f}%)")

    def content_stats(self):
        self.df['length'] = self.df['clean_content'].str.len()
        print(f"\n  【内容统计】")
        print(f"    平均长度: {self.df['length'].mean():.1f} 字符")

        # 高频词
        all_text = ' '.join(self.df['clean_content'].tolist())
        words = jieba.lcut(all_text)
        stop = {'的', '了', '是', '我', '在', '和', '就', '都', '而', '及', '与', '一个',
                '没有', '有', '这个', '那个', '什么', '怎么', '为', '吗', '呢', '吧', '啊',
                '呀', '哦', '嗯', '哈', '么', '啦', '嘛', '你', '他', '她', '它', '们'}
        filtered = [w for w in words if len(w) > 1 and w not in stop]
        top_words = Counter(filtered).most_common(15)
        print(f"\n  【高频词TOP15】")
        max_count = top_words[0][1] if top_words else 1
        for word, count in top_words:
            bar = '#' * int(count / max_count * 20)
            print(f"    {word:8s}: {count:3d} {bar}")


# ============================================================
# 可视化
# ============================================================
class Visualizer:
    def __init__(self, df):
        self.df = df.copy()

    def generate_all(self):
        print("\n" + "=" * 60)
        print("生成可视化图表")
        print("=" * 60)

        self.plot_sentiment()
        self.plot_engagement()
        self.plot_time()
        self.plot_content()
        self.plot_songs()
        self.plot_correlation()
        self.plot_wordcloud()

    def _save(self, fig, name):
        path = os.path.join(IMG_DIR, name)
        fig.savefig(path, dpi=DPI, bbox_inches='tight', facecolor='white')
        plt.close(fig)
        print(f"  [OK] {name}")

    def plot_sentiment(self):
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        fig.patch.set_facecolor('white')

        # 饼图
        counts = self.df['sentiment_label'].value_counts()
        colors = [COLORS['positive'], COLORS['neutral'], COLORS['negative']]
        labels_order = ['积极', '中性', '消极']
        values = [counts.get(l, 0) for l in labels_order]

        wedges, texts, autotexts = axes[0].pie(
            values, labels=labels_order, autopct='%1.1f%%',
            colors=colors, startangle=90, pctdistance=0.85,
            wedgeprops=dict(linewidth=2, edgecolor='white')
        )
        for t in texts + autotexts:
            t.set_fontproperties(font_prop)
            t.set_fontsize(12)
        axes[0].set_title('评论情感分布', fontproperties=font_prop, fontsize=16, fontweight='bold', pad=15)

        # 直方图
        n, bins, patches = axes[1].hist(self.df['sentiment'], bins=50, edgecolor='white', alpha=0.85)
        for patch, left_edge in zip(patches, bins[:-1]):
            if left_edge < 0.4:
                patch.set_facecolor(COLORS['negative'])
            elif left_edge < 0.6:
                patch.set_facecolor(COLORS['neutral'])
            else:
                patch.set_facecolor(COLORS['positive'])

        mean_val = self.df['sentiment'].mean()
        axes[1].axvline(mean_val, color='#2C3E50', linestyle='--', linewidth=2,
                       label=f'均值: {mean_val:.3f}')
        set_ax_style(axes[1], title='情感值分布', xlabel='情感值 (消极←0→积极)', ylabel='评论数')
        axes[1].legend(prop=font_prop, fontsize=11)

        fig.tight_layout()
        self._save(fig, '01_情感分析.png')

    def plot_engagement(self):
        fig, axes = plt.subplots(2, 2, figsize=(14, 11))
        fig.patch.set_facecolor('white')

        # 1. 点赞数分布
        axes[0, 0].hist(self.df['liked_count'], bins=50, color=COLORS['primary'],
                       edgecolor='white', alpha=0.85)
        axes[0, 0].set_xscale('log')
        set_ax_style(axes[0, 0], title='点赞数分布 (对数坐标)', xlabel='点赞数', ylabel='评论数')

        # 2. 热门vs最新
        types = ['热门评论', '最新评论']
        type_keys = ['hot', 'latest']
        type_colors = [COLORS['hot'], COLORS['latest']]
        x = np.arange(len(types))

        avg_likes = [self.df[self.df['type'] == k]['liked_count'].mean() for k in type_keys]
        bars = axes[0, 1].bar(x, avg_likes, color=type_colors, width=0.5, edgecolor='white', linewidth=2)
        for bar, val in zip(bars, avg_likes):
            axes[0, 1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 50,
                           f'{val:.1f}', ha='center', fontproperties=font_prop, fontsize=12, fontweight='bold')
        set_ax_style(axes[0, 1], title='平均点赞数对比', ylabel='平均点赞数')
        axes[0, 1].set_xticks(x)
        axes[0, 1].set_xticklabels(types, fontproperties=font_prop, fontsize=12)

        # 3. 长度与点赞关系
        self.df['length'] = self.df['clean_content'].str.len()
        length_bins = pd.cut(self.df['length'], bins=[0, 10, 30, 60, 100, 999],
                            labels=['极短\n(1-10)', '短\n(11-30)', '中等\n(31-60)', '长\n(61-100)', '超长\n(100+)'])
        length_likes = self.df.groupby(length_bins)['liked_count'].mean()

        bars = axes[1, 0].bar(range(len(length_likes)), length_likes.values,
                             color=COLORS['palette'][:len(length_likes)], edgecolor='white', linewidth=2)
        for bar, val in zip(bars, length_likes.values):
            axes[1, 0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 50,
                           f'{val:.0f}', ha='center', fontproperties=font_prop, fontsize=11, fontweight='bold')
        set_ax_style(axes[1, 0], title='评论长度与平均点赞', ylabel='平均点赞数')
        axes[1, 0].set_xticks(range(len(length_likes)))
        axes[1, 0].set_xticklabels(length_likes.index, fontproperties=font_prop, fontsize=10)

        # 4. 点赞分段
        bins = [0, 1, 10, 100, 1000, 10000, float('inf')]
        labels = ['0', '1-9', '10-99', '100-999', '1K-9K', '10K+']
        self.df['like_range'] = pd.cut(self.df['liked_count'], bins=bins, labels=labels, right=False)
        range_counts = self.df['like_range'].value_counts().sort_index()
        axes[1, 1].bar(range(len(range_counts)), range_counts.values,
                      color=COLORS['palette'][3], edgecolor='white', linewidth=2)
        for i, (label, count) in enumerate(range_counts.items()):
            axes[1, 1].text(i, count + 3, str(count), ha='center',
                           fontproperties=font_prop, fontsize=10, fontweight='bold')
        set_ax_style(axes[1, 1], title='点赞数分段分布', ylabel='评论数')
        axes[1, 1].set_xticks(range(len(range_counts)))
        axes[1, 1].set_xticklabels(range_counts.index, fontproperties=font_prop, fontsize=10)

        fig.tight_layout()
        self._save(fig, '02_互动分析.png')

    def plot_time(self):
        self.df['comment_time'] = pd.to_datetime(self.df['time'], unit='ms')
        self.df['hour'] = self.df['comment_time'].dt.hour

        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        fig.patch.set_facecolor('white')

        # 24小时分布
        hour_dist = self.df['hour'].value_counts().sort_index()
        all_hours = pd.Series(0, index=range(24))
        all_hours.update(hour_dist)

        bar_colors = []
        for h in range(24):
            if 0 <= h < 6:
                bar_colors.append('#2C3E50')
            elif 6 <= h < 12:
                bar_colors.append('#F39C12')
            elif 12 <= h < 18:
                bar_colors.append('#E67E22')
            else:
                bar_colors.append('#8E44AD')

        axes[0].bar(all_hours.index, all_hours.values, color=bar_colors, edgecolor='white', linewidth=1.5)
        set_ax_style(axes[0], title='24小时评论分布', xlabel='时间（小时）', ylabel='评论数')
        axes[0].set_xticks(range(24))
        axes[0].set_xticklabels([f'{h}:00' for h in range(24)], fontproperties=font_prop, fontsize=8, rotation=45)

        # 时段饼图
        periods = {'凌晨 (0-6)': len(self.df[(self.df['hour'] >= 0) & (self.df['hour'] < 6)]),
                   '上午 (6-12)': len(self.df[(self.df['hour'] >= 6) & (self.df['hour'] < 12)]),
                   '下午 (12-18)': len(self.df[(self.df['hour'] >= 12) & (self.df['hour'] < 18)]),
                   '晚上 (18-24)': len(self.df[(self.df['hour'] >= 18) & (self.df['hour'] < 24)])}
        p_colors = ['#2C3E50', '#F39C12', '#E67E22', '#8E44AD']

        wedges, texts, autotexts = axes[1].pie(
            periods.values(), labels=periods.keys(), autopct='%1.1f%%',
            colors=p_colors, startangle=90, pctdistance=0.85,
            wedgeprops=dict(linewidth=2, edgecolor='white')
        )
        for t in texts + autotexts:
            t.set_fontproperties(font_prop)
            t.set_fontsize(11)
        axes[1].set_title('评论时段分布', fontproperties=font_prop, fontsize=16, fontweight='bold', pad=15)

        fig.tight_layout()
        self._save(fig, '03_时间分析.png')

    def plot_content(self):
        self.df['length'] = self.df['clean_content'].str.len()

        fig, axes = plt.subplots(2, 2, figsize=(14, 11))
        fig.patch.set_facecolor('white')

        # 1. 评论长度分布
        axes[0, 0].hist(self.df['length'], bins=50, color=COLORS['accent'], edgecolor='white', alpha=0.85)
        axes[0, 0].axvline(self.df['length'].mean(), color=COLORS['negative'], linestyle='--',
                          linewidth=2, label=f'均值: {self.df["length"].mean():.1f}')
        set_ax_style(axes[0, 0], title='评论长度分布', xlabel='字符数', ylabel='评论数')
        axes[0, 0].legend(prop=font_prop, fontsize=10)

        # 2. 常用表情
        emoji_counts = Counter()
        for content in self.df['content']:
            emoji_counts.update(re.findall(r'\[(.*?)\]', str(content)))
        top_emojis = pd.Series(dict(emoji_counts.most_common(10)))

        if len(top_emojis) > 0:
            axes[0, 1].barh(range(len(top_emojis)), top_emojis.values,
                           color=COLORS['palette'][5], edgecolor='white', linewidth=2)
            axes[0, 1].set_yticks(range(len(top_emojis)))
            axes[0, 1].set_yticklabels([f'[{e}]' for e in top_emojis.index], fontproperties=font_prop, fontsize=11)
            for i, v in enumerate(top_emojis.values):
                axes[0, 1].text(v + 0.3, i, str(v), va='center', fontproperties=font_prop, fontsize=10)
            set_ax_style(axes[0, 1], title='最常用表情 TOP 10', xlabel='使用次数')
            axes[0, 1].invert_yaxis()

        # 3. 用户活跃度
        user_counts = self.df['user'].value_counts()
        axes[1, 0].hist(user_counts, bins=30, color=COLORS['palette'][1], edgecolor='white', alpha=0.85)
        set_ax_style(axes[1, 0], title='用户评论数分布', xlabel='评论数', ylabel='用户数')

        # 4. 情感值与长度
        axes[1, 1].scatter(self.df['length'], self.df['sentiment'],
                          alpha=0.4, c=COLORS['primary'], s=25, edgecolors='white', linewidth=0.5)
        # 趋势线
        z = np.polyfit(self.df['length'], self.df['sentiment'], 1)
        p = np.poly1d(z)
        x_line = np.linspace(0, self.df['length'].max(), 100)
        axes[1, 1].plot(x_line, p(x_line), '--', color=COLORS['negative'], linewidth=2, label='趋势线')
        set_ax_style(axes[1, 1], title='评论长度与情感关系', xlabel='评论长度', ylabel='情感值')
        axes[1, 1].legend(prop=font_prop, fontsize=10)

        fig.tight_layout()
        self._save(fig, '04_内容分析.png')

    def plot_songs(self):
        fig, axes = plt.subplots(1, 2, figsize=(16, 10))
        fig.patch.set_facecolor('white')

        # 1. 评论数最多
        song_counts = self.df.groupby('song_name').size().sort_values(ascending=True).tail(15)
        axes[0].barh(range(len(song_counts)), song_counts.values,
                    color=COLORS['primary'], edgecolor='white', linewidth=2)
        axes[0].set_yticks(range(len(song_counts)))
        axes[0].set_yticklabels(song_counts.index, fontproperties=font_prop, fontsize=10)
        for i, v in enumerate(song_counts.values):
            axes[0].text(v + 0.1, i, str(v), va='center', fontproperties=font_prop, fontsize=10)
        set_ax_style(axes[0], title='评论数最多的歌曲 TOP 15', xlabel='评论数')

        # 2. 情感值最高（至少5条评论）
        song_stats = self.df.groupby('song_name').agg(
            avg_sentiment=('sentiment', 'mean'),
            count=('sentiment', 'count')
        )
        song_stats = song_stats[song_stats['count'] >= 5]
        top_sent = song_stats.nlargest(15, 'avg_sentiment')['avg_sentiment'].sort_values(ascending=True)

        axes[1].barh(range(len(top_sent)), top_sent.values,
                    color=COLORS['positive'], edgecolor='white', linewidth=2)
        axes[1].set_yticks(range(len(top_sent)))
        axes[1].set_yticklabels(top_sent.index, fontproperties=font_prop, fontsize=10)
        for i, v in enumerate(top_sent.values):
            axes[1].text(v + 0.01, i, f'{v:.3f}', va='center', fontproperties=font_prop, fontsize=10)
        set_ax_style(axes[1], title='情感值最高的歌曲 TOP 15 (至少5条评论)', xlabel='平均情感值')
        axes[1].set_xlim(0, 1)

        fig.tight_layout()
        self._save(fig, '05_歌曲排行.png')

    def plot_correlation(self):
        self.df['length'] = self.df['clean_content'].str.len()
        self.df['is_hot'] = (self.df['type'] == 'hot').astype(int)

        cols = ['liked_count', 'sentiment', 'length', 'is_hot']
        col_labels = ['点赞数', '情感值', '评论长度', '是否热门']
        corr = self.df[cols].corr()

        fig, ax = plt.subplots(figsize=(8, 7))
        fig.patch.set_facecolor('white')

        im = ax.imshow(corr.values, cmap='RdYlBu_r', vmin=-1, vmax=1, aspect='auto')

        ax.set_xticks(range(len(col_labels)))
        ax.set_yticks(range(len(col_labels)))
        ax.set_xticklabels(col_labels, fontproperties=font_prop, fontsize=12)
        ax.set_yticklabels(col_labels, fontproperties=font_prop, fontsize=12)

        for i in range(len(col_labels)):
            for j in range(len(col_labels)):
                val = corr.values[i, j]
                color = 'white' if abs(val) > 0.5 else 'black'
                ax.text(j, i, f'{val:.3f}', ha='center', va='center',
                       fontsize=13, fontweight='bold', color=color)

        ax.set_title('特征相关性矩阵', fontproperties=font_prop, fontsize=16, fontweight='bold', pad=15)
        fig.colorbar(im, ax=ax, shrink=0.8)

        fig.tight_layout()
        self._save(fig, '06_相关性矩阵.png')

    def plot_wordcloud(self):
        from wordcloud import WordCloud

        all_text = ' '.join(self.df['clean_content'].tolist())
        words = jieba.lcut(all_text)
        stop = {'的', '了', '是', '我', '在', '和', '就', '都', '而', '及', '与', '一个',
                '没有', '有', '这个', '那个', '什么', '怎么', '为', '吗', '呢', '吧', '啊',
                '呀', '哦', '嗯', '哈', '么', '啦', '嘛', '你', '他', '她', '它', '们',
                '自己', '这', '那', '被', '把', '让', '给', '从', '向', '到', '去', '来',
                '能', '会', '可以', '可能', '应该', '需要', '想', '要', '得', '地',
                '但是', '但', '然而', '虽然', '因为', '所以', '如果', '即使', '也'}
        filtered = [w for w in words if len(w) > 1 and w not in stop]
        word_counts = dict(Counter(filtered))

        wc = WordCloud(
            font_path=FONT_PATH,
            width=1600, height=900,
            background_color='white',
            max_words=200,
            max_font_size=150,
            colormap='Set2',
            random_state=42
        )
        wc.generate_from_frequencies(word_counts)

        fig, ax = plt.subplots(figsize=(16, 9))
        fig.patch.set_facecolor('white')
        ax.imshow(wc, interpolation='bilinear')
        ax.axis('off')
        ax.set_title('网易云音乐评论词云', fontproperties=font_prop, fontsize=20, fontweight='bold', pad=20)

        fig.tight_layout()
        self._save(fig, '07_词云.png')


# ============================================================
# 主流程
# ============================================================
def main():
    print("\n" + "=" * 60)
    print("  网易云音乐评论数据清洗与高级分析 v2")
    print("=" * 60)

    # 1. 加载数据
    csv_path = os.path.join(PROJECT_DIR, 'netease_comments_analyzed.csv')
    if not os.path.exists(csv_path):
        # 尝试桌面
        csv_path = os.path.join(os.path.expanduser('~'), 'Desktop', 'netease_comments_analyzed.csv')
    if not os.path.exists(csv_path):
        print(f"  [ERROR] 找不到数据文件!")
        return

    print(f"\n  加载数据: {csv_path}")
    df = pd.read_csv(csv_path, encoding='utf-8-sig')
    print(f"  数据量: {len(df)} 条")

    # 2. 清洗
    cleaner = CommentCleaner(df)
    df_clean = cleaner.clean_all()

    # 3. 保存清洗后数据
    out_csv = os.path.join(DATA_DIR, '评论数据_清洗后.csv')
    df_clean.to_csv(out_csv, index=False, encoding='utf-8-sig')
    print(f"\n  [OK] 清洗数据已保存: {out_csv}")

    # 4. 分析
    analyzer = Analyzer(df_clean)
    df_result = analyzer.analyze()

    # 5. 可视化
    visualizer = Visualizer(df_result)
    visualizer.generate_all()

    # 6. 保存分析数据
    out_csv2 = os.path.join(DATA_DIR, '评论数据_完整分析.csv')
    df_result.to_csv(out_csv2, index=False, encoding='utf-8-sig')

    print("\n" + "=" * 60)
    print("  全部完成!")
    print(f"  数据文件: {DATA_DIR}")
    print(f"  图片文件: {IMG_DIR}")
    print("=" * 60)


if __name__ == '__main__':
    main()
