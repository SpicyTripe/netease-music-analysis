#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网易云音乐评论获取脚本（修复版）
"""

import requests
import json
import time
import random
import csv
import sys

# 设置标准输出编码
sys.stdout.reconfigure(encoding='utf-8')

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://music.163.com/',
    'Accept': 'application/json, text/plain, */*',
}


def get_song_comments(song_id, song_name, limit=20):
    """获取歌曲评论"""
    url = f'https://music.163.com/api/v1/resource/comments/R_SO_4_{song_id}'

    params = {
        'rid': song_id,
        'limit': limit,
        'offset': 0
    }

    try:
        response = requests.get(url, headers=HEADERS, params=params, timeout=10)

        if response.status_code == 200:
            data = response.json()
            comments = []

            # 获取热门评论
            if 'hotComments' in data:
                for comment in data['hotComments'][:10]:
                    comments.append({
                        'song_id': song_id,
                        'song_name': song_name,
                        'type': 'hot',
                        'user': comment['user']['nickname'],
                        'content': comment['content'].replace('\n', ' '),
                        'liked_count': comment['likedCount'],
                        'time': comment['time']
                    })

            # 获取最新评论
            if 'comments' in data:
                for comment in data['comments'][:10]:
                    comments.append({
                        'song_id': song_id,
                        'song_name': song_name,
                        'type': 'latest',
                        'user': comment['user']['nickname'],
                        'content': comment['content'].replace('\n', ' '),
                        'liked_count': comment['likedCount'],
                        'time': comment['time']
                    })

            return comments
        else:
            return []

    except Exception as e:
        print(f"  Error: {e}")
        return []


def main():
    print("=" * 60)
    print("获取网易云音乐热门歌曲评论")
    print("=" * 60)

    # 读取之前获取的歌曲数据
    songs = []
    try:
        with open('netease_all_rankings.csv', 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                songs.append(row)
    except Exception as e:
        print(f"读取歌曲文件失败: {e}")
        return

    print(f"\n找到 {len(songs)} 首歌曲")
    print(f"\n开始获取前50首歌的评论...")

    all_comments = []

    # 获取前50首歌的评论
    for i, song in enumerate(songs[:50]):
        song_id = song['song_id']
        song_name = song['song_name']
        playlist = song['playlist']

        print(f"\n[{i+1}/50] 获取: {song_name} ({playlist})")

        comments = get_song_comments(song_id, song_name)

        if comments:
            print(f"  -> 获取到 {len(comments)} 条评论")
            all_comments.extend(comments)
        else:
            print(f"  -> 未获取到评论")

        # 随机等待
        wait_time = random.uniform(3, 6)
        print(f"  等待 {wait_time:.1f}秒...")
        time.sleep(wait_time)

    # 保存评论数据
    if all_comments:
        filename = 'netease_comments.csv'
        with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=all_comments[0].keys())
            writer.writeheader()
            writer.writerows(all_comments)
        print(f"\n[OK] 已保存 {len(all_comments)} 条评论到 {filename}")

        # 统计信息
        print("\n" + "=" * 60)
        print("统计信息:")
        print(f"  - 总评论数: {len(all_comments)}")
        print(f"  - 热门评论: {len([c for c in all_comments if c['type'] == 'hot'])}")
        print(f"  - 最新评论: {len([c for c in all_comments if c['type'] == 'latest'])}")
        print("=" * 60)
    else:
        print("\n未获取到任何评论数据")


if __name__ == '__main__':
    main()
