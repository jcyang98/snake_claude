"""
贪吃蛇游戏 - 使用 Python tkinter 实现
控制：方向键 ↑ ↓ ← → 控制蛇的移动
按 R 键重新开始，按 P 键暂停/继续
"""

import tkinter as tk
import random

# 游戏配置
CELL_SIZE = 20          # 每个格子的大小（像素）
GRID_WIDTH = 30         # 网格宽度（格子数）
GRID_HEIGHT = 20        # 网格高度（格子数）
INITIAL_SPEED = 150     # 初始速度（毫秒），数值越小越快
SPEED_INCREMENT = 3     # 每吃一个食物加速的毫秒数
MIN_SPEED = 60          # 最快速度

# 颜色配置
BG_COLOR = "#1a1a2e"
SNAKE_HEAD_COLOR = "#00ff88"
SNAKE_BODY_COLOR = "#00cc66"
FOOD_COLOR = "#ff4444"
TEXT_COLOR = "#ffffff"
GRID_COLOR = "#16213e"


class SnakeGame:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("贪吃蛇")
        self.window.resizable(False, False)

        # 游戏区域大小
        self.canvas_width = GRID_WIDTH * CELL_SIZE
        self.canvas_height = GRID_HEIGHT * CELL_SIZE

        # 创建顶部信息栏
        self.info_frame = tk.Frame(self.window, bg=BG_COLOR)
        self.info_frame.pack(fill=tk.X)

        self.score_label = tk.Label(
            self.info_frame,
            text="分数: 0",
            font=("微软雅黑", 14, "bold"),
            fg=TEXT_COLOR,
            bg=BG_COLOR,
            padx=10,
            pady=5,
        )
        self.score_label.pack(side=tk.LEFT)

        self.best_label = tk.Label(
            self.info_frame,
            text="最高分: 0",
            font=("微软雅黑", 14),
            fg="#888888",
            bg=BG_COLOR,
            padx=10,
            pady=5,
        )
        self.best_label.pack(side=tk.RIGHT)

        # 创建画布
        self.canvas = tk.Canvas(
            self.window,
            width=self.canvas_width,
            height=self.canvas_height,
            bg=BG_COLOR,
            highlightthickness=0,
        )
        self.canvas.pack()

        # 绑定键盘事件
        self.window.bind("<KeyPress>", self.on_key_press)

        # 初始化游戏状态
        self.reset_game()

        # 启动游戏循环
        self.game_loop()

        self.window.mainloop()

    def reset_game(self):
        """重置游戏状态"""
        # 蛇的初始位置（身体段列表，第一个是头）
        start_x = GRID_WIDTH // 2
        start_y = GRID_HEIGHT // 2
        self.snake = [(start_x, start_y), (start_x - 1, start_y), (start_x - 2, start_y)]
        self.direction = "Right"
        self.next_direction = "Right"  # 缓冲方向，防止一帧内反向
        self.food = None
        self.score = 0
        self.best_score = getattr(self, "best_score", 0)
        self.speed = INITIAL_SPEED
        self.paused = False
        self.game_over = False
        self.after_id = None

        self.spawn_food()
        self.update_display()

    def spawn_food(self):
        """在空白位置生成食物"""
        while True:
            x = random.randint(0, GRID_WIDTH - 1)
            y = random.randint(0, GRID_HEIGHT - 1)
            if (x, y) not in self.snake:
                self.food = (x, y)
                break

    def on_key_press(self, event):
        """处理键盘输入"""
        key = event.keysym

        if key == "r" or key == "R":
            self.reset_game()
            return

        if key == "p" or key == "P":
            if not self.game_over:
                self.paused = not self.paused
            return

        if self.game_over or self.paused:
            return

        # 方向映射（不允许反向）
        opposites = {"Up": "Down", "Down": "Up", "Left": "Right", "Right": "Left"}
        key_map = {"Up": "Up", "Down": "Down", "Left": "Left", "Right": "Right"}

        if key in key_map:
            new_dir = key_map[key]
            # 防止掉头
            if new_dir != opposites.get(self.direction, ""):
                self.next_direction = new_dir

    def move_snake(self):
        """移动蛇"""
        if self.game_over or self.paused:
            return

        self.direction = self.next_direction

        # 计算新头部位置
        head_x, head_y = self.snake[0]
        moves = {"Up": (0, -1), "Down": (0, 1), "Left": (-1, 0), "Right": (1, 0)}
        dx, dy = moves[self.direction]
        new_head = (head_x + dx, head_y + dy)

        # 检测撞墙
        if not (0 <= new_head[0] < GRID_WIDTH and 0 <= new_head[1] < GRID_HEIGHT):
            self.trigger_game_over()
            return

        # 检测撞自己
        if new_head in self.snake[1:]:
            self.trigger_game_over()
            return

        # 添加新头部
        self.snake.insert(0, new_head)

        # 判断是否吃到食物
        if new_head == self.food:
            self.score += 10
            self.speed = max(MIN_SPEED, self.speed - SPEED_INCREMENT)
            self.spawn_food()
        else:
            self.snake.pop()

        self.update_display()

    def trigger_game_over(self):
        """触发游戏结束"""
        self.game_over = True
        self.speed = INITIAL_SPEED

        # 更新最高分
        if self.score > self.best_score:
            self.best_score = self.score

        self.update_display()

    def update_display(self):
        """更新画面"""
        self.canvas.delete("all")

        # 绘制网格线（浅色，增加视觉层次）
        for x in range(0, self.canvas_width, CELL_SIZE):
            self.canvas.create_line(x, 0, x, self.canvas_height, fill=GRID_COLOR)
        for y in range(0, self.canvas_height, CELL_SIZE):
            self.canvas.create_line(0, y, self.canvas_width, y, fill=GRID_COLOR)

        # 绘制食物
        if self.food:
            fx, fy = self.food
            pad = 2
            self.canvas.create_oval(
                fx * CELL_SIZE + pad,
                fy * CELL_SIZE + pad,
                (fx + 1) * CELL_SIZE - pad,
                (fy + 1) * CELL_SIZE - pad,
                fill=FOOD_COLOR,
                outline="#ff6666",
                width=1,
            )

        # 绘制蛇
        for i, (sx, sy) in enumerate(self.snake):
            pad = 1
            color = SNAKE_HEAD_COLOR if i == 0 else SNAKE_BODY_COLOR
            x1 = sx * CELL_SIZE + pad
            y1 = sy * CELL_SIZE + pad
            x2 = (sx + 1) * CELL_SIZE - pad
            y2 = (sy + 1) * CELL_SIZE - pad

            if i == 0:
                # 蛇头用圆角矩形效果
                self.canvas.create_rectangle(
                    x1, y1, x2, y2, fill=color, outline="#00ffaa", width=1
                )
            else:
                self.canvas.create_rectangle(
                    x1, y1, x2, y2, fill=color, outline=""
                )

        # 更新分数
        self.score_label.config(text=f"分数: {self.score}")
        self.best_label.config(text=f"最高分: {self.best_score}")

        # 游戏结束提示
        if self.game_over:
            self.canvas.create_rectangle(
                self.canvas_width // 2 - 140,
                self.canvas_height // 2 - 40,
                self.canvas_width // 2 + 140,
                self.canvas_height // 2 + 40,
                fill="#000000",
                outline="#444444",
                width=2,
            )
            self.canvas.create_text(
                self.canvas_width // 2,
                self.canvas_height // 2 - 10,
                text="游戏结束",
                font=("微软雅黑", 20, "bold"),
                fill=FOOD_COLOR,
            )
            self.canvas.create_text(
                self.canvas_width // 2,
                self.canvas_height // 2 + 18,
                text="按 R 键重新开始",
                font=("微软雅黑", 12),
                fill=TEXT_COLOR,
            )

        # 暂停提示
        elif self.paused:
            self.canvas.create_text(
                self.canvas_width // 2,
                self.canvas_height // 2,
                text="已暂停",
                font=("微软雅黑", 24, "bold"),
                fill=TEXT_COLOR,
            )
            self.canvas.create_text(
                self.canvas_width // 2,
                self.canvas_height // 2 + 30,
                text="按 P 键继续",
                font=("微软雅黑", 12),
                fill="#888888",
            )

    def game_loop(self):
        """游戏主循环"""
        if not self.game_over and not self.paused:
            self.move_snake()

        self.after_id = self.window.after(self.speed, self.game_loop)


if __name__ == "__main__":
    SnakeGame()
