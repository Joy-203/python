# crawler.py
import requests
from bs4 import BeautifulSoup
import random


def fetch_news_from_baidu():
    """
    爬取百度热搜前10条标题
    返回: list of strings
    """
    url = 'https://top.baidu.com/board?tab=realtime'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    try:
        resp = requests.get(url, headers=headers, timeout=5)
        resp.encoding = 'utf-8'
        soup = BeautifulSoup(resp.text, 'html.parser')

        titles = []
        # 百度热搜的标题通常在 class="c-single-text-ellipsis" 的 div 里
        for item in soup.select('.c-single-text-ellipsis'):
            text = item.get_text().strip()
            if text and len(text) > 4:
                titles.append(text)

        # 如果爬不到（防反爬），返回备用假新闻，保证程序不崩溃
        if not titles:
            return get_fallback_news()

        return titles[:10]  # 最多取10条
    except Exception as e:
        print(f"爬虫出错: {e}，启用备用数据")
        return get_fallback_news()


def get_fallback_news():
    """备用假新闻（防止网络失败时程序空转）"""
    pool = [
        "国务院发布稳经济一揽子政策措施",
        "全国多地气温突破历史同期极值",
        "国际油价大幅下跌波及国内市场",
        "华为发布新一代麒麟芯片引发关注",
        "多地调整房地产限购政策",
        "神舟十九号载人飞船成功发射",
        "全球首例AI医疗诊断获重大突破",
        "教育部部署2026年高考招生工作"
    ]
    return random.sample(pool, 5)