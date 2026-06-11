#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网易云音乐评论数据分析脚本
"""

import pandas as pd
import jieba
import jieba.analyse
from collections import Counter
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import re
from snownlp import SnowNLP
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']  # 支持中文显示
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题


def load_data():
    """加载数据"""
    print("=" * 60)
    print("加载数据...")
    print("=" * 60)

    # 加载歌曲信息
    songs_df = pd.read_csv('netease_all_rankings.csv', encoding='utf-8-sig')
    print(f"歌曲数据: {len(songs_df)} 首")

    # 加载评论数据
    comments_df = pd.read_csv('netease_comments.csv', encoding='utf-8-sig')
    print(f"评论数据: {len(comments_df)} 条")

    return songs_df, comments_df


def basic_stats(songs_df, comments_df):
    """基础统计分析"""
    print("\n" + "=" * 60)
    print("基础统计")
    print("=" * 60)

    print("\n【歌曲榜单分布】")
    print(songs_df['playlist'].value_counts())

    print("\n【评论类型分布】")
    print(comments_df['type'].value_counts())

    print("\n【点赞数统计】")
    print(f"平均点赞数: {comments_df['liked_count'].mean():.2f}")
    print(f"最高点赞数: {comments_df['liked_count'].max()}")
    print(f"最低点赞数: {comments_df['liked_count'].min()}")
    print(f"中位数: {comments_df['liked_count'].median()}")

    print("\n【评论数最多的歌曲 TOP 10】")
    song_comment_counts = comments_df.groupby('song_name').size().sort_values(ascending=False).head(10)
    for song, count in song_comment_counts.items():
        print(f"  {song}: {count} 条评论")


def clean_text(text):
    """清洗文本"""
    if not isinstance(text, str):
        return ""
    # 移除表情符号标记
    text = re.sub(r'\[.*?\]', '', text)
    # 移除特殊字符
    text = re.sub(r'[^\w\s一-鿿]', '', text)
    return text.strip()


def sentiment_analysis(comments_df):
    """情感分析"""
    print("\n" + "=" * 60)
    print("情感分析")
    print("=" * 60)

    # 清洗评论内容
    comments_df['clean_content'] = comments_df['content'].apply(clean_text)

    # 去除空评论
    comments_df = comments_df[comments_df['clean_content'].str.len() > 0]

    print(f"\n有效评论数: {len(comments_df)}")

    # 情感分析
    sentiments = []
    for content in comments_df['clean_content']:
        try:
            s = SnowNLP(content)
            sentiments.append(s.sentiments)  # 情感值 0-1，越接近1越积极
        except:
            sentiments.append(0.5)  # 默认中性

    comments_df['sentiment'] = sentiments

    # 情感分类
    def classify_sentiment(score):
        if score > 0.6:
            return '积极'
        elif score < 0.4:
            return '消极'
        else:
            return '中性'

    comments_df['sentiment_label'] = comments_df['sentiment'].apply(classify_sentiment)

    print("\n【情感分布】")
    sentiment_dist = comments_df['sentiment_label'].value_counts()
    for label, count in sentiment_dist.items():
        percentage = count / len(comments_df) * 100
        print(f"  {label}: {count} 条 ({percentage:.1f}%)")

    print(f"\n平均情感值: {comments_df['sentiment'].mean():.3f}")
    print("(0=消极, 0.5=中性, 1=积极)")

    # 情感值最高的评论
    print("\n【最积极的评论 TOP 5】")
    top_positive = comments_df.nlargest(5, 'sentiment')[['song_name', 'content', 'sentiment']]
    for idx, row in top_positive.iterrows():
        print(f"  [{row['song_name']}] {row['content'][:50]}...")
        print(f"    情感值: {row['sentiment']:.3f}")

    # 情感值最低的评论
    print("\n【最消极的评论 TOP 5】")
    top_negative = comments_df.nsmallest(5, 'sentiment')[['song_name', 'content', 'sentiment']]
    for idx, row in top_negative.iterrows():
        print(f"  [{row['song_name']}] {row['content'][:50]}...")
        print(f"    情感值: {row['sentiment']:.3f}")

    return comments_df


def word_frequency_analysis(comments_df):
    """词频分析"""
    print("\n" + "=" * 60)
    print("词频分析")
    print("=" * 60)

    # 合并所有评论
    all_text = ' '.join(comments_df['clean_content'].tolist())

    # 使用jieba分词
    words = jieba.lcut(all_text)

    # 停用词
    stop_words = {'的', '了', '是', '我', '在', '和', '就', '都', '而', '及', '与',
                  '一个', '没有', '有', '这个', '那个', '什么', '怎么', '为', '吗',
                  '呢', '吧', '啊', '呀', '哦', '嗯', '哈', '么', '啦', '嘛',
                  '你', '他', '她', '它', '们', '自己', '这', '那', '被', '把',
                  '让', '给', '从', '向', '到', '去', '来', '能', '会', '可以',
                  '可能', '应该', '需要', '想', '要', '得', '地', '但是', '但',
                  '然而', '虽然', '因为', '所以', '如果', '即使', '也'}

    # 过滤停用词和单字词
    filtered_words = [w for w in words if len(w) > 1 and w not in stop_words]

    # 统计词频
    word_counts = Counter(filtered_words)

    print("\n【高频词 TOP 30】")
    for word, count in word_counts.most_common(30):
        print(f"  {word}: {count} 次")

    return word_counts


def generate_wordcloud(word_counts):
    """生成词云"""
    print("\n" + "=" * 60)
    print("生成词云...")
    print("=" * 60)

    # 生成词云
    wordcloud = WordCloud(
        font_path='simhei.ttf',  # 中文字体
        width=1200,
        height=800,
        background_color='white',
        max_words=200,
        max_font_size=150,
        random_state=42
    )

    wordcloud.generate_from_frequencies(word_counts)

    # 保存图片
    plt.figure(figsize=(15, 10))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis('off')
    plt.title('网易云音乐评论词云', fontsize=20, pad=20)
    plt.tight_layout()
    plt.savefig('wordcloud.png', dpi=300, bbox_inches='tight')
    print("词云已保存到: wordcloud.png")


def hot_comments_analysis(comments_df):
    """热门评论分析"""
    print("\n" + "=" * 60)
    print("热门评论特征分析")
    print("=" * 60)

    hot_comments = comments_df[comments_df['type'] == 'hot']
    latest_comments = comments_df[comments_df['type'] == 'latest']

    print(f"\n热门评论数: {len(hot_comments)}")
    print(f"最新评论数: {len(latest_comments)}")

    print("\n【热门评论平均特征】")
    print(f"  平均点赞数: {hot_comments['liked_count'].mean():.2f}")
    print(f"  平均评论长度: {hot_comments['clean_content'].str.len().mean():.1f} 字符")
    print(f"  平均情感值: {hot_comments['sentiment'].mean():.3f}")

    print("\n【最新评论平均特征】")
    print(f"  平均点赞数: {latest_comments['liked_count'].mean():.2f}")
    print(f"  平均评论长度: {latest_comments['clean_content'].str.len().mean():.1f} 字符")
    print(f"  平均情感值: {latest_comments['sentiment'].mean():.3f}")

    # 点赞数分布
    print("\n【点赞数分布】")
    bins = [0, 10, 100, 1000, 10000, float('inf')]
    labels = ['0-10', '10-100', '100-1000', '1000-10000', '10000+']
    comments_df['like_range'] = pd.cut(comments_df['liked_count'], bins=bins, labels=labels)
    print(comments_df['like_range'].value_counts().sort_index())


def visualization(comments_df, word_counts):
    """生成可视化图表"""
    print("\n" + "=" * 60)
    print("生成可视化图表...")
    print("=" * 60)

    # 创建画布
    fig = plt.figure(figsize=(20, 12))

    # 1. 情感分布饼图
    ax1 = plt.subplot(2, 3, 1)
    sentiment_counts = comments_df['sentiment_label'].value_counts()
    colors = ['#ff6b6b', '#95e1d3', '#feca57']
    ax1.pie(sentiment_counts.values, labels=sentiment_counts.index, autopct='%1.1f%%',
            colors=colors, startangle=90)
    ax1.set_title('评论情感分布', fontsize=14, fontweight='bold')

    # 2. 点赞数分布直方图
    ax2 = plt.subplot(2, 3, 2)
    ax2.hist(comments_df['liked_count'], bins=50, color='#54a0ff', edgecolor='black', alpha=0.7)
    ax2.set_xlabel('点赞数', fontsize=12)
    ax2.set_ylabel('评论数', fontsize=12)
    ax2.set_title('点赞数分布', fontsize=14, fontweight='bold')
    ax2.set_xscale('log')

    # 3. 评论类型对比
    ax3 = plt.subplot(2, 3, 3)
    type_stats = comments_df.groupby('type')['liked_count'].mean()
    ax3.bar(type_stats.index, type_stats.values, color=['#ee5a6f', '#5f27cd'])
    ax3.set_xlabel('评论类型', fontsize=12)
    ax3.set_ylabel('平均点赞数', fontsize=12)
    ax3.set_title('热门vs最新评论平均点赞', fontsize=14, fontweight='bold')

    # 4. 高频词TOP15
    ax4 = plt.subplot(2, 3, 4)
    top_words = word_counts.most_common(15)
    words, counts = zip(*top_words)
    y_pos = np.arange(len(words))
    ax4.barh(y_pos, counts, color='#00d2d3')
    ax4.set_yticks(y_pos)
    ax4.set_yticklabels(words)
    ax4.set_xlabel('出现次数', fontsize=12)
    ax4.set_title('高频词TOP15', fontsize=14, fontweight='bold')
    ax4.invert_yaxis()

    # 5. 情感值分布
    ax5 = plt.subplot(2, 3, 5)
    ax5.hist(comments_df['sentiment'], bins=50, color='#1dd1a1', edgecolor='black', alpha=0.7)
    ax5.set_xlabel('情感值', fontsize=12)
    ax5.set_ylabel('评论数', fontsize=12)
    ax5.set_title('情感值分布', fontsize=14, fontweight='bold')
    ax5.axvline(x=0.4, color='red', linestyle='--', label='消极界限')
    ax5.axvline(x=0.6, color='green', linestyle='--', label='积极界限')
    ax5.legend()

    # 6. 各榜单评论数
    ax6 = plt.subplot(2, 3, 6)
    # 需要先合并歌曲数据获取榜单信息
    playlist_counts = comments_df.groupby('song_name')['song_id'].count().head(10)
    ax6.barh(range(len(playlist_counts)), playlist_counts.values, color='#ff9ff3')
    ax6.set_yticks(range(len(playlist_counts)))
    ax6.set_yticklabels([name[:15] + '...' if len(name) > 15 else name for name in playlist_counts.index])
    ax6.set_xlabel('评论数', fontsize=12)
    ax6.set_title('评论数最多的歌曲TOP10', fontsize=14, fontweight='bold')
    ax6.invert_yaxis()

    plt.tight_layout()
    plt.savefig('analysis_charts.png', dpi=300, bbox_inches='tight')
    print("可视化图表已保存到: analysis_charts.png")


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("网易云音乐评论数据分析")
    print("=" * 60)

    # 1. 加载数据
    songs_df, comments_df = load_data()

    # 2. 基础统计
    basic_stats(songs_df, comments_df)

    # 3. 情感分析
    comments_df = sentiment_analysis(comments_df)

    # 4. 词频分析
    word_counts = word_frequency_analysis(comments_df)

    # 5. 生成词云
    try:
        generate_wordcloud(word_counts)
    except Exception as e:
        print(f"生成词云失败: {e}")
        print("（可能是字体文件问题，跳过词云生成）")

    # 6. 热门评论分析
    hot_comments_analysis(comments_df)

    # 7. 可视化
    try:
        visualization(comments_df, word_counts)
    except Exception as e:
        print(f"生成可视化失败: {e}")

    # 8. 保存分析结果
    print("\n" + "=" * 60)
    print("保存分析结果...")
    print("=" * 60)

    # 保存带情感标签的评论数据
    comments_df.to_csv('netease_comments_analyzed.csv', index=False, encoding='utf-8-sig')
    print("分析结果已保存到: netease_comments_analyzed.csv")

    print("\n" + "=" * 60)
    print("分析完成！")
    print("=" * 60)


if __name__ == '__main__':
    main()
