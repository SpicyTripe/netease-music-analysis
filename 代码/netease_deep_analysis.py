#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网易云音乐评论深度分析（去重版）
"""

import pandas as pd
import jieba
from collections import Counter
import matplotlib.pyplot as plt
import re
from snownlp import SnowNLP
import sys

sys.stdout.reconfigure(encoding='utf-8')
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


def load_and_clean_data():
    """加载并清洗数据"""
    print("=" * 70)
    print("数据清洗与去重")
    print("=" * 70)

    df = pd.read_csv('netease_comments_analyzed.csv', encoding='utf-8-sig')
    print(f"\n原始数据: {len(df)} 条评论")

    # 检测重复评论
    duplicate_groups = df.groupby(['user', 'content']).size().reset_index(name='count')
    duplicates = duplicate_groups[duplicate_groups['count'] > 1]

    print(f"\n发现 {len(duplicates)} 组重复评论:")
    for idx, row in duplicates.iterrows():
        if row['count'] > 5:
            print(f"  用户: {row['user']}")
            print(f"  重复次数: {row['count']}")
            print(f"  内容: {row['content'][:50]}...")
            print()

    # 去除重复评论（保留每组的第一条）
    df_clean = df.drop_duplicates(subset=['user', 'content'], keep='first')
    print(f"\n去重后: {len(df_clean)} 条评论")
    print(f"删除了: {len(df) - len(df_clean)} 条重复评论")

    return df, df_clean


def analyze_spam_users(df):
    """分析刷屏用户"""
    print("\n" + "=" * 70)
    print("刷屏用户分析")
    print("=" * 70)

    # 统计每个用户的评论数
    user_counts = df.groupby('user').size().sort_values(ascending=False)

    print("\n评论数TOP 10用户:")
    for user, count in user_counts.head(10).items():
        print(f"  {user}: {count} 条评论")

    # 找出刷屏用户（评论数>5的用户）
    spam_users = user_counts[user_counts > 5]
    print(f"\n疑似刷屏用户（评论数>5）: {len(spam_users)} 个")

    return user_counts


def deep_sentiment_analysis(df_clean):
    """深度情感分析"""
    print("\n" + "=" * 70)
    print("深度情感分析（去重后）")
    print("=" * 70)

    # 情感分布
    sentiment_dist = df_clean['sentiment_label'].value_counts()
    print("\n情感分布:")
    for label, count in sentiment_dist.items():
        percentage = count / len(df_clean) * 100
        print(f"  {label}: {count} 条 ({percentage:.1f}%)")

    print(f"\n平均情感值: {df_clean['sentiment'].mean():.3f}")

    # 按歌曲统计平均情感
    print("\n情感值最高的歌曲 TOP 5:")
    song_sentiment = df_clean.groupby('song_name')['sentiment'].agg(['mean', 'count'])
    song_sentiment = song_sentiment[song_sentiment['count'] >= 3]  # 至少有3条评论
    top_positive = song_sentiment.nlargest(5, 'mean')
    for song, row in top_positive.iterrows():
        print(f"  {song}: {row['mean']:.3f} ({row['count']}条评论)")

    print("\n情感值最低的歌曲 TOP 5:")
    top_negative = song_sentiment.nsmallest(5, 'mean')
    for song, row in top_negative.iterrows():
        print(f"  {song}: {row['mean']:.3f} ({row['count']}条评论)")


def analyze_comment_types(df_clean):
    """评论类型分析"""
    print("\n" + "=" * 70)
    print("评论类型分析")
    print("=" * 70)

    # 定义评论类型关键词
    type_keywords = {
        '情感表达': ['喜欢', '爱', '感动', '哭', '泪', '心情', '回忆', '想念', '思念'],
        '音乐评价': ['好听', '神曲', '旋律', '歌词', '唱', '声音', '音乐', '节奏', '编曲'],
        '生活分享': ['今天', '昨天', '上班', '下班', '学校', '在家', '睡觉', '吃饭'],
        '社交互动': ['你们', '大家', '有人', '一起', '朋友', '男盆友', '女盆友'],
        '歌词引用': ['歌词', '唱到', '那句', '这句'],
        '打卡标记': ['打卡', '标记', '来过', '第一', '前排']
    }

    # 分类评论
    type_counts = Counter()
    type_examples = {}

    for idx, row in df_clean.iterrows():
        content = row['content']
        classified = False

        for type_name, keywords in type_keywords.items():
            if any(kw in content for kw in keywords):
                type_counts[type_name] += 1
                if type_name not in type_examples:
                    type_examples[type_name] = content[:80]
                classified = True
                break

        if not classified:
            type_counts['其他'] += 1

    print("\n评论类型分布:")
    for type_name, count in type_counts.most_common():
        percentage = count / len(df_clean) * 100
        print(f"  {type_name}: {count} 条 ({percentage:.1f}%)")
        if type_name in type_examples:
            print(f"    示例: {type_examples[type_name]}...")


def analyze_hot_vs_latest(df_clean):
    """热门评论vs最新评论对比"""
    print("\n" + "=" * 70)
    print("热门评论 vs 最新评论 对比分析")
    print("=" * 70)

    hot = df_clean[df_clean['type'] == 'hot']
    latest = df_clean[df_clean['type'] == 'latest']

    print(f"\n样本数: 热门评论 {len(hot)} 条, 最新评论 {len(latest)} 条")

    # 对比维度
    metrics = {
        '平均点赞数': ('liked_count', 'mean'),
        '平均评论长度': ('clean_content', lambda x: x.str.len().mean()),
        '平均情感值': ('sentiment', 'mean'),
        '中位点赞数': ('liked_count', 'median'),
        '最大点赞数': ('liked_count', 'max')
    }

    print("\n指标对比:")
    print(f"{'指标':<20} {'热门评论':<15} {'最新评论':<15}")
    print("-" * 50)

    for metric_name, (col, func) in metrics.items():
        if callable(func):
            hot_val = func(hot[col])
            latest_val = func(latest[col])
        else:
            hot_val = hot[col].agg(func)
            latest_val = latest[col].agg(func)

        print(f"{metric_name:<20} {hot_val:<15.2f} {latest_val:<15.2f}")


def analyze_emoji_usage(df_clean):
    """表情符号使用分析"""
    print("\n" + "=" * 70)
    print("表情符号使用分析")
    print("=" * 70)

    # 提取表情
    emoji_pattern = r'\[(.*?)\]'
    emoji_counts = Counter()

    for content in df_clean['content']:
        emojis = re.findall(emoji_pattern, str(content))
        emoji_counts.update(emojis)

    print("\n最常用表情 TOP 15:")
    for emoji, count in emoji_counts.most_common(15):
        print(f"  [{emoji}]: {count} 次")

    # 统计使用表情的评论比例
    has_emoji = df_clean['content'].str.contains(r'\[.*?\]', regex=True).sum()
    print(f"\n使用表情的评论: {has_emoji} 条 ({has_emoji/len(df_clean)*100:.1f}%)")


def analyze_comment_length(df_clean):
    """评论长度分析"""
    print("\n" + "=" * 70)
    print("评论长度分析")
    print("=" * 70)

    df_clean['length'] = df_clean['clean_content'].str.len()

    # 长度分布
    bins = [(0, 5, '极短(1-5字)'), (5, 20, '短(6-20字)'), (20, 50, '中等(21-50字)'),
            (50, 100, '长(51-100字)'), (100, float('inf'), '超长(100+字)')]

    print("\n评论长度分布:")
    for min_len, max_len, label in bins:
        if max_len == float('inf'):
            count = len(df_clean[df_clean['length'] > min_len])
        else:
            count = len(df_clean[(df_clean['length'] > min_len) & (df_clean['length'] <= max_len)])
        percentage = count / len(df_clean) * 100
        print(f"  {label}: {count} 条 ({percentage:.1f}%)")

    # 长度与点赞数的关系
    print("\n评论长度与点赞数关系:")
    length_groups = pd.cut(df_clean['length'], bins=[0, 10, 30, 50, 100, float('inf')],
                           labels=['极短', '短', '中等', '长', '超长'])
    length_likes = df_clean.groupby(length_groups)['liked_count'].mean()
    for length, likes in length_likes.items():
        print(f"  {length}评论: 平均 {likes:.1f} 个赞")


def main():
    print("\n" + "=" * 70)
    print("网易云音乐评论深度分析")
    print("=" * 70)

    # 加载数据
    df_original, df_clean = load_and_clean_data()

    # 分析刷屏用户
    user_counts = analyze_spam_users(df_original)

    # 深度情感分析
    deep_sentiment_analysis(df_clean)

    # 评论类型分析
    analyze_comment_types(df_clean)

    # 热门vs最新对比
    analyze_hot_vs_latest(df_clean)

    # 表情使用分析
    analyze_emoji_usage(df_clean)

    # 评论长度分析
    analyze_comment_length(df_clean)

    # 保存清洗后的数据
    df_clean.to_csv('netease_comments_clean.csv', index=False, encoding='utf-8-sig')
    print("\n" + "=" * 70)
    print("清洗后的数据已保存到: netease_comments_clean.csv")
    print("=" * 70)


if __name__ == '__main__':
    main()
