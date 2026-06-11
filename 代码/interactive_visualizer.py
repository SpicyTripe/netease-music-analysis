#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
交互式可视化模块 v2.0
- Plotly交互式仪表板
- Pyecharts词云
- 歌曲多维对比分析
- 自动生成HTML文件
"""

import pandas as pd
import numpy as np
from collections import Counter
import jieba
import logging

logging.basicConfig(level=logging.INFO)


class InteractiveVisualizer:
    """交互式可视化器"""

    def __init__(self, df: pd.DataFrame, output_dir: str = '.'):
        self.df = df.copy()
        self.output_dir = output_dir

        # 确保必要的列存在
        if 'content_length' not in self.df.columns and 'content' in self.df.columns:
            self.df['content_length'] = self.df['content'].str.len()

    def create_dashboard(self, output_file: str = None) -> str:
        """创建交互式仪表板"""
        try:
            import plotly.graph_objects as go
            from plotly.subplots import make_subplots
        except ImportError:
            print("请安装plotly: pip install plotly")
            return None

        if output_file is None:
            output_file = f'{self.output_dir}/dashboard.html'

        print("\n" + "="*70)
        print("生成交互式仪表板")
        print("="*70)

        # 创建多子图布局
        fig = make_subplots(
            rows=3, cols=2,
            specs=[
                [{"type": "pie"}, {"type": "histogram"}],
                [{"type": "scatter"}, {"type": "bar"}],
                [{"type": "box"}, {"type": "heatmap"}]
            ],
            subplot_titles=(
                '情感分布', '情感值分布',
                '评论长度 vs 点赞数', '高频词TOP15',
                '点赞数分布', '评论时间热力图'
            ),
            vertical_spacing=0.12,
            horizontal_spacing=0.1
        )

        # 1. 情感分布饼图
        if 'sentiment_label' in self.df.columns:
            sentiment_counts = self.df['sentiment_label'].value_counts()
            colors = {'积极': '#27AE60', '中性': '#F39C12', '消极': '#E74C3C'}
            fig.add_trace(
                go.Pie(
                    labels=sentiment_counts.index,
                    values=sentiment_counts.values,
                    marker_colors=[colors.get(label, '#3498DB') for label in sentiment_counts.index],
                    hole=0.4,
                    hoverinfo='label+percent+value',
                    textinfo='label+percent'
                ),
                row=1, col=1
            )

        # 2. 情感值分布直方图
        if 'sentiment' in self.df.columns:
            fig.add_trace(
                go.Histogram(
                    x=self.df['sentiment'],
                    nbinsx=50,
                    marker_color='#3498DB',
                    opacity=0.7,
                    hovertemplate='情感值: %{x}<br>评论数: %{y}<extra></extra>'
                ),
                row=1, col=2
            )

        # 3. 评论长度 vs 点赞数散点图
        if 'content_length' in self.df.columns and 'liked_count' in self.df.columns:
            # 限制显示数量，避免过慢
            sample_size = min(1000, len(self.df))
            sample_df = self.df.sample(sample_size, random_state=42)

            fig.add_trace(
                go.Scatter(
                    x=sample_df['content_length'],
                    y=sample_df['liked_count'],
                    mode='markers',
                    marker=dict(
                        size=8,
                        color=sample_df.get('sentiment', 0.5),
                        colorscale='Viridis',
                        showscale=True,
                        colorbar=dict(title="情感值")
                    ),
                    text=sample_df.get('song_name', ''),
                    hovertemplate='<b>%{text}</b><br>长度: %{x}<br>点赞: %{y}<extra></extra>',
                    opacity=0.6
                ),
                row=2, col=1
            )

        # 4. 高频词柱状图
        if 'content' in self.df.columns:
            all_text = ' '.join(self.df['content'].dropna().tolist())
            words = jieba.lcut(all_text)
            stop_words = {'的', '了', '是', '我', '在', '和', '就', '都', '而', '及', '与',
                         '一个', '没有', '有', '这个', '那个', '什么', '怎么', '为', '吗'}
            filtered = [w for w in words if len(w) > 1 and w not in stop_words]
            word_counts = Counter(filtered).most_common(15)

            if word_counts:
                words_list, counts = zip(*word_counts)
                fig.add_trace(
                    go.Bar(
                        x=counts,
                        y=list(words_list),
                        orientation='h',
                        marker_color='#E67E22',
                        hovertemplate='%{y}: %{x}次<extra></extra>'
                    ),
                    row=2, col=2
                )

        # 5. 点赞数箱线图
        if 'liked_count' in self.df.columns:
            fig.add_trace(
                go.Box(
                    y=self.df['liked_count'],
                    name='点赞数',
                    marker_color='#9B59B6',
                    boxmean=True
                ),
                row=3, col=1
            )

        # 6. 评论时间热力图
        if 'time' in self.df.columns:
            try:
                self.df['comment_time'] = pd.to_datetime(self.df['time'], unit='ms')
                self.df['hour'] = self.df['comment_time'].dt.hour
                self.df['weekday'] = self.df['comment_time'].dt.dayofweek

                heatmap_data = self.df.groupby(['weekday', 'hour']).size().unstack(fill_value=0)

                fig.add_trace(
                    go.Heatmap(
                        z=heatmap_data.values,
                        x=heatmap_data.columns.tolist(),
                        y=['周一', '周二', '周三', '周四', '周五', '周六', '周日'],
                        colorscale='YlOrRd',
                        hovertemplate='星期%{y} %{x}时<br>评论数: %{z}<extra></extra>'
                    ),
                    row=3, col=2
                )
            except Exception as e:
                print(f"  ! 时间热力图生成失败: {e}")

        # 更新布局
        fig.update_layout(
            title_text='🎵 网易云音乐评论分析仪表板',
            title_font_size=24,
            showlegend=False,
            height=1200,
            hovermode='closest'
        )

        # 保存为HTML
        fig.write_html(output_file)
        print(f"\n  ✓ 仪表板已保存: {output_file}")
        print(f"  用浏览器打开即可查看")

        return output_file

    def create_wordcloud_interactive(self, output_file: str = None) -> str:
        """交互式词云"""
        try:
            from pyecharts import options as opts
            from pyecharts.charts import WordCloud
        except ImportError:
            print("请安装pyecharts: pip install pyecharts")
            return None

        if output_file is None:
            output_file = f'{self.output_dir}/wordcloud_interactive.html'

        print("\n生成交互式词云...")

        if 'content' not in self.df.columns:
            print("  ! 缺少content列")
            return None

        all_text = ' '.join(self.df['content'].dropna().tolist())
        words = jieba.lcut(all_text)
        stop_words = {'的', '了', '是', '我', '在', '和', '就', '都', '而', '及', '与',
                     '一个', '没有', '有', '这个', '那个', '什么', '怎么', '为', '吗'}
        filtered = [w for w in words if len(w) > 1 and w not in stop_words]
        word_counts = Counter(filtered).most_common(100)

        if not word_counts:
            print("  ! 未找到有效词汇")
            return None

        wc = (
            WordCloud()
            .add(
                series_name="评论词云",
                data_pair=word_counts,
                word_size_range=[20, 100],
                textstyle_opts=opts.TextStyleOpts(
                    font_family="sans-serif",
                    font_weight="bold"
                ),
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(
                    title="🎵 网易云音乐评论词云",
                    title_textstyle_opts=opts.TextStyleOpts(font_size=24),
                    subtitle="鼠标悬停查看详情",
                ),
                tooltip_opts=opts.TooltipOpts(is_show=True),
            )
        )

        wc.render(output_file)
        print(f"  ✓ 词云已保存: {output_file}")

        return output_file

    def create_song_comparison(self, output_file: str = None) -> str:
        """歌曲多维对比分析"""
        try:
            import plotly.express as px
        except ImportError:
            print("请安装plotly: pip install plotly")
            return None

        if output_file is None:
            output_file = f'{self.output_dir}/song_comparison.html'

        print("\n生成歌曲对比分析...")

        if 'song_name' not in self.df.columns:
            print("  ! 缺少song_name列")
            return None

        # 统计每首歌的指标
        agg_dict = {
            'content': 'count',
        }

        if 'liked_count' in self.df.columns:
            agg_dict['liked_count'] = 'mean'
        if 'sentiment' in self.df.columns:
            agg_dict['sentiment'] = 'mean'
        if 'content_length' in self.df.columns:
            agg_dict['content_length'] = 'mean'

        song_stats = self.df.groupby('song_name').agg(agg_dict).reset_index()

        # 重命名列
        column_mapping = {
            'content': '评论数',
            'liked_count': '平均点赞',
            'sentiment': '平均情感',
            'content_length': '平均长度'
        }
        song_stats = song_stats.rename(columns=column_mapping)

        # 取评论数最多的20首歌
        song_stats = song_stats.sort_values('评论数', ascending=False).head(20)

        if len(song_stats) < 2:
            print("  ! 歌曲数量不足")
            return None

        # 创建平行坐标图
        dimensions = ['评论数']
        if '平均点赞' in song_stats.columns:
            dimensions.append('平均点赞')
        if '平均情感' in song_stats.columns:
            dimensions.append('平均情感')
        if '平均长度' in song_stats.columns:
            dimensions.append('平均长度')

        color_col = '平均情感' if '平均情感' in song_stats.columns else '评论数'

        fig = px.parallel_coordinates(
            song_stats,
            color=color_col,
            dimensions=dimensions,
            color_continuous_scale=px.colors.diverging.Tealrose,
            title="🎵 歌曲多维对比分析（评论数TOP20）"
        )

        fig.update_layout(height=600)
        fig.write_html(output_file)
        print(f"  ✓ 歌曲对比图已保存: {output_file}")

        return output_file

    def create_sentiment_trend(self, output_file: str = None) -> str:
        """情感趋势分析"""
        try:
            import plotly.graph_objects as go
        except ImportError:
            return None

        if output_file is None:
            output_file = f'{self.output_dir}/sentiment_trend.html'

        print("\n生成情感趋势分析...")

        if 'time' not in self.df.columns or 'sentiment' not in self.df.columns:
            print("  ! 缺少必要列")
            return None

        try:
            self.df['comment_time'] = pd.to_datetime(self.df['time'], unit='ms')
            self.df['date'] = self.df['comment_time'].dt.date

            # 按日期统计平均情感
            daily_sentiment = self.df.groupby('date')['sentiment'].mean().reset_index()

            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=daily_sentiment['date'],
                y=daily_sentiment['sentiment'],
                mode='lines+markers',
                name='平均情感值',
                line=dict(color='#3498DB', width=2),
                marker=dict(size=8)
            ))

            fig.update_layout(
                title='📈 评论情感趋势',
                xaxis_title='日期',
                yaxis_title='平均情感值',
                height=500,
                hovermode='x unified'
            )

            fig.write_html(output_file)
            print(f"  ✓ 情感趋势图已保存: {output_file}")

            return output_file
        except Exception as e:
            print(f"  ! 生成失败: {e}")
            return None

    def generate_all(self) -> List[str]:
        """生成所有可视化"""
        outputs = []

        result = self.create_dashboard()
        if result:
            outputs.append(result)

        result = self.create_wordcloud_interactive()
        if result:
            outputs.append(result)

        result = self.create_song_comparison()
        if result:
            outputs.append(result)

        result = self.create_sentiment_trend()
        if result:
            outputs.append(result)

        print("\n" + "="*70)
        print(f"已生成 {len(outputs)} 个交互式可视化文件")
        print("="*70)
        for output in outputs:
            print(f"  • {output}")

        return outputs


if __name__ == '__main__':
    import sys

    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    else:
        input_file = 'comments_cleaned_professional.csv'

    print(f"加载数据: {input_file}")
    df = pd.read_csv(input_file, encoding='utf-8-sig')

    visualizer = InteractiveVisualizer(df)
    visualizer.generate_all()

    print("\n完成！用浏览器打开HTML文件查看交互式可视化")
