# baidu_sentiment.py
from aip import AipNlp

# 百度AI密钥
APP_ID = '123775753'
API_KEY = 'FWJtRkzpfMN0ayVl05Vc967A'
SECRET_KEY = 'I2ntiQGGm8k1hwZkfyS8Lpo3zlm0hQ8O'

# 初始化客户端
client = AipNlp(APP_ID, API_KEY, SECRET_KEY)


def analyze_sentiment(text):
    """调用百度API进行情感分析，返回情感极性"""
    try:
        # 调用百度情感分析接口
        result = client.sentimentClassify(text)

        # 解析结果
        if 'items' in result and len(result['items']) > 0:
            item = result['items'][0]
            sentiment = item['sentiment']  # 0:负向, 1:中性, 2:正向
            confidence = item['confidence']  # 置信度

            # 结果格式转换
            if sentiment == 2:
                return "positive", confidence
            elif sentiment == 0:
                return "negative", confidence
            else:
                return "neutral", confidence
        else:
            print(f"API返回异常: {result}")
            return "neutral", 0.0
    except Exception as e:
        print(f"调用百度情感分析API出错: {e}")
        # 出错时返回中性，保证程序不崩溃
        return "neutral", 0.0


# 测试代码
if __name__ == '__main__':
    test_text = "中国男篮击败澳大利亚，取得了一场振奋人心的胜利！"
    sentiment, conf = analyze_sentiment(test_text)
    print(f"文本: {test_text}")
    print(f"情感: {sentiment}, 置信度: {conf}")