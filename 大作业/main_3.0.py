import tkinter as tk
import random
import math
from crawler import fetch_news_from_baidu
from config import GOOD_WORDS, BAD_WORDS  # 引入本地词库
from logger import log_feed
from baidu_sentiment import analyze_sentiment
from tkinter import ttk, messagebox
from tkinter import simpledialog  # 引入 Tkinter 的标准输入弹窗


class NewsPet:
    def __init__(self, master):
        self.master = master
        master.title("🐾 像素新闻兽")
        master.geometry('500x720')
        master.config(bg='#2d3436')

        # 核心状态字典
        self.state = {
            "hp": 80,
            "mood": "happy",
            "name": "像素新闻兽"
        }

        # 【新增逻辑】在游戏启动时，弹窗邀请用户输入自定义名字
        # text_input 会接收用户的输入，如果用户直接关掉弹窗，则使用默认名字
        user_name = simpledialog.askstring("🔮 契约缔结", "给你的像素新闻兽起一个独特的名字吧：", parent=master)
        if user_name and user_name.strip():
            self.state["name"] = user_name.strip()

        # 新闻投喂记录集合
        self.seen_news = set()

        # ----- 动画状态变量 -----
        self.breath_scale = 1.0
        self.breath_direction = 1
        self.is_blinking = False

        # 【新增状态】当前正在吃什么食物 none / donut / bitter_gourd
        self.current_food = "none"
        self.food_timer = 0

        # GUI 布局
        self.info_label = tk.Label(
            master,
            text=f"【{self.state['name']}】 ❤️ {self.state['hp']}/100  🥰 快乐",
            font=('微软雅黑', 14, 'bold'),
            bg='#2d3436',
            fg='#dfe6e9'
        )
        self.info_label.pack(pady=8)

        # 边框换成更有像素感/复古感的颜色
        self.canvas = tk.Canvas(master, width=450, height=420, bg='#1e272e',
                                highlightthickness=3, highlightbackground='#00d2d3')
        self.canvas.pack(pady=5)

        self.news_display = tk.Label(
            master,
            text="📰 等待投喂真实新闻... 别让我饿死或抑郁哦！",
            font=('微软雅黑', 12),
            bg='#2d3436',
            fg='#b2bec3',
            wraplength=420,
            pady=8
        )
        self.news_display.pack(pady=5)

        self.count_label = tk.Label(
            master,
            text="📖 已看 0 条新闻",
            font=('微软雅黑', 10),
            bg='#2d3436',
            fg='#b2bec3'
        )
        self.count_label.pack(pady=2)

        # 按钮网格化排布，比单纯横着排更好看，防止挤出屏幕
        btn_frame1 = tk.Frame(master, bg='#2d3436')
        btn_frame1.pack(pady=5)
        btn_frame2 = tk.Frame(master, bg='#2d3436')
        btn_frame2.pack(pady=5)

        tk.Button(btn_frame1, text="🍕 投喂真实新闻", command=self.feed_news, bg='#00b894', fg='white',
                  font=('微软雅黑', 12, 'bold'), width=15).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame1, text="⏰ 消耗10点体力", command=self.tick_down, bg='#fdcb6e', fg='#2d3436',
                  font=('微软雅黑', 12, 'bold'), width=15).pack(side=tk.LEFT, padx=10)

        tk.Button(btn_frame2, text="🔄 刷新新闻源", command=self.refresh_news, bg='#74b9ff', fg='#2d3436',
                  font=('微软雅黑', 11), width=10).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame2, text="📊 查看历史记录", command=self.show_history, bg='#a29bfe', fg='white',
                  font=('微软雅黑', 11), width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame2, text="🔄 重置宠物", command=self.reset_pet, bg='#e17055', fg='white',
                  font=('微软雅黑', 11), width=10).pack(side=tk.LEFT, padx=5)

        self.draw_cat()
        self.breath_loop()
        self.blink_loop()
        self.auto_tick()

    def draw_cat(self):
        """绘制像素/卡通怪兽，体积与 HP 深度绑定"""
        self.canvas.delete("all")

        hp = self.state["hp"]

        # 【核心改动】基础体型系数取决于 HP，实现“吃好新闻变大，吃坏新闻变小”
        # HP=100 时基础系数 1.2，HP=10 时基础系数 0.7
        base_size_scale = 0.6 + (hp / 200.0)

        # 融合呼吸动画的最终缩放比
        scale = self.breath_scale * base_size_scale

        # 根据血量改变颜色和表情
        if hp >= 70:
            body_color = "#ff7675"  # 元气红
            cheek_color = "#ffb8b8"
            mouth_style = "happy"
            self.state["mood"] = "happy"
        elif hp >= 30:
            body_color = "#fdcb6e"  # 咸鱼黄
            cheek_color = "#ffeaa7"
            mouth_style = "neutral"
            self.state["mood"] = "neutral"
        else:
            body_color = "#74b9ff"  # 忧郁蓝
            cheek_color = "#a29bfe"
            mouth_style = "sad"
            self.state["mood"] = "sad"

        # 核心坐标
        x, y = 225, 230

        # ---- 1. 绘制怪兽身体（带尺寸联动） ----
        self.canvas.create_oval(
            x - 80 * scale, y - 70 * scale,
            x + 80 * scale, y + 80 * scale,
            fill=body_color, outline='#dfe6e9', width=3, tags="cat"
        )

        # ---- 2. 恶魔小角（代替原本的普通耳朵，更有怪兽感） ----
        self.canvas.create_polygon(
            x - 50 * scale, y - 55 * scale,
            x - 65 * scale, y - 90 * scale,
            x - 30 * scale, y - 65 * scale,
            fill='#6c5ce7', outline='#dfe6e9', width=2, tags="cat"
        )
        self.canvas.create_polygon(
            x + 50 * scale, y - 55 * scale,
            x + 65 * scale, y - 90 * scale,
            x + 30 * scale, y - 65 * scale,
            fill='#6c5ce7', outline='#dfe6e9', width=2, tags="cat"
        )

        # ---- 3. 眼睛绘制 ----
        eye_w = 20 * base_size_scale
        if not self.is_blinking:
            if mouth_style == "happy":  # 高兴时是萌萌的小圆眼
                self.canvas.create_oval(x - 35, y - 15, x - 35 + eye_w, y - 15 + eye_w, fill='#ffffff', outline="")
                self.canvas.create_oval(x - 31, y - 11, x - 35 + eye_w, y - 15 + eye_w, fill='#000000', outline="")
                self.canvas.create_oval(x + 35 - eye_w, y - 15, x + 35, y - 15 + eye_w, fill='#ffffff', outline="")
                self.canvas.create_oval(x + 31 - eye_w, y - 11, x + 35, y - 15 + eye_w, fill='#000000', outline="")
            elif mouth_style == "neutral":  # 普通时是死鱼眼
                self.canvas.create_rectangle(x - 35, y - 10, x - 15, y - 2, fill='#ffffff', outline="#dfe6e9")
                self.canvas.create_rectangle(x + 15, y - 10, x + 35, y - 2, fill='#ffffff', outline="#dfe6e9")
            else:  # 难过时是 >_< 像素眼
                self.canvas.create_line(x - 35, y - 15, x - 20, y - 5, fill='white', width=4)
                self.canvas.create_line(x - 35, y - 5, x - 20, y - 15, fill='white', width=4)
                self.canvas.create_line(x + 20, y - 15, x + 35, y - 5, fill='white', width=4)
                self.canvas.create_line(x + 20, y - 5, x + 35, y - 15, fill='white', width=4)
        else:
            # 眨眼
            self.canvas.create_line(x - 35, y - 10, x - 15, y - 10, fill='white', width=3)
            self.canvas.create_line(x + 15, y - 10, x + 35, y - 10, fill='white', width=3)

        # ---- 4. 腮红 ----
        self.canvas.create_oval(x - 55 * scale, y + 15, x - 35 * scale, y + 30, fill=cheek_color, outline='')
        self.canvas.create_oval(x + 35 * scale, y + 15, x + 55 * scale, y + 30, fill=cheek_color, outline='')

        # ---- 5. 嘴巴 ----
        if mouth_style == "happy":
            self.canvas.create_arc(x - 20, y + 10, x + 20, y + 35, start=180, extent=180, fill='#ff7675',
                                   outline='white', width=2)
        elif mouth_style == "neutral":
            self.canvas.create_line(x - 15, y + 20, x + 15, y + 20, fill='white', width=3)
        else:
            self.canvas.create_arc(x - 15, y + 15, x + 15, y + 35, start=0, extent=180, style='arc', outline='white',
                                   width=3)
            # 掉眼泪动画
            self.canvas.create_oval(x - 45, y + 25, x - 38, y + 45, fill='#00cec9', outline='')
            self.canvas.create_oval(x + 38, y + 25, x + 45, y + 45, fill='#00cec9', outline='')

        # ---- 【核心新增】绘制投喂的食物（甜甜圈 or 苦瓜） ----
        if self.current_food == "donut":
            # 绘制甜甜圈（粉色圆圈 + 中间镂空 + 糖霜点缀）
            fx, fy = x, y + 110
            self.canvas.create_oval(fx - 30, fy - 30, fx + 30, fy + 30, fill='#e84393', outline='#fdcb6e', width=3)
            self.canvas.create_oval(fx - 10, fy - 10, fx + 10, fy + 10, fill='#1e272e', outline='')  # 中间空心
            # 糖霜碎屑
            self.canvas.create_cyan = self.canvas.create_rectangle(fx - 15, fy - 18, fx - 10, fy - 14, fill='#00cec9',
                                                                   outline='')
            self.canvas.create_cyan = self.canvas.create_rectangle(fx + 12, fy + 10, fx + 17, fy + 14, fill='#ffeaa7',
                                                                   outline='')
            self.canvas.create_text(fx, fy - 45, text="🍩 投喂甜甜圈！HP大涨！", fill='#00b894',
                                    font=('微软雅黑', 10, 'bold'))

        elif self.current_food == "bitter_gourd":
            # 绘制苦瓜（绿色长椭圆 + 纹理）
            fx, fy = x, y + 110
            self.canvas.create_oval(fx - 45, fy - 15, fx + 45, fy + 15, fill='#26de81', outline='#20bf6b', width=2)
            # 苦瓜的小刺纹理
            self.canvas.create_line(fx - 20, fy - 5, fx - 10, fy - 5, fill='#20bf6b', width=3)
            self.canvas.create_line(fx + 5, fy + 5, fx + 20, fy + 5, fill='#20bf6b', width=3)
            self.canvas.create_text(fx, fy - 45, text="🥒 误喂苦瓜！怪兽自闭中...", fill='#d63031',
                                    font=('微软雅黑', 10, 'bold'))

        # 更新顶部状态标签
        mood_icon = {"happy": "🥰 极度兴奋", "neutral": "😐 情绪稳定", "sad": "🥺 极度自闭"}
        self.info_label.config(
            text=f"【{self.state['name']}】 体型:{hp}%  ❤️ HP: {hp}/100  {mood_icon[self.state['mood']]}"
        )

    def feed_news(self):
        """双引擎情感分析：本地关键词集合校验 + 百度AI兜底"""
        news_list = fetch_news_from_baidu()
        if not news_list:
            self.news_display.config(text="❌ 没爬取到新闻，网络开小差了，再试一次吧！")
            return

        news = None
        for item in news_list:
            if item not in self.seen_news:
                news = item
                break

        if news is None:
            self.news_display.config(text="⏳ 这一批新闻都吃过了！点击“刷新新闻源”换换口味！")
            return

        self.seen_news.add(news)

        # ---- 【优化】双引擎情感分析机制 ----
        sentiment = "neutral"
        confidence = 1.0
        by_engine = "本地词库"

        # 1. 先过本地集合匹配 (扣住 config.py 的考点)
        good_hits = sum(1 for word in GOOD_WORDS if word in news)
        bad_hits = sum(1 for word in BAD_WORDS if word in news)

        if good_hits > bad_hits:
            sentiment = "positive"
            confidence = 0.9 + (good_hits * 0.02)
        elif bad_hits > good_hits:
            sentiment = "negative"
            confidence = 0.9 + (bad_hits * 0.02)
        else:
            # 2. 如果本地无法确定，交由百度AI兜底分析
            sentiment, confidence = analyze_sentiment(news)
            by_engine = "百度AI"

        # ---- 根据分析结果触发对应的食物和HP增减 ----
        if sentiment == "positive":
            add_hp = random.randint(10, 20)  # 调大变化幅度，让体型变化明显
            self.state["hp"] = min(100, self.state["hp"] + add_hp)
            hp_change = f"+{add_hp}"
            good_score = int(confidence * 10)
            bad_score = 0
            total = good_score

            self.current_food = "donut"  # 触发甜甜圈
            self.news_display.config(text=f"📰 {news}\n(✨ [{by_engine}]判定为正面 🍩 喂食甜甜圈！ HP {hp_change})")

        elif sentiment == "negative":
            sub_hp = random.randint(10, 20)
            self.state["hp"] = max(0, self.state["hp"] - sub_hp)
            hp_change = f"-{sub_hp}"
            good_score = 0
            bad_score = int(confidence * 10)
            total = -bad_score

            self.current_food = "bitter_gourd"  # 触发苦瓜
            self.news_display.config(text=f"📰 {news}\n(💥 [{by_engine}]判定为负面 🥒 强行塞了苦瓜！ HP {hp_change})")

        else:
            hp_change = "0"
            good_score = 0
            bad_score = 0
            total = 0
            self.current_food = "none"
            self.news_display.config(text=f"📰 {news}\n(😐 [{by_engine}]判定为中性，怪兽闻了闻走开了...)")

        # 开启食物消失倒计时（2秒后食物在画布上消失）
        self.food_timer = self.master.after(2000, self.clear_food)

        # 写入日志
        try:
            log_feed(news, good_score, bad_score, total, hp_change, self.state["hp"])
        except Exception as e:
            print(f"Excel写入失败: {e}")

        self.count_label.config(text=f"📖 已看 {len(self.seen_news)} 条新闻")
        self.draw_cat()

    def clear_food(self):
        """食物淡出动画"""
        self.current_food = "none"
        self.draw_cat()

    def lighten_color(self, hex_color, percent):
        hex_color = hex_color.lstrip('#')
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        return f'#{min(255, r + percent):02x}{min(255, g + percent):02x}{min(255, b + percent):02x}'

    def breath_loop(self):
        self.breath_scale += 0.005 * self.breath_direction
        if self.breath_scale > 1.03 or self.breath_scale < 0.97:
            self.breath_direction *= -1
        self.draw_cat()
        self.master.after(100, self.breath_loop)

    def blink_loop(self):
        if not self.is_blinking:
            self.is_blinking = True
            self.draw_cat()
            self.master.after(150, self.open_eye)

    def open_eye(self):
        self.is_blinking = False
        self.draw_cat()
        self.master.after(random.randint(2000, 5000), self.blink_loop)

    def tick_down(self):
        self.state["hp"] = max(0, self.state["hp"] - 10)
        self.news_display.config(text="⏰ 进行了剧烈运动，消耗了 10 点体力...")
        self.draw_cat()

    def reset_pet(self):
        self.state["hp"] = 80
        self.seen_news.clear()
        self.current_food = "none"
        self.news_display.config(text="🔄 成功复活！快去搜集好消息投喂我吧！")
        self.draw_cat()

    def auto_tick(self):
        """自动掉血逻辑"""
        if self.state["hp"] > 0:
            self.state["hp"] = max(0, self.state["hp"] - 1)
            self.draw_cat()
            if self.state["hp"] == 0:
                messagebox.showwarning("警告",
                                       "😱 你的小怪兽由于长期摄入负能量或饥饿，已经饿死寿终正寝了！请点击重置状态复活。")
        self.master.after(4000, self.auto_tick)

    def refresh_news(self):
        self.seen_news.clear()
        self.news_display.config(text="🔄 新闻缓存已彻底清空，开始重新搜罗世界各地的消息！")

    def show_history(self):
        import os
        log_file = 'feed_log.xlsx'
        if not os.path.exists(log_file):
            messagebox.showinfo("提示", "目前没有任何投喂历史，快去喂食吧！")
            return

        import openpyxl
        wb = openpyxl.load_workbook(log_file)
        ws = wb.active

        history_win = tk.Toplevel(self.master)
        history_win.title("📊 电子宠物投喂成长日志")
        history_win.geometry("750x440")
        history_win.config(bg='#2d3436')

        # 【修复核心】：columns 内部ID 和下面 headers 文本完全保持一致
        headers = ["时间", "新闻标题", "积极词数", "消极词数", "情绪总分", "HP变化", "当前HP"]
        widths = [140, 260, 60, 60, 60, 70, 70]

        tree = ttk.Treeview(history_win, columns=headers, show="headings")

        for h, w in zip(headers, widths):
            tree.heading(h, text=h)
            tree.column(h, width=w)

        scrollbar = ttk.Scrollbar(history_win, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10)

        # 填充数据（跳过表头）
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is None: continue
            tree.insert("", tk.END, values=[str(c) if c is not None else "" for c in row])

        tk.Label(history_win, text=f"📊 累计留下 {len(tree.get_children())} 条饲养羁绊", font=('微软雅黑', 11),
                 bg='#2d3436', fg='#dfe6e9').pack(pady=5)


if __name__ == '__main__':
    root = tk.Tk()
    app = NewsPet(root)
    root.mainloop()