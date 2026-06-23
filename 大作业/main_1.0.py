import tkinter as tk
import random
import math

class NewsPet:
    def __init__(self, master):
        self.master = master
        master.title("🐾 新闻兽饲养计划")
        master.geometry('500x680')
        master.config(bg='#2d3436')

        # 核心状态字典
        self.state = {
            "hp": 80,
            "mood": "happy",
            "name": "小团子"
        }

        # 新闻投喂记录集合
        self.seen_news = set()

        # 动画状态变量
        self.breath_scale = 1.0          # 呼吸缩放
        self.breath_direction = 1        # 1放大 -1缩小
        self.is_blinking = False         # 是否闭眼
        self.tail_direction = 1          # 摆动方向

        # GUI 布局
        self.info_label = tk.Label(
            master,
            text=f"【{self.state['name']}】 ❤️ {self.state['hp']}/100  🥰 快乐",
            font=('微软雅黑', 18, 'bold'),
            bg='#2d3436',
            fg='#dfe6e9'
        )
        self.info_label.pack(pady=15)

        self.canvas = tk.Canvas(master, width=450, height=420, bg='#f8f9fa',
                                highlightthickness=2, highlightbackground='#00b894')
        self.canvas.pack(pady=10)

        self.news_display = tk.Label(
            master,
            text="📰 等待投喂...",
            font=('微软雅黑', 12),
            bg='#2d3436',
            fg='#b2bec3',
            wraplength=420,
            pady=8
        )
        self.news_display.pack(pady=8)

        btn_frame = tk.Frame(master, bg='#2d3436')
        btn_frame.pack(pady=15)

        tk.Button(
            btn_frame,
            text="🍕 投喂新闻",
            command=self.feed_news,
            bg='#00b894',
            fg='white',
            font=('微软雅黑', 14, 'bold'),
            padx=25,
            pady=8,
            relief=tk.RAISED,
            bd=3
        ).pack(side=tk.LEFT, padx=12)

        tk.Button(
            btn_frame,
            text="⏰ 模拟消耗",
            command=self.tick_down,
            bg='#fdcb6e',
            fg='#2d3436',
            font=('微软雅黑', 14, 'bold'),
            padx=25,
            pady=8,
            relief=tk.RAISED,
            bd=3
        ).pack(side=tk.LEFT, padx=12)

        tk.Button(
            btn_frame,
            text="🔄 重置状态",
            command=self.reset_pet,
            bg='#e17055',
            fg='white',
            font=('微软雅黑', 14, 'bold'),
            padx=25,
            pady=8,
            relief=tk.RAISED,
            bd=3
        ).pack(side=tk.LEFT, padx=12)

        # 初始化绘制
        self.draw_cat()

        # 启动所有动画循环和自动掉血
        self.breath_loop()
        self.blink_loop()
        self.auto_tick()

    # 绘制函数
    def draw_cat(self):
        self.canvas.delete("all") #清空画布

        hp = self.state["hp"] #读取当前血量
        # 根据血量决定外观参数
        if hp >= 70:
            body_color = "#FFD1DC"      # 淡粉（原来是 #FF9AA2）
            ear_color = "#FFE4E1"       # 浅粉红（原来是 #FFB7C5）
            cheek_color = "#FFF0F5"     # 薰衣草淡粉（原来是 #FFD6E0）
            eye_scale = 0.8
            mouth_style = "happy"
            accessory = "star"
            self.state["mood"] = "happy"
        elif hp >= 30:
            body_color = "#FFFACD"  # 柠檬绸淡黄（原 #FFF380）
            ear_color = "#FFFFF0"  # 象牙白（原 #FFFFBE）
            cheek_color = "#FFF5EE"  # 贝壳粉（原 #FFE0B2）
            eye_scale = 0.8
            mouth_style = "neutral"
            accessory = "bow"
            self.state["mood"] = "neutral"
        else:
            body_color = "#D4F0FF"  # 极浅天蓝（原 #B4E1FF）
            ear_color = "#E6F7FF"  # 几乎白色的蓝（原 #D0E8FF）
            cheek_color = "#E0F7FA"  # 极浅水绿（原 #C8E6C9）
            eye_scale = 0.8
            mouth_style = "sad"
            accessory = "tear"
            self.state["mood"] = "sad"

        x, y = 225, 220
        scale = self.breath_scale  # 呼吸缩放

        # ---- 身体（带呼吸效果） ----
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

        # ---- 耳朵（左耳圆弧，右耳多边形） ----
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

        # ---- 眼睛（带眨眼控制） ----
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
            # ---- 睁眼：画瞳孔和高光 ----
            pupil_size = int(eye_size * 0.6)
            # 左瞳孔
            self.canvas.create_oval(
                x - 50 + (eye_size - pupil_size) // 2,
                y - 30 + (eye_size - pupil_size) // 2,
                x - 50 + (eye_size + pupil_size) // 2,
                y - 30 + (eye_size + pupil_size) // 2,
                fill='#2d3436', tags="cat"
            )
            self.canvas.create_oval(
                x - 45, y - 25, x - 38, y - 18,
                fill='white', outline='', tags="cat"
            )
            # 右瞳孔
            self.canvas.create_oval(
                x + 50 - (eye_size + pupil_size) // 2,
                y - 30 + (eye_size - pupil_size) // 2,
                x + 50 - (eye_size - pupil_size) // 2,
                y - 30 + (eye_size + pupil_size) // 2,
                fill='#2d3436', tags="cat"
            )
            self.canvas.create_oval(
                x + 38, y - 25, x + 45, y - 18,
                fill='white', outline='', tags="cat"
            )
        else:
            # ---- 闭眼：画一条向下弯的弧线（微笑状） ----
            self.canvas.create_arc(
                x - 50, y - 30, x - 50 + eye_size, y - 30 + eye_size,
                start=0, extent=180, style='arc', outline='#2d3436', width=3, tags="cat"
            )
            self.canvas.create_arc(
                x + 50 - eye_size, y - 30, x + 50, y - 30 + eye_size,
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

        # ---- 嘴巴 ----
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
        # ---- 装饰 ----
        if accessory == "star":
            bx, by = x, y - head_r - 20 * scale
            outer_r = 20 * scale  # 外顶点半径
            inner_r = 8 * scale  # 内凹点半径
            points = []
            for i in range(10):
                angle = math.radians(-90 + i * 36)  # 从顶部开始，每36度一个点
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


        # 更新状态标签
        mood_icon = {"happy": "🥰", "neutral": "😺", "sad": "🥺"}
        self.info_label.config(
            text=f"【{self.state['name']}】 ❤️ {self.state['hp']}/100  {mood_icon[self.state['mood']]} {self.state['mood']}"
        )

    # ==================== 辅助函数 ====================
    def lighten_color(self, hex_color, percent):
        hex_color = hex_color.lstrip('#')
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        r = min(255, r + percent)
        g = min(255, g + percent)
        b = min(255, b + percent)
        return f'#{r:02x}{g:02x}{b:02x}'

    # ==================== 动画循环 ====================
    def breath_loop(self):
        """呼吸：身体缩放"""
        self.breath_scale += 0.005 * self.breath_direction
        if self.breath_scale > 1.05:
            self.breath_scale = 1.05
            self.breath_direction = -1
        elif self.breath_scale < 0.95:
            self.breath_scale = 0.95
            self.breath_direction = 1
        self.draw_cat()
        self.master.after(100, self.breath_loop)

    def blink_loop(self):
        """随机眨眼（第一次延时2~5秒后触发，之后循环）"""
        if not self.is_blinking:
            self.is_blinking = True
            self.draw_cat()
            self.master.after(150, self.open_eye)
        # 不在这里递归，而在 open_eye 中再次调用

    def open_eye(self):
        self.is_blinking = False
        self.draw_cat()
        delay = random.randint(2000, 5000)
        self.master.after(delay, self.blink_loop)


    # ==================== 交互逻辑 ====================
    def feed_news(self):
        fake_news_pool = [
            "人工智能突破：AI首次通过图灵测试",
            "本地油价今日大幅下调，每升降0.3元",
            "全球气温再创新高，冰川融化加速",
            "某科技公司发布新一代智能手机",
            "城市马拉松比赛因暴雨紧急取消",
            "研究发现：每天喝咖啡可降低患病风险",
            "股市震荡下跌，投资者恐慌情绪蔓延",
            "知名歌手宣布世界巡回演唱会"
        ]
        news = random.choice(fake_news_pool)
        if news in self.seen_news:
            self.news_display.config(text=f"⏳ 这新闻看过了！换一条吧...")
            return
        self.seen_news.add(news)

        score = random.randint(1, 10)
        if score > 4:
            add_hp = random.randint(10, 20)
            self.state["hp"] = min(100, self.state["hp"] + add_hp)
            self.news_display.config(text=f"📰 {news} (✅ +{add_hp} HP，好新闻！)")
        else:
            sub_hp = random.randint(5, 15)
            self.state["hp"] = max(0, self.state["hp"] - sub_hp)
            self.news_display.config(text=f"📰 {news} (❌ -{sub_hp} HP，坏消息...)")
        self.draw_cat()

    def tick_down(self):
        self.state["hp"] = max(0, self.state["hp"] - 10)
        self.news_display.config(text="⏰ 消耗了10点体力...")
        self.draw_cat()

    def reset_pet(self):
        self.state["hp"] = 80
        self.seen_news.clear()
        self.news_display.config(text="🔄 已重置！来投喂点新闻吧")
        self.draw_cat()

    def auto_tick(self):
        if self.state["hp"] > 0:
            self.state["hp"] = max(0, self.state["hp"] - 1)
            self.draw_cat()
        self.master.after(3000, self.auto_tick)


if __name__ == '__main__':
    root = tk.Tk()
    app = NewsPet(root)
    root.mainloop()