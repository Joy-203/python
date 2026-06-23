import tkinter as tk
import random
import math
from crawler import fetch_news_from_baidu
from config import GOOD_WORDS, BAD_WORDS  # 引入本地词库
from logger import log_feed
from baidu_sentiment import analyze_sentiment
from tkinter import ttk, messagebox, simpledialog
import threading

class NewsPet:
    def __init__(self, master):
        self.master = master
        master.title("🐾 新闻兽饲养计划 · 会动的卡通喵")
        master.geometry('500(' + str(720) + ')' if hasattr(self, 'current_food') else '500x720')
        master.geometry('500x720')
        master.config(bg='#2d3436')

        # 核心状态字典
        self.state = {
            "hp": 80,
            "mood": "happy",
            "name": "小团子"
        }

        # 【保留3.0好玩机制】开局自定义起名
        user_name = simpledialog.askstring("🔮 契约缔结", "给你的可爱猫咪起一个独特的名字吧：", parent=master)
        if user_name and user_name.strip():
            self.state["name"] = user_name.strip()

        # 新闻投喂记录集合
        self.seen_news = set()

        # ----- 动画状态变量 -----
        self.breath_scale = 1.0  # 呼吸缩放
        self.breath_direction = 1  # 1放大 -1缩小
        self.is_blinking = False  # 是否闭眼

        # 【保留3.0动态食物机制】当前正在吃什么食物 none / donut / bitter_gourd
        self.current_food = "none"
        self.food_timer = 0

        # GUI 布局
        self.info_label = tk.Label(
            master,
            text=f"【{self.state['name']}】 ❤️ {self.state['hp']}/100  🥰 快乐",
            font=('微软雅黑', 16, 'bold'),
            bg='#2d3436',
            fg='#dfe6e9'
        )
        self.info_label.pack(pady=10)

        # 恢复 2.0 舒适的画布边框与底色，拒绝死板的黑底
        self.canvas = tk.Canvas(master, width=450, height=420, bg='#f8f9fa',
                                highlightthickness=2, highlightbackground='#00b894')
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

        # 采用 3.0 的网格化按钮排布，防止界面挤出屏幕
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

        # 初始化绘制
        self.draw_cat()

        # 启动所有动画循环和自动掉血
        self.breath_loop()
        self.blink_loop()
        self.auto_tick()

    # ==================== 绘制函数（纯正2.0可爱猫咪风） ====================
    def draw_cat(self):
        """绘制2.0版Q版卡通猫，融合3.0的体型联动与食物掉落"""
        self.canvas.delete("all")

        hp = self.state["hp"]

        # 【体型深度绑定】让 2.0 的猫咪也能随着 HP 微微变胖或瘦弱
        base_size_scale = 0.85 + (hp / 400.0)  # 波动更温和，确保猫咪永远圆润可爱
        scale = self.breath_scale * base_size_scale

        # 恢复 2.0 软萌高颜值的粉嫩皮肤系统
        if hp >= 70:
            body_color = "#FFD1DC"  # 淡粉
            ear_color = "#FFE4E1"  # 浅粉红
            cheek_color = "#FFF0F5"  # 薰衣草淡粉
            eye_scale = 0.8
            mouth_style = "happy"
            accessory = "star"
            self.state["mood"] = "happy"
        elif hp >= 30:
            body_color = "#FFFACD"  # 柠檬绸淡黄
            ear_color = "#FFFFF0"  # 象牙白
            cheek_color = "#FFF5EE"  # 贝壳粉
            eye_scale = 0.8
            mouth_style = "neutral"
            accessory = "bow"
            self.state["mood"] = "neutral"
        else:
            body_color = "#D4F0FF"  # 极浅天蓝
            ear_color = "#E6F7FF"  # 几乎白色的蓝
            cheek_color = "#E0F7FA"  # 极浅水绿
            eye_scale = 0.8
            mouth_style = "sad"
            accessory = "tear"
            self.state["mood"] = "sad"

        x, y = 225, 210

        # ---- 身体 ----
        self.canvas.create_oval(
            x - 90 * scale, y - 70 * scale,
            x + 90 * scale, y + 80 * scale,
            fill=body_color, outline='#2d3436', width=4, tags="cat"
        )
        # 身体高光
        self.canvas.create_oval(
            x - 70 * scale, y - 50 * scale,
            x + 10 * scale, y + 20 * scale,
            fill=self.lighten_color(body_color, 30), outline='', tags="cat"
        )

        # ---- 耳朵（左耳圆弧，右耳多边形，还原2.0特色） ----
        # 左耳
        self.canvas.create_arc(
            x - 45 * scale, y - 85 * scale,
            x - 10 * scale, y - 45 * scale,
            start=30, extent=160, fill=body_color, outline='#2d3436', width=4, tags="cat"
        )
        self.canvas.create_arc(
            x - 45 * scale, y - 75 * scale,
            x - 30 * scale, y - 50 * scale,
            start=35, extent=150, fill=ear_color, outline='', tags="cat"
        )
        # 右耳
        self.canvas.create_polygon(
            x + 15 * scale, y - 80 * scale,
            x + 50 * scale, y - 55 * scale,
            x + 38 * scale, y - 40 * scale,
            x + 10 * scale, y - 50 * scale,
            fill=body_color, outline='#2d3436', width=4, tags="cat"
        )
        self.canvas.create_polygon(
            x + 22 * scale, y - 70 * scale,
            x + 44 * scale, y - 52 * scale,
            x + 34 * scale, y - 42 * scale,
            x + 18 * scale, y - 52 * scale,
            fill=ear_color, outline='', tags="cat"
        )

        # ---- 眼睛 ----
        eye_size = int(25 * eye_scale)
        # 左眼白
        self.canvas.create_oval(
            x - 50, y - 30, x - 50 + eye_size, y - 30 + eye_size,
            fill='white', outline='#2d3436', width=3, tags="cat"
        )
        # 右眼白
        self.canvas.create_oval(
            x + 50 - eye_size, y - 30, x + 50, y - 30 + eye_size,
            fill='white', outline='#2d3436', width=3, tags="cat"
        )

        if not self.is_blinking:
            # 睁眼状态
            pupil_size = int(eye_size * 0.6)
            # 左瞳孔
            self.canvas.create_oval(
                x - 48, y - 26, x - 34, y - 12,
                fill='#2d3436', tags="cat"
            )
            self.canvas.create_oval(
                x - 45, y - 25, x - 38, y - 18,
                fill='white', outline='', tags="cat"
            )
            # 右瞳孔
            self.canvas.create_oval(
                x + 34, y - 26, x + 48, y - 12,
                fill='#2d3436', tags="cat"
            )
            self.canvas.create_oval(
                x + 38, y - 25, x + 45, y - 18,
                fill='white', outline='', tags="cat"
            )
        else:
            # 闭眼状态（2.0 经典微笑弯弧眼）
            self.canvas.create_arc(
                x - 50, y - 25, x - 50 + eye_size, y - 25 + eye_size,
                start=0, extent=180, style='arc', outline='#2d3436', width=3, tags="cat"
            )
            self.canvas.create_arc(
                x + 50 - eye_size, y - 25, x + 50, y - 25 + eye_size,
                start=0, extent=180, style='arc', outline='#2d3436', width=3, tags="cat"
            )

        # ---- 腮红 ----
        self.canvas.create_oval(
            x - 75 * scale, y + 10, x - 40 * scale, y + 45,
            fill=cheek_color, outline='', tags="cat"
        )
        self.canvas.create_oval(
            x + 40 * scale, y + 10, x + 75 * scale, y + 45,
            fill=cheek_color, outline='', tags="cat"
        )

        # ---- 嘴巴与泪滴 ----
        if mouth_style == "happy":
            self.canvas.create_arc(
                x - 35, y, x + 35, y + 30,
                start=220, extent=100, style='arc',
                outline='#2d3436', width=4, tags="cat"
            )
        elif mouth_style == "neutral":
            self.canvas.create_line(
                x - 25, y + 30, x + 25, y + 30,
                fill='#2d3436', width=4, tags="cat"
            )
        else:
            self.canvas.create_arc(
                x - 30, y + 5, x + 30, y + 40,
                start=40, extent=100, style='arc',
                outline='#2d3436', width=4, tags="cat"
            )
            tears = [
                (x - 40, y + 20, x - 32, y + 35),
                (x - 45, y + 30, x - 37, y + 45),
                (x + 32, y + 20, x + 40, y + 35),
                (x + 37, y + 30, x + 45, y + 45)
            ]
            for tear in tears:
                self.canvas.create_oval(
                    tear[0], tear[1], tear[2], tear[3],
                    fill='#81D4FA', outline='#81D4FA', tags="cat"
                )

        # ---- 胡须 ----
        for i in range(3):
            self.canvas.create_line(
                x - 60 * scale, y + 10 + i * 8,
                x - 90 * scale, y + 5 + i * 8,
                fill='#636E72', width=3, tags="cat"
            )
            self.canvas.create_line(
                x + 60 * scale, y + 10 + i * 8,
                x + 90 * scale, y + 5 + i * 8,
                fill='#636E72', width=3, tags="cat"
            )

        head_r = 55 * scale
        # ---- 头部装饰 ----
        if accessory == "star":
            bx, by = x, y - head_r - 20 * scale
            outer_r = 20 * scale
            inner_r = 8 * scale
            points = []
            for i in range(10):
                angle = math.radians(-90 + i * 36)
                r = outer_r if i % 2 == 0 else inner_r
                px = bx + r * math.cos(angle)
                py = by + r * math.sin(angle)
                points.extend([px, py])
            self.canvas.create_polygon(points, fill='#FFB6C1', outline='#2d3436', width=2, tags="cat")
        elif accessory == "bow":
            self.canvas.create_polygon(
                x, y - 70, x + 8, y - 55, x + 20, y - 58,
                   x + 12, y - 72, x + 15, y - 85, x, y - 78,
                   x - 15, y - 85, x - 12, y - 72, x - 20, y - 58,
                   x - 8, y - 55, fill='#FFF8DC', outline='#2d3436', width=2, tags="cat"
            )
        else:
            self.canvas.create_oval(
                x - 50, y - 5, x - 35, y + 10,
                fill='#81D4FA', outline='#81D4FA', tags="cat"
            )

        # ---- 爪子 ----
        self.canvas.create_oval(
            x - 60 * scale, y + 60, x - 30 * scale, y + 85,
            fill=body_color, outline='#2d3436', width=2, tags="cat"
        )
        self.canvas.create_oval(
            x + 30 * scale, y + 60, x + 60 * scale, y + 85,
            fill=body_color, outline='#2d3436', width=2, tags="cat"
        )

        # ---- 【融合高精食物绘制】让可爱的2.0猫咪也能吃甜甜圈和苦瓜 ----
        if self.current_food == "donut":
            fx, fy = x, y + 130
            self.canvas.create_oval(fx - 25, fy - 25, fx + 25, fy + 25, fill='#e84393', outline='#fdcb6e', width=3)
            self.canvas.create_oval(fx - 8, fy - 8, fx + 8, fy + 8, fill='#f8f9fa', outline='')  # 镂空
            self.canvas.create_text(fx, fy - 40, text="🍩 投喂甜甜圈！", fill='#00b894', font=('微软雅黑', 10, 'bold'))
        elif self.current_food == "bitter_gourd":
            fx, fy = x, y + 130
            self.canvas.create_oval(fx - 40, fy - 12, fx + 40, fy + 12, fill='#26de81', outline='#20bf6b', width=2)
            self.canvas.create_text(fx, fy - 40, text="🥒 误喂苦瓜！", fill='#d63031', font=('微软雅黑', 10, 'bold'))

        # 更新状态标签
        mood_icon = {"happy": "🥰 快乐", "neutral": "😺 稳定", "sad": "🥺 自闭"}
        self.info_label.config(
            text=f"【{self.state['name']}】 体型: {int(base_size_scale * 100)}%  ❤️ {self.state['hp']}/100  {mood_icon[self.state['mood']]}"
        )

    # ==================== 辅助功能 ====================
    def lighten_color(self, hex_color, percent):
        hex_color = hex_color.lstrip('#')
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        return f'#{min(255, r + percent):02x}{min(255, g + percent):02x}{min(255, b + percent):02x}'

    # ==================== 动画机制 ====================
    def breath_loop(self):
        self.breath_scale += 0.005 * self.breath_direction
        if self.breath_scale > 1.05 or self.breath_scale < 0.95:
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

    # ==================== 核心3.0双引擎交互逻辑 ====================
    def feed_news(self):
        """
        【修改后】主线程只负责UI状态提示，并把耗时任务丢给子线程
        """
        self.news_display.config(text="🔄 正在火速爬取并分析新闻中，喵咪正在期待... 💓")

        # 创建一个子线程来处理网络请求和数据分析，防止阻塞主线程动画
        threading.Thread(target=self._async_feed_job, daemon=True).start()

    def _async_feed_job(self):
        """
        【已修改】纯净版：彻底移除本地词库，100% 交由百度 AI 兜底判定
        """
        news_list = fetch_news_from_baidu()
        if not news_list:
            self.master.after(0, lambda: self.news_display.config(text="❌ 没爬取到新闻，再试一次吧"))
            return

        news = None
        for item in news_list:
            if item not in self.seen_news:
                news = item
                break

        if news is None:
            self.master.after(0, lambda: self.news_display.config(
                text="⏳ 这一批新闻都吃过了！点击“刷新新闻源”换换口味！"))
            return

        self.seen_news.add(news)

        # ---------------- 核心修改点 ----------------
        # 彻底移除本地词库 (good_hits/bad_hits) 的 if-else 干扰
        # 直接强制调用百度 AI 接口
        try:
            sentiment, confidence = analyze_sentiment(news)
            by_engine = "百度AI"
        except Exception as e:
            # 防止网络波动或接口报错导致程序崩溃，做一个安全的降级提示
            self.master.after(0, lambda: self.news_display.config(text=f"💥 百度AI接口调用失败: {e}"))
            return
        # --------------------------------------------

        # 计算完成后，将结果安全地投递回主线程去更新UI和动画
        self.master.after(0, self._update_ui_after_feed, news, sentiment, confidence, by_engine)

    def _update_ui_after_feed(self, news, sentiment, confidence, by_engine):
        """
        【新增】回到主线程，安全地更新宠物状态和绘制
        """
        # 根据判定处理状态及食物
        if sentiment == "positive":
            add_hp = random.randint(10, 20)
            self.state["hp"] = min(100, self.state["hp"] + add_hp)
            hp_change = f"+{add_hp}"
            good_score = int(confidence * 10)
            bad_score = 0
            total = good_score
            self.current_food = "donut"
            self.news_display.config(text=f"📰 {news}\n(✨ [{by_engine}]判定为正面 🍩 喂食甜甜圈！ HP {hp_change})")
        elif sentiment == "negative":
            sub_hp = random.randint(10, 20)
            self.state["hp"] = max(0, self.state["hp"] - sub_hp)
            hp_change = f"-{sub_hp}"
            good_score = 0
            bad_score = int(confidence * 10)
            total = -bad_score
            self.current_food = "bitter_gourd"
            self.news_display.config(text=f"📰 {news}\n(💥 [{by_engine}]判定为负面 🥒 强行塞了苦瓜！ HP {hp_change})")
        else:
            hp_change = "0"
            good_score = 0
            bad_score = 0
            total = 0
            self.current_food = "none"
            self.news_display.config(text=f"📰 {news}\n(😐 [{by_engine}]判定为中性，猫咪走开了...)")

        # 食物消失定时器
        if self.food_timer:
            self.master.after_cancel(self.food_timer)
        self.food_timer = self.master.after(2000, self.clear_food)

        # 日志写入
        try:
            log_feed(news, good_score, bad_score, total, hp_change, self.state["hp"])
        except Exception as e:
            print(f"Excel写入失败: {e}")

        self.count_label.config(text=f"📖 已看 {len(self.seen_news)} 条新闻")
        self.draw_cat()  # 触发平滑的大小和颜色重绘

    def clear_food(self):
        self.current_food = "none"
        self.draw_cat()

    def tick_down(self):
        self.state["hp"] = max(0, self.state["hp"] - 10)
        self.news_display.config(text="⏰ 消耗了 10 点体力...")
        self.draw_cat()

    def reset_pet(self):
        self.state["hp"] = 80
        self.seen_news.clear()
        self.current_food = "none"
        self.news_display.config(text="🔄 已重置！来投喂点新闻吧")
        self.draw_cat()

    def auto_tick(self):
        if self.state["hp"] > 0:
            self.state["hp"] = max(0, self.state["hp"] - 1)
            self.draw_cat()
            if self.state["hp"] == 0:
                messagebox.showwarning("警告",
                                       "😱 你的小猫咪由于长期摄入负能量或饥饿，已经寿终正寝了！请点击重置状态复活。")
        self.master.after(4000, self.auto_tick)

    def refresh_news(self):
        self.seen_news.clear()
        self.news_display.config(text="🔄 新闻缓存已清空，可以重新刷新投喂了！")

    def show_history(self):
        import os, openpyxl
        log_file = 'feed_log.xlsx'
        if not os.path.exists(log_file):
            messagebox.showinfo("提示", "目前没有任何投喂历史，快去喂食吧！")
            return

        wb = openpyxl.load_workbook(log_file)
        ws = wb.active

        history_win = tk.Toplevel(self.master)
        history_win.title("📊 电子宠物投喂成长日志")
        history_win.geometry("750x440")
        history_win.config(bg='#2d3436')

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

        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is None: continue
            tree.insert("", tk.END, values=[str(c) if c is not None else "" for c in row])

        tk.Label(history_win, text=f"📊 累计留下 {len(tree.get_children())} 条饲养羁绊", font=('微软雅黑', 11),
                 bg='#2d3436', fg='#dfe6e9').pack(pady=5)


if __name__ == '__main__':
    root = tk.Tk()
    app = NewsPet(root)
    root.mainloop()