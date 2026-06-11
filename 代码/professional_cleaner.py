#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
专业版数据清洗框架 v2.0
- 智能去重（TF-IDF + DBSCAN聚类）
- 多维度垃圾评论检测
- 异常值检测（IQR + Z-score）
- 文本标准化（繁简转换、表情处理）
- 数据质量评估报告
"""

import pandas as pd
import numpy as np
import re
from collections import Counter
import jieba
import logging
from typing import Dict, List, Tuple

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


class ProfessionalCleaner:
    """专业数据清洗器"""

    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.clean_report = {
            '原始数据': len(df),
            '清洗步骤': [],
            '质量评分': {}
        }

    def clean_all(self) -> pd.DataFrame:
        """执行完整清洗流程"""
        print("\n" + "="*70)
        print("专业数据清洗流程 v2.0")
        print("="*70)

        # 1. 基础清洗
        self._basic_cleaning()

        # 2. 智能去重（模糊匹配）
        self._smart_deduplication()

        # 3. 垃圾评论检测
        self._detect_spam()

        # 4. 异常值检测
        self._detect_outliers()

        # 5. 文本标准化
        self._normalize_text()

        # 6. 数据质量评估
        self._assess_quality()

        # 打印清洗报告
        self._print_report()

        return self.df

    def _basic_cleaning(self):
        """基础清洗"""
        print("\n[1/6] 基础清洗...")

        before = len(self.df)

        # 1.1 去除完全重复
        self.df = self.df.drop_duplicates()
        step1 = before - len(self.df)

        # 1.2 去除空值
        self.df = self.df.dropna(subset=['content'])
        step2 = before - len(self.df) - step1

        # 1.3 去除HTML标签
        self.df['content'] = self.df['content'].apply(
            lambda x: re.sub(r'<[^>]+>', '', str(x)) if isinstance(x, str) else x
        )

        # 1.4 统一编码
        self.df['content'] = self.df['content'].apply(
            lambda x: x.normalize('NFKC') if isinstance(x, str) else x
        )

        # 1.5 清理特殊字符（保留中文、英文、数字、常见标点）
        self.df['content'] = self.df['content'].apply(self._clean_special_chars)

        removed = before - len(self.df)
        self.clean_report['清洗步骤'].append({
            '步骤': '基础清洗',
            '删除': removed,
            '详情': f'去重{step1}条, 空值{step2}条'
        })
        print(f"  ✓ 删除 {removed} 条")

    def _clean_special_chars(self, text: str) -> str:
        """清理特殊字符"""
        if not isinstance(text, str):
            return ''
        # 保留中文、英文、数字、常见标点、表情符号
        text = re.sub(r'[^\w\s一-鿿，。！？、；：""''（）【】《》\[\]]', '', text)
        # 去除多余空白
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def _smart_deduplication(self):
        """智能去重（模糊匹配）"""
        print("\n[2/6] 智能去重（模糊匹配）...")

        before = len(self.df)

        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.cluster import DBSCAN

            print("  计算文本相似度...")
            texts = self.df['content'].fillna('').tolist()

            # 使用TF-IDF + 字符级n-gram
            vectorizer = TfidfVectorizer(analyzer='char', ngram_range=(2, 4))
            tfidf_matrix = vectorizer.fit_transform(texts)

            print("  聚类相似评论...")
            # DBSCAN聚类（eps=0.3, 余弦相似度）
            clustering = DBSCAN(eps=0.3, min_samples=2, metric='cosine', n_jobs=-1)
            clusters = clustering.fit_predict(tfidf_matrix)

            self.df['cluster_id'] = clusters

            # 每个聚类保留最长的一条
            keep_indices = []
            duplicate_count = 0

            for cluster_id in set(clusters):
                if cluster_id == -1:  # 噪声点，保留
                    cluster_df = self.df[self.df['cluster_id'] == cluster_id]
                    keep_indices.extend(cluster_df.index.tolist())
                else:
                    cluster_df = self.df[self.df['cluster_id'] == cluster_id]
                    # 保留最长的一条
                    longest_idx = cluster_df['content'].str.len().idxmax()
                    keep_indices.append(longest_idx)
                    duplicate_count += len(cluster_df) - 1

            self.df = self.df.loc[keep_indices]
            self.df = self.df.drop('cluster_id', axis=1)

            removed = before - len(self.df)
            self.clean_report['清洗步骤'].append({
                '步骤': '智能去重',
                '删除': removed,
                '详情': f'模糊匹配去重{removed}条'
            })
            print(f"  ✓ 删除 {removed} 条相似评论")

        except ImportError:
            print("  ! scikit-learn未安装，跳过智能去重")
            self.clean_report['清洗步骤'].append({
                '步骤': '智能去重',
                '删除': 0,
                '详情': 'scikit-learn未安装'
            })

    def _detect_spam(self):
        """垃圾评论检测"""
        print("\n[3/6] 垃圾评论检测...")

        before = len(self.df)

        # 计算垃圾评论分数
        spam_scores = self.df.apply(self._calculate_spam_score, axis=1)
        self.df['spam_score'] = spam_scores

        # 标记垃圾评论（分数>0.7）
        spam_mask = self.df['spam_score'] > 0.7
        spam_count = spam_mask.sum()

        # 移除垃圾评论
        self.df = self.df[~spam_mask]
        self.df = self.df.drop('spam_score', axis=1)

        self.clean_report['清洗步骤'].append({
            '步骤': '垃圾检测',
            '删除': spam_count,
            '详情': f'检测到{spam_count}条垃圾评论'
        })
        print(f"  ✓ 删除 {spam_count} 条垃圾评论")

    def _calculate_spam_score(self, row) -> float:
        """计算垃圾评论分数 (0-1)"""
        score = 0.0
        content = str(row.get('content', ''))

        # 规则1: 广告关键词 (+0.5)
        ad_keywords = ['加微信', '加QQ', '兼职', '赚钱', '推广', '代购', '售卖', '优惠', '券']
        if any(kw in content for kw in ad_keywords):
            score += 0.5

        # 规则2: 求关注/互粉 (+0.4)
        follow_keywords = ['互粉', '关注', '回粉', '求粉', '求关注']
        if any(kw in content for kw in follow_keywords):
            score += 0.4

        # 规则3: 纯表情 (+0.3)
        if re.match(r'^(\[.*?\])+$', content):
            score += 0.3

        # 规则4: 重复字符过多 (+0.4)
        if len(content) > 5:
            unique_ratio = len(set(content)) / len(content)
            if unique_ratio < 0.3:
                score += 0.4

        # 规则5: 无意义短评论 (+0.6)
        if len(content) < 3:
            score += 0.6

        # 规则6: 复制粘贴的长评论但点赞很少 (+0.3)
        if len(content) > 100 and row.get('liked_count', 0) < 5:
            score += 0.3

        return min(score, 1.0)

    def _detect_outliers(self):
        """异常值检测"""
        print("\n[4/6] 异常值检测...")

        # 4.1 点赞数异常（IQR方法）
        if 'liked_count' in self.df.columns:
            Q1 = self.df['liked_count'].quantile(0.25)
            Q3 = self.df['liked_count'].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR

            # 标记异常值
            self.df['is_outlier'] = (
                (self.df['liked_count'] < lower_bound) |
                (self.df['liked_count'] > upper_bound)
            )
            outlier_count = self.df['is_outlier'].sum()
            print(f"  ✓ 检测到 {outlier_count} 个点赞数异常值（已标记）")

        # 4.2 评论长度异常
        if 'content' in self.df.columns:
            self.df['content_length'] = self.df['content'].str.len()
            length_mean = self.df['content_length'].mean()
            length_std = self.df['content_length'].std()

            # Z-score > 3 为异常
            self.df['length_outlier'] = abs(
                (self.df['content_length'] - length_mean) / length_std
            ) > 3
            length_outlier_count = self.df['length_outlier'].sum()
            print(f"  ✓ 检测到 {length_outlier_count} 个长度异常值（已标记）")

    def _normalize_text(self):
        """文本标准化"""
        print("\n[5/6] 文本标准化...")

        # 5.1 繁体转简体
        try:
            from zhconv import convert
            self.df['content'] = self.df['content'].apply(
                lambda x: convert(x, 'zh-cn') if isinstance(x, str) else x
            )
            print("  ✓ 繁体转简体")
        except ImportError:
            print("  ! zhconv未安装，跳过繁体转换")

        # 5.2 表情符号标准化
        self.df['content'] = self.df['content'].apply(self._normalize_emoji)
        print("  ✓ 表情符号标准化")

        # 5.3 分词
        self.df['tokens'] = self.df['content'].apply(
            lambda x: ' '.join(jieba.lcut(x)) if isinstance(x, str) else ''
        )
        print("  ✓ 中文分词")

    def _normalize_emoji(self, text: str) -> str:
        """标准化表情符号"""
        if not isinstance(text, str):
            return text
        # 统一表情格式
        text = re.sub(r'\[([^\]]+)\]', lambda m: f'[{m.group(1)}]', text)
        return text

    def _assess_quality(self):
        """数据质量评估"""
        print("\n[6/6] 数据质量评估...")

        total = len(self.df)

        # 评估指标
        metrics = {}

        # 1. 完整性
        completeness = 1 - self.df.isnull().sum().sum() / (total * len(self.df.columns))
        metrics['完整性'] = f"{completeness*100:.1f}%"

        # 2. 唯一性
        uniqueness = self.df.duplicated(subset=['content']).sum() / total if total > 0 else 0
        metrics['唯一性'] = f"{(1-uniqueness)*100:.1f}%"

        # 3. 平均长度
        avg_length = self.df['content'].str.len().mean() if total > 0 else 0
        metrics['平均长度'] = f"{avg_length:.1f}字符"

        # 4. 有效评论比例（长度>10）
        valid_ratio = (self.df['content'].str.len() > 10).sum() / total if total > 0 else 0
        metrics['有效评论'] = f"{valid_ratio*100:.1f}%"

        # 5. 总体质量评分
        quality_score = (completeness * 0.3 + (1-uniqueness) * 0.3 +
                        min(avg_length/50, 1) * 0.2 + valid_ratio * 0.2)
        metrics['质量评分'] = f"{quality_score*100:.1f}/100"

        self.clean_report['质量评分'] = metrics

    def _print_report(self):
        """打印清洗报告"""
        print("\n" + "="*70)
        print("清洗报告")
        print("="*70)

        print(f"\n原始数据: {self.clean_report['原始数据']} 条")
        print(f"清洗后数据: {len(self.df)} 条")
        print(f"总计删除: {self.clean_report['原始数据'] - len(self.df)} 条")

        print("\n清洗步骤:")
        for step in self.clean_report['清洗步骤']:
            print(f"  [{step['步骤']}] 删除 {step['删除']} 条 - {step['详情']}")

        print("\n数据质量:")
        for k, v in self.clean_report['质量评分'].items():
            print(f"  {k}: {v}")

        print("="*70)


if __name__ == '__main__':
    # 测试
    import sys

    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    else:
        input_file = 'netease_comments.csv'

    print(f"加载数据: {input_file}")
    df = pd.read_csv(input_file, encoding='utf-8-sig')

    cleaner = ProfessionalCleaner(df)
    df_clean = cleaner.clean_all()

    output_file = 'comments_cleaned_professional.csv'
    df_clean.to_csv(output_file, index=False, encoding='utf-8-sig')
    print(f"\n清洗结果已保存: {output_file}")
