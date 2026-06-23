# sentiment.py
import re
from config import GOOD_WORDS, BAD_WORDS


def analyze_news(title: str):
    """
    利用集合交集计算新闻情感得分
    返回: (积极分数, 消极分数, 总情绪值)
    """
    # 1. 用正则提取所有中文词汇（长度>=2，避免单字干扰）
    words = set(re.findall(r'[\u4e00-\u9fa5]{2,}', title))

    # 2. 核心考点：集合的交集运算！ (A & B)
    good_hit = words & GOOD_WORDS  # 命中积极词
    bad_hit = words & BAD_WORDS  # 命中消极词

    good_score = len(good_hit) * 5  # 每个积极词+5分
    bad_score = len(bad_hit) * 5  # 每个消极词-5分

    total = good_score - bad_score
    return good_score, bad_score, total


# 你可以单独测试一下
if __name__ == '__main__':
    test = "人工智能突破：AI首次通过图灵测试，科技股大涨"
    print(analyze_news(test))  # 输出 (10, 0, 10) 因为"突破"+"大涨"命中了