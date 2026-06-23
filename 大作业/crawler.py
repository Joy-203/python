import requests
from bs4 import BeautifulSoup
import random


def fetch_news_from_multiple():
    """从多个来源爬取新闻，合并去重"""
    all_titles = set()  # 用集合自动去重

    # 1. 百度热搜
    try:
        url = 'https://top.baidu.com/board?tab=realtime'
        headers = {'User-Agent': 'Mozilla/5.0'}
        resp = requests.get(url, headers=headers, timeout=5)
        resp.encoding = 'utf-8'
        soup = BeautifulSoup(resp.text, 'html.parser')
        for item in soup.select('.c-single-text-ellipsis'):
            text = item.get_text().strip()
            if text and len(text) > 4:
                all_titles.add(text)
    except:
        pass

    # 2. 知乎热榜
    try:
        url = 'https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total?limit=10'
        headers = {'User-Agent': 'Mozilla/5.0'}
        resp = requests.get(url, headers=headers, timeout=5)
        data = resp.json()
        for item in data.get('data', []):
            title = item.get('target', {}).get('title', '')
            if title and len(title) > 4:
                all_titles.add(title)
    except:
        pass



    # 转换成列表并随机打乱，增加新鲜感
    titles = list(all_titles)
    random.shuffle(titles)
    return titles[:30]  # 最多取30条





# 为保持兼容，原函数名可保留
def fetch_news_from_baidu():
    return fetch_news_from_multiple()