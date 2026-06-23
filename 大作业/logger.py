# logger.py
import openpyxl
from openpyxl import load_workbook
import os
from datetime import datetime

LOG_FILE = 'feed_log.xlsx'


def init_log():
    """如果文件不存在，创建带表头的Excel"""
    if not os.path.exists(LOG_FILE):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "投喂记录"
        headers = ["时间", "新闻标题", "积极词数", "消极词数", "情绪总分", "HP变化", "当前HP"]
        ws.append(headers)
        wb.save(LOG_FILE)


def log_feed(news_title, good_score, bad_score, total_score, hp_change, current_hp):
    """追加一条投喂记录到Excel"""
    init_log()
    wb = load_workbook(LOG_FILE)
    ws = wb.active

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ws.append([now, news_title, good_score, bad_score, total_score, hp_change, current_hp])

    wb.save(LOG_FILE)
    print(f"✅ 已记录到Excel: {news_title[:10]}...")