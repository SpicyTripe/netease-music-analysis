#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网易云音乐评论数据分析 v2.0 - 专业版
整合爬虫、专业清洗、交互式可视化

使用方法:
    python main.py                    # 完整流程
    python main.py --skip-crawl      # 跳过爬虫（已有数据）
    python main.py --input xxx.csv   # 指定输入文件
"""

import os
import sys
import argparse
import pandas as pd
from datetime import datetime

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def setup_directories():
    """创建项目目录结构"""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    dirs = {
        'data': os.path.join(base_dir, '数据'),
        'output': os.path.join(base_dir, '输出'),
        'logs': os.path.join(base_dir, '日志')
    }

    for dir_path in dirs.values():
        os.makedirs(dir_path, exist_ok=True)

    return dirs


def run_crawler(dirs):
    """运行爬虫"""
    print("\n" + "="*70)
    print("步骤 1/3: 爬取数据")
    print("="*70)

    try:
        # 导入爬虫模块
        from netease_music_crawler import get_playlist_songs_simple, get_song_comments_api, save_to_csv

        # 爬取歌曲信息
        playlist_ids = {
            '飙升榜': 19723756,
            '新歌榜': 3779629,
            '热歌榜': 3778678,
            '原创榜': 2884035,
        }

        all_songs = []
        for name, playlist_id in playlist_ids.items():
            songs = get_playlist_songs_simple(playlist_id, name)
            if songs:
                for song in songs:
                    song['playlist'] = name
                all_songs.extend(songs)

        if all_songs:
            songs_file = os.path.join(dirs['data'], 'songs.csv')
            save_to_csv(all_songs, songs_file)
            print(f"✓ 歌曲数据已保存: {songs_file}")

            # 爬取评论
            print("\n开始爬取评论...")
            comments_data = []
            for i, song in enumerate(all_songs[:50]):  # 前50首
                print(f"[{i+1}/50] {song['song_name']}")
                comments = get_song_comments_api(song['song_id'])
                if comments:
                    for comment in comments:
                        comment['song_id'] = song['song_id']
                        comment['song_name'] = song['song_name']
                    comments_data.extend(comments)

            if comments_data:
                comments_file = os.path.join(dirs['data'], 'comments_raw.csv')
                save_to_csv(comments_data, comments_file)
                print(f"✓ 评论数据已保存: {comments_file}")
                return comments_file
        else:
            print("✗ 未获取到歌曲数据")
            return None

    except Exception as e:
        print(f"✗ 爬虫运行失败: {e}")
        return None


def run_cleaning(input_file, dirs):
    """运行数据清洗"""
    print("\n" + "="*70)
    print("步骤 2/3: 专业数据清洗")
    print("="*70)

    try:
        from professional_cleaner import ProfessionalCleaner

        print(f"加载数据: {input_file}")
        df = pd.read_csv(input_file, encoding='utf-8-sig')

        cleaner = ProfessionalCleaner(df)
        df_clean = cleaner.clean_all()

        # 保存清洗结果
        output_file = os.path.join(dirs['data'], 'comments_cleaned.csv')
        df_clean.to_csv(output_file, index=False, encoding='utf-8-sig')
        print(f"\n✓ 清洗结果已保存: {output_file}")

        return output_file

    except Exception as e:
        print(f"✗ 清洗失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def run_visualization(input_file, dirs):
    """运行可视化"""
    print("\n" + "="*70)
    print("步骤 3/3: 交互式可视化")
    print("="*70)

    try:
        from interactive_visualizer import InteractiveVisualizer

        print(f"加载数据: {input_file}")
        df = pd.read_csv(input_file, encoding='utf-8-sig')

        visualizer = InteractiveVisualizer(df, output_dir=dirs['output'])
        outputs = visualizer.generate_all()

        return outputs

    except Exception as e:
        print(f"✗ 可视化失败: {e}")
        import traceback
        traceback.print_exc()
        return []


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='网易云音乐评论数据分析 v2.0')
    parser.add_argument('--skip-crawl', action='store_true', help='跳过爬虫步骤')
    parser.add_argument('--input', type=str, help='指定输入文件（跳过爬虫时必需）')

    args = parser.parse_args()

    print("\n" + "="*70)
    print("🎵 网易云音乐评论数据分析 v2.0 - 专业版")
    print("="*70)
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # 创建目录
    dirs = setup_directories()
    print(f"\n项目目录:")
    print(f"  数据: {dirs['data']}")
    print(f"  输出: {dirs['output']}")

    # 步骤1: 爬虫
    if not args.skip_crawl:
        comments_file = run_crawler(dirs)
        if not comments_file:
            print("\n✗ 爬虫失败，程序退出")
            return 1
    else:
        if not args.input:
            print("\n✗ 使用--skip-crawl时必须指定--input参数")
            return 1
        comments_file = args.input
        if not os.path.exists(comments_file):
            print(f"\n✗ 文件不存在: {comments_file}")
            return 1

    # 步骤2: 清洗
    cleaned_file = run_cleaning(comments_file, dirs)
    if not cleaned_file:
        print("\n✗ 清洗失败，程序退出")
        return 1

    # 步骤3: 可视化
    outputs = run_visualization(cleaned_file, dirs)

    # 完成
    print("\n" + "="*70)
    print("✅ 全部完成！")
    print("="*70)
    print(f"\n生成的文件:")
    print(f"  清洗数据: {cleaned_file}")
    for output in outputs:
        print(f"  可视化: {output}")

    print(f"\n用浏览器打开HTML文件查看交互式可视化")
    print(f"完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    return 0


if __name__ == '__main__':
    sys.exit(main())
