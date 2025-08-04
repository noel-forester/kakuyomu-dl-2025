#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
カクヨムの投稿小説を青空文庫形式にしてダウンロードする。
Python版
"""

import requests
from bs4 import BeautifulSoup
import re
import sys
import os
import time
from datetime import datetime
import argparse
from urllib.parse import urljoin, urlparse

class KakuyomuDownloader:
    def __init__(self):
        self.base_url = "https://kakuyomu.jp"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        self.separator = "▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼▲▼\n"
        self.kaipage = "［＃改ページ］\n"
    
    def get_content(self, url):
        """URLからコンテンツを取得"""
        try:
            response = self.session.get(url, timeout=60)
            response.raise_for_status()
            response.encoding = 'utf-8'
            return response.text
        except requests.RequestException as e:
            print(f"Error fetching {url}: {e}", file=sys.stderr)
            return None
    
    def extract_work_info(self, html):
        """作品情報（タイトル、著者）を抽出"""
        soup = BeautifulSoup(html, 'html.parser')
        
        # タイトルを探す
        title = ""
        
        # 1. title要素から
        title_tag = soup.find('title')
        if title_tag:
            title = title_tag.get_text().strip()
            # " - カクヨム" を除去
            title = re.sub(r'\s*-\s*カクヨム.*$', '', title)
        
        # 2. h1要素から
        if not title:
            h1_tag = soup.find('h1')
            if h1_tag:
                title = h1_tag.get_text().strip()
        
        # 著者名を探す
        author = ""
        
        # 1. activityNameクラスから
        author_elem = soup.find(class_=re.compile(r'activityName'))
        if author_elem:
            author = author_elem.get_text().strip()
        
        # 2. ユーザーページへのリンクから
        if not author:
            user_link = soup.find('a', href=re.compile(r'/users/'))
            if user_link:
                author = user_link.get_text().strip()
        
        return title, author
    
    def extract_episode_list(self, html):
        """エピソードリストを抽出"""
        soup = BeautifulSoup(html, 'html.parser')
        episodes = []
        
        # episodesリンクを探す
        episode_links = soup.find_all('a', href=re.compile(r'/works/\d+/episodes/\d+$'))
        
        for link in episode_links:
            href = link.get('href')
            if href:
                url = urljoin(self.base_url, href)
                
                # タイトルを取得
                title = link.get_text().strip()
                if not title:
                    # 親要素からタイトルを探す
                    parent = link.parent
                    if parent:
                        title = parent.get_text().strip()
                
                if not title:
                    title = f"エピソード {len(episodes) + 1}"
                
                # 日付を取得
                update_date = time.time()
                time_elem = soup.find('time', datetime=True)
                if time_elem:
                    datetime_str = time_elem.get('datetime')
                    if datetime_str:
                        try:
                            dt = datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
                            update_date = dt.timestamp()
                        except:
                            pass
                
                episodes.append({
                    'title': title,
                    'url': url,
                    'date': update_date
                })
        
        return episodes
    
    def extract_episode_content(self, html):
        """エピソード本文を抽出"""
        soup = BeautifulSoup(html, 'html.parser')
        
        # 本文を探す
        content = ""
        
        # 1. widget-episodeBodyクラスから
        body_elem = soup.find(class_=re.compile(r'widget-episodeBody'))
        if body_elem:
            content = body_elem.get_text()
        
        # 2. js-episode-bodyクラスから
        if not content:
            body_elem = soup.find(class_=re.compile(r'js-episode-body'))
            if body_elem:
                content = body_elem.get_text()
        
        # 3. contentMainクラスから
        if not content:
            body_elem = soup.find(id='contentMain')
            if body_elem:
                content = body_elem.get_text()
        
        # 4. 見つからない場合はbody全体から
        if not content:
            body_elem = soup.find('body')
            if body_elem:
                content = body_elem.get_text()
        
        # テキストを整形
        content = re.sub(r'\n+', '\n', content)  # 連続改行を単一改行に
        content = re.sub(r'^\s+|\s+$', '', content, flags=re.MULTILINE)  # 行頭行末の空白を除去
        
        return content
    
    def format_episode(self, title, content):
        """エピソードを青空文庫形式にフォーマット"""
        formatted = f"{self.kaipage}{self.separator}\n"
        formatted += f"［＃中見出し］{title}［＃中見出し終わり］\n\n\n"
        formatted += f"{content}\n\n{self.separator}"
        return formatted
    
    def download_work(self, work_url, output_file=None):
        """作品全体をダウンロード"""
        print(f"Downloading work: {work_url}", file=sys.stderr)
        
        # 作品ページを取得
        html = self.get_content(work_url)
        if not html:
            print("Failed to fetch work page", file=sys.stderr)
            return False
        
        # 作品情報を取得
        title, author = self.extract_work_info(html)
        print(f"Title: {title}", file=sys.stderr)
        print(f"Author: {author}", file=sys.stderr)
        
        # エピソードリストを取得
        episodes = self.extract_episode_list(html)
        print(f"Found {len(episodes)} episodes", file=sys.stderr)
        
        if not episodes:
            print("No episodes found", file=sys.stderr)
            return False
        
        # 出力先を決定
        if output_file is None:
            output_file = f"{title}.txt"
        
        # ファイルに書き込み
        with open(output_file, 'w', encoding='utf-8') as f:
            # ヘッダーを書き込み
            f.write(f"{title}\n{author}\n\n\n")
            
            # 各エピソードをダウンロード
            for i, episode in enumerate(episodes, 1):
                print(f"Downloading episode {i}/{len(episodes)}: {episode['title']}", file=sys.stderr)
                
                episode_html = self.get_content(episode['url'])
                if episode_html:
                    content = self.extract_episode_content(episode_html)
                    formatted = self.format_episode(episode['title'], content)
                    f.write(formatted)
                
                # サーバーに負荷をかけないよう少し待機
                time.sleep(1)
        
        print(f"Download completed: {output_file}", file=sys.stderr)
        return True

def main():
    parser = argparse.ArgumentParser(description='カクヨム小説ダウンローダー')
    parser.add_argument('url', help='カクヨム作品のURLまたはローカルHTMLファイル')
    parser.add_argument('-o', '--output', help='出力ファイル名')
    
    args = parser.parse_args()
    
    # URLの形式をチェック
    if not re.match(r'https://kakuyomu\.jp/works/\d{20}', args.url) and not os.path.isfile(args.url):
        print("Invalid URL format or file not found. Expected: https://kakuyomu.jp/works/20-digit-number or local HTML file", file=sys.stderr)
        sys.exit(1)
    
    downloader = KakuyomuDownloader()
    
    # ローカルファイルの場合は直接HTMLを読み込む
    if os.path.isfile(args.url):
        with open(args.url, 'r', encoding='utf-8') as f:
            html = f.read()
        
        # 作品情報を取得
        title, author = downloader.extract_work_info(html)
        print(f"Title: {title}", file=sys.stderr)
        print(f"Author: {author}", file=sys.stderr)
        
        # エピソードリストを取得
        episodes = downloader.extract_episode_list(html)
        print(f"Found {len(episodes)} episodes", file=sys.stderr)
        
        if not episodes:
            print("No episodes found", file=sys.stderr)
            sys.exit(1)
        
        # 出力先を決定
        if args.output is None:
            args.output = f"{title}.txt"
        
        # ファイルに書き込み
        with open(args.output, 'w', encoding='utf-8') as f:
            # ヘッダーを書き込み
            f.write(f"{title}\n{author}\n\n\n")
            
            # 各エピソードを処理
            for i, episode in enumerate(episodes, 1):
                print(f"Processing episode {i}/{len(episodes)}: {episode['title']}", file=sys.stderr)
                
                # ローカルファイルの場合は、エピソードページもローカルファイルとして扱う
                episode_file = f"ep{i}.html"
                if os.path.isfile(episode_file):
                    with open(episode_file, 'r', encoding='utf-8') as ep_f:
                        episode_html = ep_f.read()
                    content = downloader.extract_episode_content(episode_html)
                    formatted = downloader.format_episode(episode['title'], content)
                    f.write(formatted)
        
        print(f"Processing completed: {args.output}", file=sys.stderr)
    else:
        success = downloader.download_work(args.url, args.output)
        
        if not success:
            sys.exit(1)

if __name__ == '__main__':
    main() 