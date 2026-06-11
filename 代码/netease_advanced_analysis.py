#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网易云音乐评论数据清洗与高级分析
"""

import pandas as pd
import numpy as np
import jieba
from collections import Counter
import matplotlib.pyplot as plt
import seaborn as sns
import re
from snownlp import SnowNLP
from datetime import datetime
import sys

sys.stdout.reconfigure(encoding='utf-8')

# 设置绘图样式
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'STHeiti', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")
sns.set_palette("husl")


class CommentCleaner:
    """评论数据清洗器"""

    def __init__(self, df):
        self.df = df.copy()
        self.clean_log = []

    def log(self, msg):
        """记录清洗日志"""
        self.clean_log.append(msg)
        print(f"  ✓ {msg}")

    def clean_all(self):
        """执行所有清洗步骤"""
        print("\n" + "=" * 70)
        print("数据清洗流程")
        print("=" * 70)
        print(f"\n原始数据: {len(self.df)} 条评论")

        self.remove_exact_duplicates()
        self.remove_spam_users()
        self.remove_meaningless_comments()
        self.remove_suspicious_patterns()
        self.clean_text_content()

        print(f"\n清洗后数据: {len(self.df)} 条评论")
        print(f"删除了: {len(self.clean_log)} 类问题数据")

        return self.df

    def remove_exact_duplicates(self):
        """移除完全重复的评论"""
        before = len(self.df)
        self.df = self.df.drop_duplicates(subset=['user', 'content'], keep='first')
        removed = before - len(self.df)
        if removed > 0:
            self.log(f"移除完全重复评论: {removed} 条")

    def remove_spam_users(self):
        """移除刷屏用户的评论"""
        user_counts = self.df['user'].value_counts()
        spam_users = user_counts[user_counts > 10].index  # 评论数超过10的用户

        if len(spam_users) > 0:
            before = len(self.df)
            self.df = self.df[~self.df['user'].isin(spam_users)]
            removed = before - len(self.df)
            self.log(f"移除刷屏用户评论: {removed} 条 (涉及 {len(spam_users)} 个用户)")

            # 显示刷屏用户
            for user in spam_users:
                count = user_counts[user]
                print(f"    - {user}: {count} 条评论")

    def remove_meaningless_comments(self):
        """移除无意义评论"""
        before = len(self.df)

        # 1. 太短的评论（少于3个字符）
        self.df['length'] = self.df['clean_content'].str.len()
        mask_short = self.df['length'] < 3

        # 2. 纯数字评论
        mask_numbers = self.df['clean_content'].str.match(r'^\d+$')

        # 3. 纯表情评论（只有表情符号）
        mask_emoji_only = self.df['content'].str.match(r'^\[(.*?)\](\[(.*?)\])*$')

        # 4. 重复字符评论（如"啊啊啊啊"、"好好好好"）
        def is_repetitive(text):
            if len(text) < 4:
                return False
            unique_chars = len(set(text))
            return unique_chars <= 2 and len(text) >= 4

        mask_repetitive = self.df['clean_content'].apply(is_repetitive)

        # 合并所有条件
        mask_remove = mask_short | mask_numbers | mask_emoji_only | mask_repetitive

        removed = mask_remove.sum()
        if removed > 0:
            self.df = self.df[~mask_remove]
            self.log(f"移除无意义评论: {removed} 条")
            print(f"    - 太短(<3字): {mask_short.sum()} 条")
            print(f"    - 纯数字: {mask_numbers.sum()} 条")
            print(f"    - 纯表情: {mask_emoji_only.sum()} 条")
            print(f"    - 重复字符: {mask_repetitive.sum()} 条")

    def remove_suspicious_patterns(self):
        """移除可疑模式评论"""
        before = len(self.df)

        # 1. 广告/营销内容
        ad_keywords = ['加微信', '加QQ', '兼职', '赚钱', '推广', '代购', '售卖']
        mask_ads = self.df['content'].apply(
            lambda x: any(kw in str(x) for kw in ad_keywords)
        )

        # 2. 求关注/求互粉
        follow_keywords = ['互粉', '关注', '回粉', '求粉']
        mask_follow = self.df['content'].apply(
            lambda x: any(kw in str(x) for kw in follow_keywords)
        )

        # 3. 复制粘贴的长评论（可能是水军）
        mask_copy_paste = (self.df['length'] > 100) & (self.df['liked_count'] < 5)

        mask_remove = mask_ads | mask_follow | mask_copy_paste

        removed = mask_remove.sum()
        if removed > 0:
            self.df = self.df[~mask_remove]
            self.log(f"移除可疑评论: {removed} 条")
            print(f"    - 广告营销: {mask_ads.sum()} 条")
            print(f"    - 求关注: {mask_follow.sum()} 条")
            print(f"    - 可疑长评论: {mask_copy_paste.sum()} 条")

    def clean_text_content(self):
        """清理文本内容"""
        # 移除多余空格
        self.df['clean_content'] = self.df['clean_content'].str.strip()
        self.df['clean_content'] = self.df['clean_content'].str.replace(r'\s+', ' ', regex=True)

        # 移除HTML标签
        self.df['clean_content'] = self.df['clean_content'].str.replace(r'<.*?>', '', regex=True)

        self.log("文本内容已清理")


class AdvancedAnalyzer:
    """高级数据分析器"""

    def __init__(self, df):
        self.df = df.copy()

    def analyze_all(self):
        """执行所有分析"""
        print("\n" + "=" * 70)
        print("深度数据分析")
        print("=" * 70)

        self.basic_statistics()
        self.sentiment_analysis()
        self.engagement_analysis()
        self.time_analysis()
        self.content_analysis()

    def basic_statistics(self):
        """基础统计"""
        print("\n【基础统计】")
        print(f"  总评论数: {len(self.df)}")
        print(f"  独立用户数: {self.df['user'].nunique()}")
        print(f"  涉及歌曲数: {self.df['song_name'].nunique()}")
        print(f"  平均每首歌评论: {len(self.df) / self.df['song_name'].nunique():.1f} 条")

    def sentiment_analysis(self):
        """情感分析"""
        print("\n【情感分析】")

        # 情感分布
        sentiment_counts = self.df['sentiment_label'].value_counts()
        total = len(self.df)

        print("  情感分布:")
        for label, count in sentiment_counts.items():
            pct = count / total * 100
            bar = '█' * int(pct / 2)
            print(f"    {label}: {count:3d} ({pct:5.1f}%) {bar}")

        # 情感值统计
        print(f"\n  平均情感值: {self.df['sentiment'].mean():.3f}")
        print(f"  中位数: {self.df['sentiment'].median():.3f}")
        print(f"  标准差: {self.df['sentiment'].std():.3f}")

    def engagement_analysis(self):
        """互动分析"""
        print("\n【互动分析】")

        # 点赞数分布
        likes = self.df['liked_count']
        print("  点赞数统计:")
        print(f"    平均: {likes.mean():.1f}")
        print(f"    中位数: {likes.median():.1f}")
        print(f"    最大值: {likes.max()}")
        print(f"    最小值: {likes.min()}")

        # 点赞分段
        bins = [0, 1, 10, 100, 1000, 10000, float('inf')]
        labels = ['0', '1-9', '10-99', '100-999', '1K-9K', '10K+']
        self.df['like_range'] = pd.cut(likes, bins=bins, labels=labels, right=False)

        print("\n  点赞数分布:")
        for label, count in self.df['like_range'].value_counts().sort_index().items():
            pct = count / len(self.df) * 100
            print(f"    {label:>8}: {count:3d} ({pct:5.1f}%)")

    def time_analysis(self):
        """时间分析"""
        print("\n【时间分析】")

        # 转换时间戳
        self.df['comment_time'] = pd.to_datetime(self.df['time'], unit='ms')
        self.df['hour'] = self.df['comment_time'].dt.hour
        self.df['weekday'] = self.df['comment_time'].dt.day_name()

        # 评论时段分布
        print("  评论时段分布 (24小时):")
        hour_dist = self.df['hour'].value_counts().sort_index()

        # 分组显示
        time_groups = {
            '凌晨(0-6)': hour_dist[0:7].sum(),
            '上午(7-11)': hour_dist[7:12].sum(),
            '下午(12-17)': hour_dist[12:18].sum(),
            '晚上(18-23)': hour_dist[18:24].sum()
        }

        for period, count in time_groups.items():
            pct = count / len(self.df) * 100
            print(f"    {period}: {count:3d} ({pct:5.1f}%)")

    def content_analysis(self):
        """内容分析"""
        print("\n【内容分析】")

        # 评论长度
        self.df['length'] = self.df['clean_content'].str.len()
        avg_length = self.df['length'].mean()
        print(f"  平均评论长度: {avg_length:.1f} 字符")

        # 长度分布
        bins = [(0, 10, '极短'), (10, 30, '短'), (30, 60, '中等'), (60, 100, '长'), (100, float('inf'), '超长')]
        print("\n  长度分布:")
        for min_len, max_len, label in bins:
            if max_len == float('inf'):
                count = len(self.df[self.df['length'] > min_len])
            else:
                count = len(self.df[(self.df['length'] > min_len) & (self.df['length'] <= max_len)])
            pct = count / len(self.df) * 100
            print(f"    {label:>6}: {count:3d} ({pct:5.1f}%)")

        # 高频词
        print("\n  高频词 TOP 15:")
        all_text = ' '.join(self.df['clean_content'].tolist())
        words = jieba.lcut(all_text)

        # 停用词
        stop_words = {'的', '了', '是', '我', '在', '和', '就', '都', '而', '及', '与',
                      '一个', '没有', '有', '这个', '那个', '什么', '怎么', '为', '吗',
                      '呢', '吧', '啊', '呀', '哦', '嗯', '哈', '么', '啦', '嘛'}

        filtered = [w for w in words if len(w) > 1 and w not in stop_words]
        word_counts = Counter(filtered)

        for word, count in word_counts.most_common(15):
            print(f"    {word}: {count} 次")


class BeautifulVisualizer:
    """美观可视化器"""

    def __init__(self, df):
        self.df = df.copy()
        self.colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8',
                       '#F7DC6F', '#BB8FCE', '#85C1E2', '#F8B739', '#52BE80']

    def create_all_visualizations(self):
        """创建所有可视化"""
        print("\n" + "=" * 70)
        print("生成可视化图表")
        print("=" * 70)

        self.plot_sentiment_pie()
        self.plot_engagement_distribution()
        self.plot_time_heatmap()
        self.plot_content_analysis()
        self.plot_song_rankings()
        self.plot_correlation_matrix()

        print("\n  ✓ 所有图表已保存")

    def plot_sentiment_pie(self):
        """情感分布饼图"""
        fig, axes = plt.subplots(1, 2, figsize=(15, 6))

        # 饼图
        sentiment_counts = self.df['sentiment_label'].value_counts()
        colors = ['#FF6B6B', '#95E1D3', '#FEC89A']

        axes[0].pie(sentiment_counts.values, labels=sentiment_counts.index,
                    autopct='%1.1f%%', colors=colors, startangle=90,
                    textprops={'fontsize': 12, 'weight': 'bold'})
        axes[0].set_title('评论情感分布', fontsize=16, weight='bold', pad=20)

        # 情感值分布直方图
        axes[1].hist(self.df['sentiment'], bins=50, color='#4ECDC4',
                     edgecolor='white', alpha=0.8)
        axes[1].axvline(self.df['sentiment'].mean(), color='#FF6B6B',
                        linestyle='--', linewidth=2, label=f'平均值: {self.df["sentiment"].mean():.3f}')
        axes[1].set_xlabel('情感值', fontsize=12)
        axes[1].set_ylabel('评论数', fontsize=12)
        axes[1].set_title('情感值分布', fontsize=16, weight='bold')
        axes[1].legend(fontsize=10)

        plt.tight_layout()
        plt.savefig('vis_01_sentiment.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ 情感分析图已保存: vis_01_sentiment.png")

    def plot_engagement_distribution(self):
        """互动分布图"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))

        # 1. 点赞数分布（对数坐标）
        axes[0, 0].hist(self.df['liked_count'], bins=50, color=self.colors[0],
                        edgecolor='white', alpha=0.8)
        axes[0, 0].set_xscale('log')
        axes[0, 0].set_xlabel('点赞数（对数坐标）', fontsize=11)
        axes[0, 0].set_ylabel('评论数', fontsize=11)
        axes[0, 0].set_title('点赞数分布', fontsize=14, weight='bold')
        axes[0, 0].grid(True, alpha=0.3)

        # 2. 评论类型对比
        type_stats = self.df.groupby('type').agg({
            'liked_count': ['mean', 'sum', 'count']
        })
        types = type_stats.index
        x = np.arange(len(types))
        width = 0.35

        axes[0, 1].bar(x - width/2, type_stats['liked_count']['mean'], width,
                       label='平均点赞', color=self.colors[1])
        axes[0, 1].set_xlabel('评论类型', fontsize=11)
        axes[0, 1].set_ylabel('平均点赞数', fontsize=11)
        axes[0, 1].set_title('热门 vs 最新评论', fontsize=14, weight='bold')
        axes[0, 1].set_xticks(x)
        axes[0, 1].set_xticklabels(['热门评论', '最新评论'])
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3, axis='y')

        # 3. 点赞数箱线图
        axes[1, 0].boxplot([self.df[self.df['type'] == 'hot']['liked_count'],
                           self.df[self.df['type'] == 'latest']['liked_count']],
                          labels=['热门评论', '最新评论'],
                          patch_artist=True,
                          boxprops=dict(facecolor=self.colors[2], alpha=0.7))
        axes[1, 0].set_ylabel('点赞数', fontsize=11)
        axes[1, 0].set_title('点赞数分布对比', fontsize=14, weight='bold')
        axes[1, 0].set_yscale('log')
        axes[1, 0].grid(True, alpha=0.3)

        # 4. 评论长度与点赞关系
        self.df['length'] = self.df['clean_content'].str.len()
        length_bins = pd.cut(self.df['length'], bins=[0, 10, 30, 60, 100, float('inf')],
                            labels=['极短', '短', '中等', '长', '超长'])
        length_likes = self.df.groupby(length_bins)['liked_count'].mean()

        axes[1, 1].bar(length_likes.index, length_likes.values,
                       color=self.colors[3], edgecolor='white')
        axes[1, 1].set_xlabel('评论长度', fontsize=11)
        axes[1, 1].set_ylabel('平均点赞数', fontsize=11)
        axes[1, 1].set_title('评论长度与互动关系', fontsize=14, weight='bold')
        axes[1, 1].grid(True, alpha=0.3, axis='y')

        plt.tight_layout()
        plt.savefig('vis_02_engagement.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ 互动分析图已保存: vis_02_engagement.png")

    def plot_time_heatmap(self):
        """时间热力图"""
        self.df['comment_time'] = pd.to_datetime(self.df['time'], unit='ms')
        self.df['hour'] = self.df['comment_time'].dt.hour
        self.df['weekday'] = self.df['comment_time'].dt.dayofweek

        # 创建热力图数据
        heatmap_data = self.df.groupby(['weekday', 'hour']).size().unstack(fill_value=0)

        fig, axes = plt.subplots(1, 2, figsize=(18, 6))

        # 热力图
        sns.heatmap(heatmap_data, cmap='YlOrRd', ax=axes[0],
                   cbar_kws={'label': '评论数'})
        axes[0].set_xlabel('小时', fontsize=11)
        axes[0].set_ylabel('星期', fontsize=11)
        axes[0].set_title('评论时间热力图', fontsize=14, weight='bold')
        axes[0].set_yticklabels(['周一', '周二', '周三', '周四', '周五', '周六', '周日'])

        # 时段分布
        hour_dist = self.df['hour'].value_counts().sort_index()
        axes[1].bar(hour_dist.index, hour_dist.values, color=self.colors[4])
        axes[1].set_xlabel('小时', fontsize=11)
        axes[1].set_ylabel('评论数', fontsize=11)
        axes[1].set_title('24小时评论分布', fontsize=14, weight='bold')
        axes[1].grid(True, alpha=0.3, axis='y')

        plt.tight_layout()
        plt.savefig('vis_03_time.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ 时间分析图已保存: vis_03_time.png")

    def plot_content_analysis(self):
        """内容分析图"""
        self.df['length'] = self.df['clean_content'].str.len()

        fig, axes = plt.subplots(2, 2, figsize=(15, 12))

        # 1. 评论长度分布
        axes[0, 0].hist(self.df['length'], bins=50, color=self.colors[5],
                        edgecolor='white', alpha=0.8)
        axes[0, 0].set_xlabel('评论长度（字符）', fontsize=11)
        axes[0, 0].set_ylabel('评论数', fontsize=11)
        axes[0, 0].set_title('评论长度分布', fontsize=14, weight='bold')
        axes[0, 0].grid(True, alpha=0.3)

        # 2. 情感值与长度关系
        axes[0, 1].scatter(self.df['length'], self.df['sentiment'],
                          alpha=0.5, c=self.colors[6], s=30)
        axes[0, 1].set_xlabel('评论长度', fontsize=11)
        axes[0, 1].set_ylabel('情感值', fontsize=11)
        axes[0, 1].set_title('评论长度与情感关系', fontsize=14, weight='bold')
        axes[0, 1].grid(True, alpha=0.3)

        # 3. 表情使用情况
        emoji_pattern = r'\[(.*?)\]'
        emoji_counts = Counter()
        for content in self.df['content']:
            emojis = re.findall(emoji_pattern, str(content))
            emoji_counts.update(emojis)

        top_emojis = pd.Series(dict(emoji_counts.most_common(10)))
        axes[1, 0].barh(top_emojis.index, top_emojis.values, color=self.colors[7])
        axes[1, 0].set_xlabel('使用次数', fontsize=11)
        axes[1, 0].set_title('最常用表情 TOP 10', fontsize=14, weight='bold')
        axes[1, 0].invert_yaxis()
        axes[1, 0].grid(True, alpha=0.3, axis='x')

        # 4. 用户活跃度分布
        user_counts = self.df['user'].value_counts()
        axes[1, 1].hist(user_counts, bins=30, color=self.colors[8],
                        edgecolor='white', alpha=0.8)
        axes[1, 1].set_xlabel('评论数', fontsize=11)
        axes[1, 1].set_ylabel('用户数', fontsize=11)
        axes[1, 1].set_title('用户活跃度分布', fontsize=14, weight='bold')
        axes[1, 1].grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig('vis_04_content.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ 内容分析图已保存: vis_04_content.png")

    def plot_song_rankings(self):
        """歌曲排行榜"""
        fig, axes = plt.subplots(1, 2, figsize=(16, 8))

        # 1. 评论数最多的歌曲
        song_comments = self.df.groupby('song_name').size().sort_values(ascending=True).tail(15)
        axes[0].barh(song_comments.index, song_comments.values, color=self.colors[9])
        axes[0].set_xlabel('评论数', fontsize=11)
        axes[0].set_title('评论数最多的歌曲 TOP 15', fontsize=14, weight='bold')
        axes[0].grid(True, alpha=0.3, axis='x')

        # 2. 平均情感值最高的歌曲
        song_sentiment = self.df.groupby('song_name')['sentiment'].mean()
        song_sentiment = song_sentiment[self.df['song_name'].value_counts() >= 5]  # 至少5条评论
        top_sentiment = song_sentiment.sort_values(ascending=True).tail(15)

        axes[1].barh(top_sentiment.index, top_sentiment.values, color=self.colors[0])
        axes[1].set_xlabel('平均情感值', fontsize=11)
        axes[1].set_title('情感值最高的歌曲 TOP 15', fontsize=14, weight='bold')
        axes[1].grid(True, alpha=0.3, axis='x')

        plt.tight_layout()
        plt.savefig('vis_05_songs.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ 歌曲排行图已保存: vis_05_songs.png")

    def plot_correlation_matrix(self):
        """相关性矩阵"""
        self.df['length'] = self.df['clean_content'].str.len()
        self.df['is_hot'] = (self.df['type'] == 'hot').astype(int)

        # 计算相关性
        corr_cols = ['liked_count', 'sentiment', 'length', 'is_hot']
        corr_matrix = self.df[corr_cols].corr()

        fig, ax = plt.subplots(figsize=(10, 8))
        sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0,
                   square=True, fmt='.3f', cbar_kws={'shrink': 0.8}, ax=ax)
        ax.set_title('特征相关性矩阵', fontsize=16, weight='bold', pad=20)

        plt.tight_layout()
        plt.savefig('vis_06_correlation.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ 相关性矩阵图已保存: vis_06_correlation.png")


def main():
    """主函数"""
    print("\n" + "=" * 70)
    print("网易云音乐评论数据清洗与高级分析")
    print("=" * 70)

    # 1. 加载数据
    print("\n加载数据...")
    df = pd.read_csv('netease_comments_analyzed.csv', encoding='utf-8-sig')

    # 2. 数据清洗
    cleaner = CommentCleaner(df)
    df_clean = cleaner.clean_all()

    # 3. 保存清洗后的数据
    df_clean.to_csv('netease_comments_final.csv', index=False, encoding='utf-8-sig')
    print(f"\n✓ 清洗后的数据已保存: netease_comments_final.csv")

    # 4. 数据分析
    analyzer = AdvancedAnalyzer(df_clean)
    analyzer.analyze_all()

    # 5. 可视化
    visualizer = BeautifulVisualizer(df_clean)
    visualizer.create_all_visualizations()

    print("\n" + "=" * 70)
    print("分析完成！")
    print("=" * 70)


if __name__ == '__main__':
    main()
