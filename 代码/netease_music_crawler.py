#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网易云音乐排行榜数据爬取脚本
用于学习和个人数据分析
"""

import requests
import json
import time
import random
from bs4 import BeautifulSoup
import csv

# 配置
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://music.163.com/',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
}

# 网易云排行榜ID
PLAYLIST_IDS = {
    '飙升榜': 19723756,
    '新歌榜': 3779629,
    '热歌榜': 3778678,
    '原创榜': 2884035,
}


def get_playlist_songs_simple(playlist_id, name=''):
    """
    方法1: 直接请求歌单页面（简单方式）
    """
    print(f"\n=== 尝试获取 {name} (ID: {playlist_id}) ===")

    url = f'https://music.163.com/playlist?id={playlist_id}'

    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.encoding = 'utf-8'

        if response.status_code == 200:
            print(f"[OK] 页面获取成功，状态码: {response.status_code}")

            soup = BeautifulSoup(response.text, 'html.parser')

            # 查找歌曲列表
            songs = []
            song_elements = soup.select('ul.f-hide li')

            if song_elements:
                for i, li in enumerate(song_elements[:100]):  # 只取前100首
                    a_tag = li.find('a')
                    if a_tag:
                        song_name = a_tag.get_text()
                        song_id = a_tag.get('href', '').replace('/song?id=', '')
                        songs.append({
                            'rank': i + 1,
                            'song_id': song_id,
                            'song_name': song_name
                        })

                print(f"[OK] 找到 {len(songs)} 首歌曲")
                return songs
            else:
                print("[X] 未找到歌曲列表，可能需要JavaScript渲染")
                return None
        else:
            print(f"[X] 请求失败，状态码: {response.status_code}")
            return None

    except Exception as e:
        print(f"[X] 发生错误: {e}")
        return None


def get_song_comments_api(song_id, limit=20):
    """
    尝试通过API获取歌曲评论
    """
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

            if 'hotComments' in data:
                for comment in data['hotComments'][:10]:  # 取热门评论前10条
                    comments.append({
                        'user': comment['user']['nickname'],
                        'content': comment['content'],
                        'liked_count': comment['likedCount'],
                        'time': comment['time']
                    })

            if 'comments' in data:
                for comment in data['comments'][:10]:  # 取最新评论前10条
                    comments.append({
                        'user': comment['user']['nickname'],
                        'content': comment['content'],
                        'liked_count': comment['likedCount'],
                        'time': comment['time']
                    })

            return comments
        else:
            return None

    except Exception as e:
        print(f"  获取评论失败: {e}")
        return None


def save_to_csv(data, filename):
    """
    保存数据到CSV文件
    """
    if not data:
        print(f"没有数据可保存到 {filename}")
        return

    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        if isinstance(data[0], dict):
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
        print(f"[OK] 数据已保存到 {filename}")


def main():
    print("=" * 60)
    print("网易云音乐排行榜数据爬取")
    print("=" * 60)

    all_songs = []

    # 尝试获取各个排行榜
    for name, playlist_id in PLAYLIST_IDS.items():
        songs = get_playlist_songs_simple(playlist_id, name)

        if songs:
            # 为每首歌曲添加榜单信息
            for song in songs:
                song['playlist'] = name
            all_songs.extend(songs)

            # 保存当前榜单数据
            filename = f'netease_{name}.csv'
            save_to_csv(songs, filename)

        # 随机等待，避免请求过快
        wait_time = random.uniform(2, 5)
        print(f"等待 {wait_time:.1f} 秒...")
        time.sleep(wait_time)

    # 保存所有数据
    if all_songs:
        save_to_csv(all_songs, 'netease_all_rankings.csv')
        print(f"\n总共获取 {len(all_songs)} 首歌曲信息")

        # 尝试获取前5首歌的评论（测试）
        print("\n=== 尝试获取歌曲评论（测试前5首） ===")
        comments_data = []

        for song in all_songs[:5]:
            print(f"\n获取评论: {song['song_name']} (ID: {song['song_id']})")
            comments = get_song_comments_api(song['song_id'])

            if comments:
                print(f"  [OK] 获取到 {len(comments)} 条评论")
                for comment in comments:
                    comment['song_id'] = song['song_id']
                    comment['song_name'] = song['song_name']
                    comments_data.append(comment)
            else:
                print(f"  [X] 未获取到评论")

            time.sleep(random.uniform(3, 6))

        if comments_data:
            save_to_csv(comments_data, 'netease_comments_sample.csv')
            print(f"\n总共获取 {len(comments_data)} 条评论")

    print("\n" + "=" * 60)
    print("爬取完成！")
    print("=" * 60)


if __name__ == '__main__':
    main()
