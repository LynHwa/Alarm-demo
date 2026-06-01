#!/usr/bin/env python3
# ↑ 这一行叫做 Shebang（释伴），告诉操作系统"请用 python3 来解释执行这个文件"。
# 在 Windows 上这行通常不起作用，但在 Linux/Mac 上可以直接双击运行。

"""
桌面闹钟 — Desktop Alarm Clock
================================
功能：实时时钟 / 多闹钟管理 / 贪睡 / 自定义铃声 / 托盘最小化
依赖：仅 Python 标准库（tkinter, winsound, threading）

上面这三对双引号包起来的内容叫"文档字符串"（docstring），
是对整个程序的描述说明，Python 会把它当作程序的"说明书"。
"""

# ========== 第 1 部分：导入模块（import） ==========
# Python 自带很多"工具箱"（叫模块/库），用 import 把它们拿进来才能使用。
# 就像你要做饭，得先把锅碗瓢盆从柜子里拿出来一样。

import tkinter as tk
# ↑ 导入 tkinter 模块，并给它起个小名叫 tk。
# tkinter 是 Python 自带的"做窗口界面"的工具箱，可以画按钮、文本框、标签等。
# 后面的 tk.Tk()、tk.Button() 等都来自这个模块。

from tkinter import messagebox
# ↑ 从 tkinter 工具箱里拿出 messagebox：用来弹出提示对话框（比如"添加成功！""格式错误！"）。

import threading
# ↑ 导入"线程"模块。线程可以让你"同时做两件事"——
# 比如一边显示时钟走动，一边播放闹钟铃声，互不干扰。
# 没有线程的话，播放铃声时整个界面会"卡住"。

import datetime
# ↑ 导入日期时间模块，比 time 模块更高级，可以方便地获取
# "现在是几点几分""今天是几月几日""今天是星期几"等信息。

import winsound
# ↑ 导入 Windows 系统声音模块，可以让电脑发出"哔哔"的提示音。
# 注意：这个模块只在 Windows 系统上能用，Mac/Linux 没有 winsound。

import os
# ↑ 导入操作系统接口模块，可以用来处理文件路径。
# 比如 os.path.join() 可以智能拼接路径，不管 Windows 用 \ 还是 Linux 用 /。

import json
# ↑ 导入 JSON 模块。JSON 是一种"人类可读"的数据存储格式。
# 我们用 json 把闹钟信息（几点、几分、是否启用）保存到文件里，
# 这样下次打开程序，之前设置的闹钟还在。



# ========== 第 2 部分：常量定义 ==========
# "常量"就是一些不会改变的值，集中写在最上面，方便修改。
# Python 其实没有真正的"常量"，但大家约定用全大写字母命名"不应该改"的变量。

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "alarms.json")
# ↑ 拼接出配置文件的完整路径。我们从里往外看：
#   1. __file__                → 当前这个 Python 文件自己的路径
#   2. os.path.abspath(...)    → 把它转成绝对路径（从盘符开始的完整路径）
#   3. os.path.dirname(...)    → 取出它所在的文件夹（去掉文件名）
#   4. os.path.join(..., "alarms.json") → 在文件夹后面拼上 "alarms.json"
# 最终结果类似：D:\AI\demo\alarms.json
# 这样不管你在哪个目录运行程序，都能找到正确的配置文件。

SNOOZE_MINUTES = 5
# ↑ 贪睡（snooze）的分钟数。闹钟响后点"贪睡"，过 5 分钟会再次响。

DEFAULT_BEEP_FREQ = 800
# ↑ 默认蜂鸣频率，单位是赫兹（Hz）。数值越大声音越尖，800Hz 是中等偏高的音调。

DEFAULT_BEEP_DURATION = 500
# ↑ 每次蜂鸣持续的时间，单位是毫秒。500 毫秒 = 0.5 秒。



# ========== 第 3 部分：颜色主题定义 ==========
# THEME 是一个"字典"（dict），用花括号 {} 包起来。
# 字典就是一堆"钥匙-值"的配对，用钥匙可以快速找到对应的值。
# 比如 THEME["bg"] 就能拿到 "#1e1e2e" 这个颜色码。
# 把颜色集中写在这里，想要换皮肤时只改这一个地方就行！

THEME = {
    "bg": "#daa520",
    # ↑ background — 主背景色。深蓝灰，类似暗色 IDE 主题的底色。
    # "#1e1e2e" 是十六进制颜色码，每两位分别代表红、绿、蓝，
    # 范围从 00（最暗）到 FF（最亮）。

    "bg_light": "#2a2a3d",
    # ↑ 浅一点的背景色，用于底栏、分隔线等，比主背景稍微亮一点。

    "bg_card": "#313148",
    # ↑ "卡片"背景色，用于闹钟列表的每一行、弹窗背景等。

    "fg": "#cdd6f4",
    # ↑ foreground — 前景色（文字颜色）。浅白紫色，在深色背景上清晰可读。

    "fg_dim": "#6c7086",
    # ↑ 暗一点的前景色，用于次要文字（如日期、状态提示等）。

    "accent": "#89b4fa",
    # ↑ 强调色（蓝色调），用于添加按钮、标题等需要突出的地方。

    "accent_warm": "#fab387",
    # ↑ 暖色强调色（橙黄色调），用于闹钟图标、列表标题等。

    "danger": "#f38ba8",
    # ↑ 危险色（粉红色调），用于删除按钮，提醒用户这个操作要小心。

    "success": "#a6e3a1",
    # ↑ 成功色（绿色调），用于"关闭闹钟"按钮等。

    "warning": "#f9e2af",
    # ↑ 警告色（黄色调），用于需要提醒但不那么紧急的地方。

    "clock_fg": "#cdd6f4",
    # ↑ 时钟数字的颜色，和主前景色相同。

    "entry_bg": "#45475a",
    # ↑ 输入框背景色，比卡片背景稍亮一点，方便用户看出哪里可以输入。

    "list_bg": "#313148",
    # ↑ 列表背景色，和卡片色一致。

    "list_select": "#45475a",
    # ↑ 列表项被选中时的背景色，和输入框背景色一致。
}

# ========== 窗口工具函数 ==========
# 模块级别的工具函数，供所有需要居中的窗口使用。

def _center_window_on_screen(window, width: int, height: int):
    """将任意 tkinter 窗口放置在屏幕正中央"""
    x = (window.winfo_screenwidth() - width) // 2
    y = (window.winfo_screenheight() - height) // 2
    window.geometry(f"{width}x{height}+{x}+{y}")


# ========== 第 4 部分：Alarm 类 — 闹钟数据模型 ==========
# class 是"类"，你可以把它理解成"蓝图"或"模板"。
# 闹钟需要存"几点响""几分响""是否启用""叫什么名字"这些信息，
# 用 Alarm 类把这些信息打包在一起，方便管理。

class Alarm:
    """单个闹钟数据模型"""
    # ↑ 类的文档字符串，说明这个类是干什么的。

    def __init__(self, hour: int, minute: int, enabled: bool = True, label: str = ""):
        # ↑ __init__ 是"初始化方法"，当你创建一个新闹钟时自动调用。
        # self 代表"这个闹钟自己"，后面的参数是创建时需要提供的信息：
        #   - hour: int      → 小时（整数，0-23）
        #   - minute: int    → 分钟（整数，0-59）
        #   - enabled: bool = True → 是否启用，默认 True（启用）
        #   - label: str = "" → 标签，默认空字符串（比如"起床""开会"）
        # 参数后面的 : int、: bool、: str 是"类型注解"，提示这是什么类型，
        # 但 Python 不会强制检查，写错了也不会报错，主要是方便阅读。

        self.hour = hour
        # ↑ 把传入的 hour 参数存到闹钟对象的 hour 属性里。

        self.minute = minute
        # ↑ 把传入的 minute 参数存到闹钟对象的 minute 属性里。

        self.enabled = enabled
        # ↑ 把传入的 enabled 参数存到闹钟对象的 enabled 属性里。

        self.label = label
        # ↑ 把传入的 label 参数存到闹钟对象的 label 属性里。

        self.snoozed_until = None  # datetime when snooze ends
        # ↑ 记录贪睡结束的时间。初始为 None 表示没有在贪睡。
        # 当用户点了"贪睡"按钮，这个值会被设为一个未来的时间点
        # （比如现在是 8:00，贪睡 5 分钟，就设为 8:05）。
        # None 是 Python 的特殊值，表示"什么都没有"。

    def time_str(self) -> str:
        # ↑ 返回闹钟时间的字符串格式，比如 "08:05"。
        # -> str 表示这个方法的返回值是字符串类型。
        return f"{self.hour:02d}:{self.minute:02d}"
        # ↑ f"..." 叫 f-string（格式化字符串），花括号里的变量会被替换成实际值。
        # :02d 的意思是：把这个整数显示为至少 2 位，不够左边补 0。
        # 比如 hour=8 就显示成 "08"；hour=12 显示成 "12"。

    def matches(self, h: int, m: int) -> bool:
        # ↑ 检查这个闹钟是否匹配给定的"小时"和"分钟"。
        # 比如闹钟是 8:30，传入 h=8, m=30，就返回 True（匹配）。
        return self.hour == h and self.minute == m
        # ↑ == 是比较"是否相等"，and 是"并且"。
        # 小时相等 并且 分钟相等 → 返回 True，否则返回 False。

    def to_dict(self) -> dict:
        # ↑ 把闹钟对象转换成字典（dict），方便保存到 JSON 文件。
        # JSON 不能直接存 Python 对象，但可以存字典，所以先转换再存。
        return {
            "hour": self.hour,
            "minute": self.minute,
            "enabled": self.enabled,
            "label": self.label,
        }
        # ↑ 返回一个花括号字典，包含闹钟的所有信息。
        # 注意 snoozed_until 不保存——贪睡状态只在程序运行期间有效，
        # 关了程序再开，之前的贪睡就取消了（闹钟恢复到正常状态）。

    @staticmethod
    # ↑ @staticmethod 是"装饰器"，标记下面这个方法是个"静态方法"。
    # 静态方法不需要闹钟对象就能调用，直接用 Alarm.from_dict(...) 来调。
    def from_dict(d: dict) -> "Alarm":
        # ↑ 从字典还原闹钟对象。to_dict 的逆操作。
        # 从 JSON 文件读取数据后，用这个方法把字典变回 Alarm 对象。
        # -> "Alarm" 加了引号是因为 Alarm 类还没定义完，不能直接引用，
        # Python 3.10+ 可以不加引号，这里加引号是兼容旧版本。
        return Alarm(d["hour"], d["minute"], d.get("enabled", True), d.get("label", ""))
        # ↑ d["hour"] 从字典里取出 hour 的值。
        # d.get("enabled", True) 的意思是：从字典里取 "enabled"，
        # 如果字典里没有这个键（旧版本保存的文件可能没有），就用默认值 True。
        # 这样保证了向后兼容——旧文件也能正常读取。


# ========== 第 5 部分：AlarmPopup 类 — 闹钟弹窗 ==========
# 闹钟到时间后，会弹出一个窗口提醒用户。
# 这个窗口有"贪睡"和"关闭"两个按钮，还会发出蜂鸣声。

class AlarmPopup(tk.Toplevel):
    # ↑ 继承 tk.Toplevel，意思是 AlarmPopup 是一个"顶层窗口"。
    # Toplevel 是 tkinter 里用来创建独立弹出窗口的类。
    # "继承"可以理解为：AlarmPopup 拥有 Toplevel 的所有功能，并在此基础上增加新功能。

    """闹钟触发弹窗"""

    def __init__(self, parent, alarm: Alarm):
        # ↑ 初始化弹窗。
        # parent 是"父窗口"（主窗口），alarm 是触发这次弹窗的闹钟对象。

        super().__init__(parent)
        # ↑ super() 调用父类（tk.Toplevel）的 __init__ 方法。
        # 这是必须的——先让 Toplevel 把自己初始化好，我们再在上面添加内容。
        # 就像盖房子要先打地基，地基就是 Toplevel 自带的窗口功能。

        self.alarm = alarm
        # ↑ 把闹钟对象存起来，后面显示闹钟时间、标签时要用。

        self.result = None  # "dismiss" | "snooze"
        # ↑ 记录用户的选择结果。初始为 None。
        # 用户点"关闭"→ result 变成 "dismiss"
        # 用户点"贪睡"→ result 变成 "snooze"
        # 主窗口通过检查这个值来决定后续操作。

        self.sound_thread = None
        # ↑ 声音播放线程，初始为 None。
        # 后面会创建一个独立的线程来循环播放蜂鸣声，
        # 这样声音在响的同时，窗口还能正常显示和响应点击。

        self.stop_sound = threading.Event()
        # ↑ 这是一个"事件"对象，像是一个信号灯。
        # 声音线程在循环播放时会不断检查这个信号灯：
        #   - 信号灯没亮（is_set() 返回 False）→ 继续播放
        #   - 信号灯亮了（set() 被调用）→ 停止播放
        # 这样我们就可以从外部安全地让声音线程停下来。

        self.title("⏰ 闹钟响了！")
        # ↑ 设置窗口标题栏的文字，前面加了个闹钟 emoji ⏰。

        self.configure(bg=THEME["bg_card"])
        # ↑ 设置弹窗的背景颜色为"卡片背景色"。

        self.resizable(False, False)
        # ↑ 禁止用户拖拽改变窗口大小。第一个 False 禁止水平拉伸，
        # 第二个 False 禁止垂直拉伸。这样窗口始终保持我们设计好的大小。

        self.overrideredirect(False)
        # ↑ 是否隐藏窗口的标题栏和边框。False 表示保留标题栏（正常窗口样式）。

        # ── 窗口居中计算 ──
        w, h = 420, 260
        # ↑ 定义弹窗的宽（420 像素）和高（260 像素）。
        _center_window_on_screen(self, w, h)
        # ↑ 调用模块级工具函数，把弹窗摆放到屏幕正中央。

        self.attributes("-topmost", True)
        # ↑ 设置窗口为"置顶"模式——弹窗永远显示在其他窗口前面。
        # 这样用户不会因为其他窗口挡着而错过闹钟提醒。

        self.protocol("WM_DELETE_WINDOW", self.on_dismiss)
        # ↑ 绑定窗口关闭事件：当用户点击弹窗右上角的 ✕ 按钮时，
        # 不是直接关闭窗口，而是调用 on_dismiss 方法。
        # WM_DELETE_WINDOW 是窗口管理器发出的"用户请求关闭窗口"消息。

        self._build_ui()
        # ↑ 调用内部方法，开始搭建弹窗的界面（标题、文字、按钮等）。
        # 方法名前面加 _ 是 Python 的惯例，表示"这是内部使用的，外部不要直接调用"。

        self._start_sound()
        # ↑ 开始循环播放蜂鸣提示音。

        self.focus_force()
        # ↑ 强制把键盘焦点给到这个弹窗，确保弹窗一出现就是"激活"状态。

    def _build_ui(self):
        # ↑ 构建弹窗的界面（UI = User Interface，用户界面）。
        # 界面结构：
        # ┌──────────────────────────────┐
        # │         ⏰ (大图标)          │
        # │       闹钟响了！             │
        # │   闹钟时间：08:00 标签：起床  │
        # │   [💤 贪睡]   [✓ 关闭]      │
        # └──────────────────────────────┘

        main = tk.Frame(self, bg=THEME["bg_card"], padx=30, pady=25)
        # ↑ 创建一个"框架"（Frame）作为容器，所有内容放在这个框架里。
        # Frame 就像是一个看不见的盒子，用来组织和分组界面元素。
        # padx=30 是框架内部左右各留 30 像素空白（内边距），pady=25 是上下各留 25 像素。

        main.pack(fill="both", expand=True)
        # ↑ pack() 是 tkinter 的布局方法，把框架"打包"放进窗口。
        # fill="both" 表示框架在水平和垂直方向都填满可用空间。
        # expand=True 表示如果有多余空间，框架会扩展占满。

        # ── 图标 + 标题 ──
        tk.Label(
            main, text="⏰", font=("Segoe UI Emoji", 48),
            bg=THEME["bg_card"], fg=THEME["accent_warm"]
        ).pack(pady=(0, 8))
        # ↑ 创建一个大大的闹钟 emoji ⏰ 标签。
        # Label 就是"标签"，用来显示文字或图片。
        # font=("Segoe UI Emoji", 48) → 用 Emoji 字体，字号 48（很大）。
        # pady=(0, 8) → 上边距 0 像素，下边距 8 像素。

        tk.Label(
            main, text="闹钟响了！",
            font=("Microsoft YaHei UI", 18, "bold"),
            bg=THEME["bg_card"], fg=THEME["fg"]
        ).pack()
        # ↑ "闹钟响了！"标题文字，18 号粗体微软雅黑字体。
        # 没有指定 pady，使用默认间距。

        tk.Label(
            main,
            text=f"闹钟时间：{self.alarm.time_str()}" +
                 (f"\n标签：{self.alarm.label}" if self.alarm.label else ""),
            font=("Microsoft YaHei UI", 11),
            bg=THEME["bg_card"], fg=THEME["fg_dim"]
        ).pack(pady=(4, 18))
        # ↑ 显示闹钟的详细信息。
        # f"闹钟时间：{self.alarm.time_str()}" → 显示时间，比如"闹钟时间：08:00"
        # 后面的 + 是字符串拼接：
        #   - 如果闹钟有标签（比如"起床"），就追加 "\n标签：起床"
        #   - 如果闹钟没有标签，追加空字符串 ""
        # \n 是换行符，表示从这里开始新的一行。
        # fg=THEME["fg_dim"] 用暗色文字，表示这是次要信息。

        # ── 按钮区域 ──
        btn_frame = tk.Frame(main, bg=THEME["bg_card"])
        # ↑ 创建一个新框架专门放按钮，方便把两个按钮并排放在一起。
        btn_frame.pack()
        # ↑ 把这个按钮框架放进主框架里。

        snooze_btn = tk.Button(
            btn_frame, text=f"💤 贪睡 ({SNOOZE_MINUTES} 分钟)",
            font=("Microsoft YaHei UI", 12, "bold"),
            bg=THEME["accent"], fg=THEME["bg"], activebackground=THEME["accent_warm"],
            relief="flat", padx=16, pady=8, cursor="hand2",
            command=self.on_snooze
        )
        # ↑ 创建"贪睡"按钮。
        # Button 的参数说明：
        #   - text → 按钮上显示的文字，包含贪睡分钟数。
        #   - font → 字体设置。
        #   - bg → 按钮的背景色（蓝色强调色）。
        #   - fg → 按钮文字颜色（深色背景）。
        #   - activebackground → 鼠标悬停/按下时的背景色（变暖橙色）。
        #   - relief="flat" → 按钮样式为"扁平"（没有凸起效果）。
        #   - padx=16, pady=8 → 按钮内部水平留白 16 像素，垂直留白 8 像素。
        #   - cursor="hand2" → 鼠标移到按钮上时变成"手指"形状（可以点击的暗示）。
        #   - command=self.on_snooze → 点击按钮时调用 on_snooze 方法。

        snooze_btn.pack(side="left", padx=(0, 12))
        # ↑ 把贪睡按钮放在按钮框架的左边。
        # side="left" → 从左到右排列。
        # padx=(0, 12) → 左边距 0，右边距 12（和关闭按钮之间留空隙）。

        dismiss_btn = tk.Button(
            btn_frame, text="✓ 关闭",
            font=("Microsoft YaHei UI", 12, "bold"),
            bg=THEME["success"], fg=THEME["bg"], activebackground=THEME["accent_warm"],
            relief="flat", padx=16, pady=8, cursor="hand2",
            command=self.on_dismiss
        )
        # ↑ 创建"关闭"按钮，和贪睡按钮结构一样。
        # bg=THEME["success"] 用绿色背景，暗示这是"好的、确认的"操作。
        # command=self.on_dismiss → 点击时调用 on_dismiss 方法。

        dismiss_btn.pack(side="left")
        # ↑ 把关闭按钮也放在左边，紧挨着贪睡按钮的右侧。
        # 最终效果：[💤 贪睡 (5分钟)]  [✓ 关闭]

    def _start_sound(self):
        """循环播放提示音"""
        # ↑ 文档字符串，说明这个方法的作用。

        def play_loop():
            # ↑ 在方法里面又定义了一个函数！这叫"嵌套函数"（或"内部函数"）。
            # 为什么这样写？因为 play_loop 只在这里使用，不需要暴露给外部。
            # 这个函数会在一个单独的线程里运行，负责循环播放蜂鸣。

            while not self.stop_sound.is_set():
                # ↑ while 循环：只要"停止信号灯"没亮，就一直循环。
                # .is_set() 返回 False 表示没收到停止信号 → 继续播放。
                # .is_set() 返回 True 表示收到停止信号 → 退出循环，停止播放。

                winsound.Beep(DEFAULT_BEEP_FREQ, DEFAULT_BEEP_DURATION)
                # ↑ 调用 Windows 系统蜂鸣，频率 800Hz，持续 500 毫秒（0.5秒）。
                # 这会发出"哔——"的一声。

                self.stop_sound.wait(0.3)
                # ↑ 等待 0.3 秒（300 毫秒）。
                # 和 time.sleep() 不同，wait() 的好处是：
                # 如果在等待期间收到了停止信号，会立即"醒来"，
                # 而不是傻傻等完 0.3 秒再检查——这样停止更及时。

                if not self.stop_sound.is_set():
                    # ↑ 再次检查是否收到了停止信号。
                    # 因为在上面 wait 的 0.3 秒内可能已经被要求停止了。

                    winsound.Beep(DEFAULT_BEEP_FREQ + 200, DEFAULT_BEEP_DURATION)
                    # ↑ 发出第二声"哔——"，频率比第一声高 200Hz（800+200=1000Hz）。
                    # 这样声音音调高低交替：低-高-低-高...听起来更有节奏感，
                    # 比单一音调更能引起注意。

                    self.stop_sound.wait(0.3)
                    # ↑ 再等 0.3 秒，然后回到 while 循环的开头，再来一轮。

        self.sound_thread = threading.Thread(target=play_loop, daemon=True)
        # ↑ 创建一个线程，让 play_loop 函数在"后台"运行。
        # target=play_loop → 指定这个线程要执行的函数。
        # daemon=True → 设置为"守护线程"：当主程序退出时，这个线程自动结束，
        # 不会卡住不让程序关闭。

        self.sound_thread.start()
        # ↑ 启动线程！从这一刻起，蜂鸣声开始循环播放。

    def _stop_sound(self):
        # ↑ 停止播放声音的方法。
        self.stop_sound.set()
        # ↑ 把"停止信号灯"点亮（set）。
        # 这会通知 play_loop 里的 while 循环退出，声音就停了。

    def on_dismiss(self):
        # ↑ 用户点击"关闭"按钮（或点击窗口 ✕）时触发。
        self._stop_sound()
        # ↑ 先停止蜂鸣声。

        self.result = "dismiss"
        # ↑ 把结果标记为 "dismiss"（关闭），主窗口会据此判断不需要贪睡。

        self.destroy()
        # ↑ 销毁（关闭）这个弹窗。
        # destroy() 是 tkinter 的方法，彻底移除窗口并释放资源。

    def on_snooze(self):
        # ↑ 用户点击"贪睡"按钮时触发。
        self._stop_sound()
        # ↑ 先停止蜂鸣声。

        self.result = "snooze"
        # ↑ 把结果标记为 "snooze"（贪睡），主窗口会据此计算贪睡结束时间。

        self.destroy()
        # ↑ 关闭弹窗。


# ========== 第 6 部分：AlarmClock 类 — 主应用 ==========
# 这是整个程序的核心类，管理主窗口、闹钟列表、时钟显示等所有功能。

class AlarmClock:
    """桌面闹钟主应用"""

    def __init__(self):
        # ↑ 初始化主应用。当你创建 AlarmClock() 对象时，这里面的代码就会执行。

        self.root = tk.Tk()
        # ↑ 创建主窗口！tk.Tk() 是 tkinter 的"根窗口"，
        # 所有其他界面元素（按钮、标签等）最终都放在这个窗口里。
        # 一个 tkinter 程序必须有且只有一个 Tk 实例。

        self.root.title("⏰ 桌面闹钟")
        # ↑ 设置主窗口标题栏显示的文字。

        self.root.configure(bg=THEME["bg"])
        # ↑ 设置主窗口的背景颜色为深色主题背景。

        self.root.resizable(True, True)
        # ↑ 允许用户拖拽改变窗口大小。两个 True 分别表示水平和垂直都可以拉伸。
        # 和弹窗不同，主窗口允许改变大小，方便用户调整。

        self.root.minsize(520, 560)
        # ↑ 设置窗口的最小尺寸：宽度最小 520 像素，高度最小 560 像素。
        # 防止用户把窗口缩得太小导致内容显示不全。

        # ── 窗口初始大小与居中 ──
        self._center_window(520, 640)
        # ↑ 调用内部方法，把窗口放到屏幕正中央。

        self.alarms: list[Alarm] = []
        # ↑ 闹钟列表，初始为空列表 []。
        # list[Alarm] 是类型注解，表示这是一个存放 Alarm 对象的列表。

        self.active_popup: AlarmPopup | None = None
        # ↑ 当前正在显示的弹窗。初始为 None 表示没有弹窗。
        # AlarmPopup | None 表示这个变量可能是 AlarmPopup 对象，也可能是 None。
        # 有弹窗显示时，新的闹钟不会弹出来，避免同时弹出多个窗口。

        self.triggered_alarms_today: set[str] = set()
        # ↑ 用"集合"（set）记录今天已经触发过的闹钟时间。
        # 比如今天 8:00 的闹钟已经响过了，就把 "08:00" 加入这个集合。
        # 集合和列表的区别：集合里的元素不会重复，而且查找速度极快。
        # 为什么要记录？防止同一分钟的闹钟因为检查循环触发多次，
        # 闹钟 8:00 响了用户关掉后，8:00 这一分钟内不应该再响。

        self._last_check_date = datetime.date.today()
        # ↑ 记录"上次检查闹钟时的日期"。
        # 初始为今天的日期，用来检测"跨天"——到了新的一天，
        # 需要清空 triggered_alarms_today，让闹钟可以重新触发。

        self._last_displayed_date = None
        # ↑ 缓存上次显示的日期字符串，避免每 200ms 重建相同的日期文本。

        self._load_alarms()
        # ↑ 从文件（alarms.json）加载之前保存的闹钟。
        # 这样关闭程序再打开，闹钟还在。

        self._build_ui()
        # ↑ 搭建主界面的所有组件（时钟、输入区、列表区、底栏等）。

        self._start_clock()
        # ↑ 启动实时时钟——每隔 200 毫秒刷新一次时间显示。

        self._start_alarm_checker()
        # ↑ 启动闹钟检查——每隔 1 秒检查一次是否有闹钟该响了。

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        # ↑ 绑定关闭事件：点击窗口 ✕ 时调用 on_close 方法（先保存再退出），
        # 而不是直接粗暴关闭。

    # ── 窗口工具方法 ──
    # 这些方法以 _ 开头，表示它们是"内部工具"，供类内部使用。

    def _center_window(self, w: int, h: int):
        # ↑ 把主窗口放到屏幕正中央。委托给模块级工具函数。
        _center_window_on_screen(self.root, w, h)

    # ── 持久化方法（数据的保存和加载）──

    def _load_alarms(self):
        # ↑ 从 JSON 配置文件加载闹钟数据。
        try:
            # ↑ try 是"尝试执行"——先试着做，如果出错了不会崩溃，
            # 而是跳到 except 部分处理错误。

            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                # ↑ with open(...) as f: 是 Python 推荐的"安全打开文件"方式。
                # "r" 表示只读模式（read）。
                # encoding="utf-8" 确保中文等特殊字符能正确读取。
                # as f 把打开的文件对象命名为 f。
                # with 的优势：代码块结束后自动关闭文件，不用手动 f.close()。

                data = json.load(f)
                # ↑ json.load(f) 从文件中读取 JSON 数据，自动转成 Python 的列表/字典。
                # 比如文件内容是 [{"hour":8,"minute":0,...}]，
                # 读出来就是 Python 的列表，里面每个元素是字典。

                self.alarms = [Alarm.from_dict(d) for d in data]
                # ↑ 这是"列表推导式"（list comprehension），把 JSON 的每个字典
                # 通过 Alarm.from_dict() 转换成 Alarm 对象。
                # 等价于：
                #   self.alarms = []
                #   for d in data:
                #       self.alarms.append(Alarm.from_dict(d))

        except (FileNotFoundError, json.JSONDecodeError):
            # ↑ 如果文件不存在（第一次运行程序时），或者文件内容损坏无法解析，
            # 就执行下面的代码，而不会让整个程序崩溃。

            self.alarms = []
            # ↑ 初始化为空列表——没有闹钟，用户得自己添加。

    def _save_alarms(self):
        # ↑ 把当前的所有闹钟保存到 JSON 配置文件。
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                # ↑ 打开文件，模式为 "w"（write，写入模式）。
                # 如果文件不存在就创建它；如果存在就覆盖（清空后重写）。

                json.dump([a.to_dict() for a in self.alarms], f, ensure_ascii=False, indent=2)
                # ↑ json.dump() 把 Python 对象写入文件。
                # [a.to_dict() for a in self.alarms] → 先把每个 Alarm 对象转成字典，
                #   得到一个字典的列表。
                # ensure_ascii=False → 允许直接写入中文等非 ASCII 字符（否则中文会变成 \uXXXX）。
                # indent=2 → 格式化输出，每个层级缩进 2 个空格，方便人类阅读文件内容。

        except Exception as e:
            # ↑ 如果保存过程中发生任何意料之外的错误（比如磁盘满了、没有写入权限），
            # 用 Exception 这个"万能捕获"兜底。

            print(f"保存闹钟失败: {e}")
            # ↑ 在控制台打印错误信息，方便调试。
            # 这里没有弹窗提示用户，是因为保存失败通常不影响继续使用，
            # 只是在控制台留个记录。

    # ── UI 构建方法 ──
    # 下面这个方法是整个程序最长的部分，负责搭建主窗口的所有界面。

    def _build_ui(self):
        # ↑ 构建主窗口界面。
        # 界面布局从上到下依次是：
        # ┌────────────────────────────┐
        # │       00:00:00 (时钟)      │
        # │   2026年01月01日 星期一     │
        # │────────────────────────────│
        # │  ➕ 新建闹钟               │
        # │  时[08] : 分[00] 标签[   ] │
        # │  [➕ 添加闹钟]             │
        # │────────────────────────────│
        # │  📋 闹钟列表               │
        # │  🟢 08:00  起床      [🗑] │
        # │  🟢 12:00  午饭      [🗑] │
        # │  ...（可滚动）              │
        # │────────────────────────────│
        # │ 就绪          共 2 个闹钟  │
        # └────────────────────────────┘

        # ─── 顶部：实时时钟区域 ───
        clock_frame = tk.Frame(self.root, bg=THEME["bg"])
        # ↑ 为时钟专门创建一个框架容器。
        clock_frame.pack(fill="x", pady=(30, 4))
        # ↑ fill="x" 表示只在水平方向填满，垂直方向保持内容的高度。
        # pady=(30, 4) → 上边距 30 像素（和窗口顶部保持距离），下边距 4 像素。

        self.clock_label = tk.Label(
            clock_frame, text="00:00:00",
            font=("Consolas", 56, "bold"),
            bg=THEME["bg"], fg=THEME["clock_fg"]
        )
        # ↑ 创建时钟数字标签。
        # text="00:00:00" → 初始显示内容，后面会每秒更新。
        # font=("Consolas", 56, "bold") → Consolas 是等宽字体（每个字符宽度一致），
        #   56 号字非常大，bold 加粗。等宽字体让时钟数字不会左右晃动。
        # 保存到 self.clock_label，因为后面需要频繁更新它显示的时间。

        self.clock_label.pack()
        # ↑ 把时钟标签放进时钟框架。

        self.date_label = tk.Label(
            clock_frame, text="",
            font=("Microsoft YaHei UI", 13),
            bg=THEME["bg"], fg=THEME["fg_dim"]
        )
        # ↑ 创建日期/星期标签。
        # text="" 初始为空，后面会更新为"2026年06月01日 星期一"这样的内容。
        # 用暗色文字，表示这是次要信息。
        # 也保存到 self.date_label，需要频繁更新。

        self.date_label.pack()
        # ↑ 把日期标签放进时钟框架（在时钟数字下方）。

        # ── 分隔线 ──
        sep = tk.Frame(self.root, height=1, bg=THEME["bg_light"])
        # ↑ 用 Frame 模拟一条很细的分隔线。
        # height=1 → 只有 1 像素高，看起来就是一条线。
        # bg=THEME["bg_light"] → 用稍亮的颜色，在深色背景上可见。

        sep.pack(fill="x", padx=30, pady=(12, 10))
        # ↑ fill="x" 让这根线横向贯穿整个窗口宽度。
        # padx=30 → 左右各留 30 像素空白，线不完全贴边，更美观。

        # ─── 中部：添加闹钟区域 ───
        add_section = tk.LabelFrame(
            self.root, text="  ➕ 新建闹钟  ",
            font=("Microsoft YaHei UI", 11, "bold"),
            bg=THEME["bg"], fg=THEME["accent"],
            padx=16, pady=12, relief="groove", bd=1
        )
        # ↑ LabelFrame 是一个带标题边框的框架。
        # 和普通 Frame 的区别：LabelFrame 有一个凹槽边框和标题文字。
        # text="  ➕ 新建闹钟  " → 边框左上角的标题文字。
        # relief="groove" → 凹槽样式的边框。
        # bd=1 → 边框宽度 1 像素。

        add_section.pack(fill="x", padx=24, pady=(2, 8))
        # ↑ fill="x" 只横向填满，保持内容高度。
        # padx=24 → 左右各留 24 像素空白。

        add_frame = tk.Frame(add_section, bg=THEME["bg"])
        # ↑ 在 LabelFrame 内创建一个普通 Frame，用来装输入控件。
        add_frame.pack()

        # 以下是一排水平排列的控件：时 [输入框] : 分 [输入框]  标签 [文本框] [添加按钮]

        tk.Label(add_frame, text="时", font=("Microsoft YaHei UI", 11),
                 bg=THEME["bg"], fg=THEME["fg_dim"]).pack(side="left", padx=(0, 2))
        # ↑ "时"字标签，放在最左边。padx=(0, 2) → 右边留 2 像素间隔。

        self.hour_var = tk.StringVar(value=str(datetime.datetime.now().hour))
        # ↑ StringVar 是 tkinter 的特殊变量类型，用来和输入控件"双向绑定"。
        # 当用户在输入框修改内容时，StringVar 的值自动更新；
        # 当代码修改 StringVar 的值时，输入框显示也自动更新。
        # value=str(datetime.datetime.now().hour) → 默认值为当前小时（比如现在是 14 点就显示"14"）。

        hour_spin = tk.Spinbox(
            add_frame, textvariable=self.hour_var, from_=0, to=23,
            width=3, font=("Consolas", 16, "bold"),
            bg=THEME["entry_bg"], fg=THEME["fg"],
            buttonbackground=THEME["bg_light"],
            relief="flat", justify="center",
            format="%02.0f"
        )
        # ↑ Spinbox 是一个带上下箭头按钮的数字输入框。
        # 参数说明：
        #   - textvariable=self.hour_var → 绑定到 hour_var，值双向同步。
        #   - from_=0, to=23 → 数字范围：0 到 23（小时的范围）。
        #     （from 后面加下划线是因为 from 是 Python 关键字，不能直接当参数名）
        #   - width=3 → 输入框宽度为 3 个字符。
        #   - format="%02.0f" → 格式化数字：至少 2 位，没有小数。
        #   - justify="center" → 文字居中显示。
        #   - buttonbackground → 上下箭头按钮的背景色。

        hour_spin.pack(side="left", padx=2)
        # ↑ 把小时输入框放到布局中，左右各 2 像素间隔。

        tk.Label(add_frame, text=" : ", font=("Consolas", 18, "bold"),
                 bg=THEME["bg"], fg=THEME["fg"]).pack(side="left")
        # ↑ 小时和分钟之间的冒号分隔符（显示为 " : "），用大号等宽字体。

        tk.Label(add_frame, text="分", font=("Microsoft YaHei UI", 11),
                 bg=THEME["bg"], fg=THEME["fg_dim"]).pack(side="left", padx=(0, 2))
        # ↑ "分"字标签。

        self.min_var = tk.StringVar(value="00")
        # ↑ 分钟的 StringVar，默认值为 "00"。

        min_spin = tk.Spinbox(
            add_frame, textvariable=self.min_var, from_=0, to=59,
            width=3, font=("Consolas", 16, "bold"),
            bg=THEME["entry_bg"], fg=THEME["fg"],
            buttonbackground=THEME["bg_light"],
            relief="flat", justify="center",
            format="%02.0f"
        )
        # ↑ 分钟输入框，和小时输入框样式一致，但范围是 0-59。

        min_spin.pack(side="left", padx=2)
        # ↑ 把分钟输入框放到布局中。

        tk.Label(add_frame, text="  ", bg=THEME["bg"]).pack(side="left")
        # ↑ 一个空白标签，纯粹用来在分钟输入框和标签输入框之间制造间距。

        tk.Label(add_frame, text="标签", font=("Microsoft YaHei UI", 11),
                 bg=THEME["bg"], fg=THEME["fg_dim"]).pack(side="left", padx=(8, 2))
        # ↑ "标签"文字提示。padx=(8, 2) → 左边距 8 像素（和前面的控件拉开距离）。

        self.label_var = tk.StringVar()
        # ↑ 标签输入框的 StringVar，用于获取用户输入的标签文字。

        label_entry = tk.Entry(
            add_frame, textvariable=self.label_var, width=12,
            font=("Microsoft YaHei UI", 11),
            bg=THEME["entry_bg"], fg=THEME["fg"],
            relief="flat", insertbackground=THEME["fg"]
        )
        # ↑ Entry 是单行文本输入框。
        # width=12 → 可显示约 12 个字符的宽度。
        # insertbackground=THEME["fg"] → 光标（输入位置闪烁的竖线）的颜色。

        label_entry.pack(side="left", padx=2)
        # ↑ 把标签输入框放进布局。

        add_btn = tk.Button(
            add_frame, text="➕ 添加闹钟",
            font=("Microsoft YaHei UI", 11, "bold"),
            bg=THEME["accent"], fg=THEME["bg"],
            activebackground=THEME["success"], relief="flat",
            padx=12, pady=4, cursor="hand2",
            command=self.add_alarm
        )
        # ↑ "添加闹钟"按钮。
        # bg=THEME["accent"] → 蓝色背景，让它在一排控件中显得突出。
        # command=self.add_alarm → 点击时调用 add_alarm 方法。

        add_btn.pack(side="left", padx=(14, 0))
        # ↑ 左边距 14 像素（和标签输入框拉开距离）。

        # ─── 底部：闹钟列表区域 ───
        list_section = tk.LabelFrame(
            self.root, text="  📋 闹钟列表  ",
            font=("Microsoft YaHei UI", 11, "bold"),
            bg=THEME["bg"], fg=THEME["accent_warm"],
            padx=12, pady=10, relief="groove", bd=1
        )
        # ↑ 又用一个带标题的 LabelFrame 把闹钟列表框起来。
        # fg=THEME["accent_warm"] → 标题用暖橙色，区别于上方的蓝色标题。

        list_section.pack(fill="both", expand=True, padx=24, pady=(4, 6))
        # ↑ fill="both", expand=True → 这个区域在水平和垂直方向都会扩展填满剩余空间。
        # 这是整个窗口唯一 expand=True 的区域，保证闹钟列表总是占最大面积。

        # ── 可滚动列表的实现 ──
        # tkinter 没有直接支持滚动的列表控件，需要自己组合：
        # 方案：Canvas（画布）里面放一个 Frame，Frame 里装闹钟行，
        #       用 Scrollbar 控制 Canvas 的可见区域来模拟滚动。

        list_container = tk.Frame(list_section, bg=THEME["bg"])
        # ↑ 列表区的外层容器。
        list_container.pack(fill="both", expand=True)

        # Canvas + Scrollbar
        self.alarm_canvas = tk.Canvas(
            list_container, bg=THEME["bg"], highlightthickness=0,
            height=200
        )
        # ↑ Canvas 是"画布"，可以放置图形和嵌入其他控件。
        # 在这里用来作为"可滚动视口"——画布不动，画布里的内容上下移动。
        # highlightthickness=0 → 去掉画布默认的边框高亮线。
        # height=200 → 画布初始高度 200 像素（后面会随窗口变化而扩展）。

        scrollbar = tk.Scrollbar(list_container, orient="vertical", command=self.alarm_canvas.yview)
        # ↑ 创建垂直滚动条。
        # orient="vertical" → 垂直方向（上下滚动），horizontal 是水平方向。
        # command=self.alarm_canvas.yview → 拖动滚动条时，让画布在 Y（垂直）方向滚动。

        self.alarm_canvas.configure(yscrollcommand=scrollbar.set)
        # ↑ 反向绑定：当画布内容范围变化时，自动更新滚动条滑块的大小和位置。
        # 这样滚动条就知道"内容有多高，当前看到的是哪一段"。

        self.alarm_list_frame = tk.Frame(self.alarm_canvas, bg=THEME["bg"])
        # ↑ 这个是真正装闹钟行的框架，放在画布里面。
        # 所有的闹钟行都会添加到这里。

        self.alarm_list_frame.bind("<Configure>",
            lambda e: self.alarm_canvas.configure(scrollregion=self.alarm_canvas.bbox("all")))
        # ↑ bind 是"绑定事件"。当 alarm_list_frame 的大小发生变化时
        # （比如新增或删除了闹钟），触发 <Configure> 事件。
        # lambda e: ... 是一个简短的匿名函数（lambda 函数）：
        #   把画布的 scrollregion（可滚动区域）更新为所有内容包围盒的大小。
        # bbox("all") 返回画布上所有物体的外包围矩形。
        # 这一步非常关键——没有它，滚动条就不知道内容的实际高度，
        # 也就无法正确滚动。

        self.canvas_window = self.alarm_canvas.create_window((0, 0), window=self.alarm_list_frame, anchor="nw")
        # ↑ 在画布上创建一个"窗口"，把 alarm_list_frame 嵌入到画布里。
        # (0, 0) 是初始位置（画布左上角）。
        # window=self.alarm_list_frame → 把我们的列表框架放在这个窗口位置。
        # anchor="nw" → 锚点（对齐方式）为 northwest（西北 = 左上角）。
        #   意思是框架的左上角对齐画布位置的 (0,0) 点。
        # create_window 返回一个 ID，存到 self.canvas_window，
        #   后面需要用它来调整宽度。

        self.alarm_canvas.bind("<Configure>", self._on_canvas_resize)
        # ↑ 当画布自身大小变化时（比如用户拖拽窗口），
        # 调用 _on_canvas_resize 来同步调整内部框架的宽度。
        # 这样闹钟行才能随窗口变宽而变宽。

        self.alarm_canvas.pack(side="left", fill="both", expand=True)
        # ↑ 画布放在左边，填满可用空间。
        scrollbar.pack(side="right", fill="y")
        # ↑ 滚动条放在右边，只填满垂直方向（fill="y"）。

        # ── 鼠标滚轮支持 ──
        self.alarm_canvas.bind("<MouseWheel>", self._on_mousewheel)
        # ↑ 绑定鼠标滚轮事件到画布本身。
        self.alarm_list_frame.bind("<MouseWheel>", self._on_mousewheel)
        # ↑ 也绑定到画布内的框架，这样滚轮在闹钟行上也能正常滚动。
        # 使用 bind（而非 bind_all）将滚轮作用范围限制在列表区域，
        # 避免在时钟区、输入区滚动时误触发列表滚动。

        # ─── 底部信息栏（底栏）───
        footer = tk.Frame(self.root, bg=THEME["bg_light"], pady=6)
        # ↑ 创建一个底部栏框架，pady=6 → 内部上下各 6 像素间距。
        footer.pack(fill="x", side="bottom")
        # ↑ fill="x" 横向填满，side="bottom" 固定在窗口底部。

        self.status_label = tk.Label(
            footer, text="就绪",
            font=("Microsoft YaHei UI", 9),
            bg=THEME["bg_light"], fg=THEME["fg_dim"]
        )
        # ↑ 状态标签，显示当前操作反馈（比如"已添加闹钟 08:00"）。
        # 初始文字为"就绪"，表示程序已经准备好了。
        self.status_label.pack(side="left", padx=14)
        # ↑ 放在底栏的左边，左右各 14 像素间距。

        self.alarm_count_label = tk.Label(
            footer, text="",
            font=("Microsoft YaHei UI", 9),
            bg=THEME["bg_light"], fg=THEME["fg_dim"]
        )
        # ↑ 闹钟数量统计标签，初始为空。
        self.alarm_count_label.pack(side="right", padx=14)
        # ↑ 放在底栏的右边。

        self._refresh_alarm_list()
        # ↑ 最后，刷新闹钟列表——根据 self.alarms 的内容，
        # 在界面上渲染出闹钟行（或者如果还没有闹钟，显示空状态提示）。

    def _on_canvas_resize(self, event):
        # ↑ 画布大小变化时的回调函数。
        # event 是 tkinter 传入的事件对象，包含了新宽度/高度等信息。
        self.alarm_canvas.itemconfig(self.canvas_window, width=event.width)
        # ↑ itemconfig 用来修改画布上已有物体的属性。
        # 这里把 canvas_window（画布中嵌入的框架窗口）的宽度
        # 设置为画布的新宽度，保证闹钟行始终和画布一样宽。

    def _on_mousewheel(self, event):
        # ↑ 鼠标滚轮滚动时的回调函数。
        # event.delta 表示滚轮滚动的方向和幅度：
        #   正值 = 向上滚动，负值 = 向下滚动（Windows 上通常是 120 或 -120）。
        self.alarm_canvas.yview_scroll(-(event.delta // 120), "units")
        # ↑ yview_scroll 让画布在垂直方向上滚动。
        # -(event.delta // 120) 的计算：
        #   - event.delta // 120 → 整数除法标准化，滚一格 = ±1
        #   - 前面的负号取反，让鼠标向上滚时列表也向上滚（符合直觉）
        # "units" → 以"单位"为粒度滚动（通常是几行），而不是"pages"（整页）。

    # ── 时钟更新方法 ──

    def _start_clock(self):
        # ↑ 启动时钟显示。
        self._update_clock()
        # ↑ 先立即更新一次时间显示，然后 _update_clock 内部会设置定时器，
        # 每 200 毫秒自动重复调用自己。

    def _update_clock(self):
        # ↑ 更新时钟和日期的显示。
        now = datetime.datetime.now()
        # ↑ 获取当前的完整日期时间，包含年、月、日、时、分、秒、微秒。

        self.clock_label.config(text=now.strftime("%H:%M:%S"))
        # ↑ 把时钟标签的文字更新为当前时间。
        # strftime 是"format time"的缩写，把时间按指定格式转成字符串。
        # %H → 24 小时制的小时（00-23）
        # %M → 分钟（00-59）
        # %S → 秒（00-59）
        # 结果类似 "14:30:05"

        date_text = f"{now.year}年{now.month:02d}月{now.day:02d}日  " \
                    f"星期{'一二三四五六日'[now.weekday()]}"
        # ↑ 构建日期字符串，例如"2026年06月01日  星期一"。
        if date_text != self._last_displayed_date:
            # ↑ 日期只在跨天时才会变化，无需每 200ms 重复设置相同的文本。
            self.date_label.config(text=date_text)
            self._last_displayed_date = date_text

        self.root.after(200, self._update_clock)
        # ↑ after 是 tkinter 的定时器方法。
        # 200 → 200 毫秒后（即 0.2 秒后）
        # self._update_clock → 再次调用自己
        # 这样每 0.2 秒更新一次时钟，比 1 秒一次更流畅（秒针不卡顿）。
        # 为什么不用 1000（1 秒）？因为定时器不是精确的，可能有几毫秒延迟，
        # 200 毫秒一次可以弥补这个误差，让显示始终准确。

    # ── 闹钟触发检查方法 ──

    def _start_alarm_checker(self):
        """每秒检查一次是否到闹钟时间"""
        self._check_alarms()
        # ↑ 立即执行第一次检查，然后 _check_alarms 内部会每 1 秒自动重复。

    def _check_alarms(self):
        # ↑ 核心方法：检查是否有闹钟该响了。
        now = datetime.datetime.now()
        # ↑ 获取当前时间。

        current_date = now.date()
        # ↑ 获取今天的日期（只保留年月日，不包含时分秒）。

        # ── 跨天重置 ──
        if current_date != self._last_check_date:
            # ↑ 如果当前日期和上次记录的日期不同，说明已经过了午夜，
            # 是新的一天了！
            self.triggered_alarms_today.clear()
            # ↑ 清空"今日已触发"的记录。
            # .clear() 是集合的方法，移除集合中的所有元素。
            # 这样昨天响过的闹钟今天可以重新响。

            self._last_check_date = current_date
            # ↑ 更新记录的日期为今天。

        if self.active_popup is None:
            # ↑ 只有在当前没有弹窗显示时才检查闹钟。
            # 如果已经有一个闹钟弹窗在显示，就不再触发新的闹钟，
            # 避免同时弹出一大堆窗口。

            for alarm in self.alarms:
                # ↑ 遍历所有闹钟，一个一个检查。

                if not alarm.enabled:
                    # ↑ 如果闹钟被禁用（enabled = False），跳过它。
                    continue
                    # ↑ continue 的意思是"跳过当前循环的剩余代码，开始下一轮循环"。

                # ── 贪睡中跳过 ──
                if alarm.snoozed_until:
                    # ↑ 如果闹钟有贪睡结束时间（说明正在贪睡中）
                    if now < alarm.snoozed_until:
                        # ↑ 还没到贪睡结束时间，跳过不触发。
                        continue
                    # ↑ 贪睡时间已到，清除标记让闹钟恢复正常，继续往下走到触发逻辑。
                    alarm.snoozed_until = None

                key = alarm.time_str()
                # ↑ 直接复用 Alarm 类的 time_str() 方法生成键（如 "08:05"），
                # 避免重复编写相同的时间格式化逻辑。
                # 用来在"今日已触发集合"中查找。

                if alarm.matches(now.hour, now.minute) and key not in self.triggered_alarms_today:
                    # ↑ 两个条件必须同时满足：
                    #   1. 闹钟时间匹配当前时间（小时和分钟都相等）
                    #   2. 今天这个时间点的闹钟还没触发过
                    # "key not in 集合" 是检查集合里有没有这个元素，
                    # 集合的查找速度非常快。

                    self.triggered_alarms_today.add(key)
                    # ↑ 把这个时间点加入"今日已触发"集合，
                    # 防止同一分钟内的后续检查再次触发。

                    self._trigger_alarm(alarm)
                    # ↑ 弹出闹钟窗口！

                    break
                    # ↑ 一次只触发一个闹钟。退出 for 循环，不管后面还有没有其他闹钟。
                    # 这样做的原因是：_trigger_alarm 会阻塞在这里直到用户关闭弹窗，
                    # 等用户关闭后，下一次 _check_alarms（1 秒后）会继续检查。

        self.root.after(1000, self._check_alarms)
        # ↑ 1000 毫秒（1 秒）后再次调用自己。
        # 每 1 秒检查一次闹钟——对闹钟来说，1 秒的精度完全足够了。

    def _trigger_alarm(self, alarm: Alarm):
        """弹出闹钟窗口"""
        self.root.deiconify()  # 确保主窗口可见
        # ↑ deiconify() 恢复窗口——如果主窗口被最小化到任务栏了，把它恢复出来。
        # iconify 是最小化，de- 前缀表示反向操作。

        self.root.lift()
        # ↑ lift() 把主窗口"提升"到所有窗口的最前面。

        self.active_popup = AlarmPopup(self.root, alarm)
        # ↑ 创建弹窗！传入主窗口（作为父窗口）和触发的闹钟对象。
        # 弹窗一创建就会显示出来并开始播放声音。

        self.root.wait_window(self.active_popup)
        # ↑ wait_window 是 tkinter 的关键方法：它会"暂停"主窗口的事件处理，
        # 直到弹窗被关闭（destroy），然后继续执行后面的代码。
        # 这实现了"模态窗口"的效果——弹窗显示时，主窗口暂时不可操作。
        # 代码执行会停在这里，等用户在弹窗上点击了"关闭"或"贪睡"后才继续。

        # ── 用户关闭弹窗后，根据结果进行相应处理 ──

        if self.active_popup.result == "snooze":
            # ↑ 用户点了"贪睡"按钮。

            alarm.snoozed_until = datetime.datetime.now() + datetime.timedelta(minutes=SNOOZE_MINUTES)
            # ↑ 计算贪睡结束时间 = 当前时间 + 5 分钟。
            # datetime.timedelta(minutes=SNOOZE_MINUTES) 创建了一个"5 分钟的时间差"。
            # 比如现在是 8:00:00，snoozed_until 就是 8:05:00。

            self.status_label.config(
                text=f"💤 闹钟 {alarm.time_str()} 已贪睡至 "
                     f"{alarm.snoozed_until.strftime('%H:%M')}"
            )
            # ↑ 更新底栏状态文字，告诉用户闹钟贪睡到什么时候。
            # snoozed_until.strftime('%H:%M') → 只显示时和分，比如"08:05"。

        else:
            # ↑ 用户点了"关闭"按钮（result 为 "dismiss"）。

            alarm.snoozed_until = None
            # ↑ 清除贪睡标记（如果之前有贪睡的话）。

            self.status_label.config(
                text=f"✓ 闹钟 {alarm.time_str()} 已关闭"
            )
            # ↑ 更新底栏状态文字，告知闹钟已关闭。

        self.active_popup = None
        # ↑ 弹窗已关闭，把 active_popup 重置为 None，
        # 这样下一次闹钟检查时就可以弹出新的窗口了。

        self._refresh_alarm_list()
        # ↑ 刷新闹钟列表显示——因为贪睡状态变了，
        # 需要在列表项里显示/隐藏"💤 贪睡中"的标签。

    # ── 闹钟 CRUD 方法 ──
    # CRUD = Create（创建）/ Read（读取）/ Update（更新）/ Delete（删除）
    # 这是数据管理的基本操作。

    def add_alarm(self):
        # ↑ 添加闹钟——用户点击"➕ 添加闹钟"按钮时调用。
        try:
            h = int(self.hour_var.get())
            # ↑ 从 hour_var 获取用户输入的小时字符串，用 int() 转成整数。
            # int("08") → 8；int("abc") → 抛出 ValueError 异常。

            m = int(self.min_var.get())
            # ↑ 同样，获取分钟并转为整数。

        except ValueError:
            # ↑ 如果 int() 转换失败（用户输入了不是数字的东西），
            # 程序不会崩溃，而是进入这个异常处理分支。

            messagebox.showwarning("格式错误", "请输入有效的小时 (0-23) 和分钟 (0-59)。")
            # ↑ 弹出一个警告对话框，告诉用户输入有误。
            # showwarning 是 tkinter.messagebox 的方法，显示黄色感叹号图标。

            return
            # ↑ 结束方法，不继续往下执行。

        if not (0 <= h <= 23 and 0 <= m <= 59):
            # ↑ 检查小时和分钟是否在合法范围内。
            # 0 <= h <= 23 是 Python 的"链式比较"写法，等价于 0 <= h and h <= 23。

            messagebox.showwarning("范围错误", "小时应在 0-23 之间，分钟应在 0-59 之间。")
            # ↑ 弹窗提示范围不对。
            return
            # ↑ 结束方法。

        label = self.label_var.get().strip()
        # ↑ 获取用户输入的标签文字。
        # .strip() 去掉首尾的空格——如果用户只打了空格，就变成空字符串。
        # 这样用户不小心多打了空格也没关系。

        alarm = Alarm(h, m, enabled=True, label=label)
        # ↑ 创建一个新的 Alarm 对象。
        # enabled=True → 新闹钟默认启用。

        self.alarms.append(alarm)
        # ↑ 把新闹钟添加到列表末尾。
        # append 是列表的方法，用来添加元素。

        self.alarms.sort(key=lambda a: (a.hour, a.minute))
        # ↑ 对闹钟列表进行排序。
        # sort 是列表的排序方法，会直接修改原列表的顺序。
        # key=lambda a: (a.hour, a.minute) → 排序依据：先按小时排，小时相同再按分钟排。
        # lambda a: ... 是匿名函数，a 代表列表中的每个闹钟。
        # 排序结果：07:00 → 08:00 → 08:30 → 12:00 → 18:00 ...

        self._save_alarms()
        # ↑ 把更新后的闹钟列表保存到文件。

        self._refresh_alarm_list()
        # ↑ 刷新界面上的闹钟列表显示。

        self.status_label.config(text=f"✓ 已添加闹钟 {alarm.time_str()}" +
                                         (f" ({label})" if label else ""))
        # ↑ 更新底栏状态文字。
        # + 是字符串拼接。
        # (f" ({label})" if label else "") → Python 的"三元表达式"：
        #   如果 label 非空，显示 " (标签名)"；否则显示 ""（空字符串）。

        self.label_var.set("")
        # ↑ 清空标签输入框，方便用户添加下一个闹钟。

    def remove_alarm(self, index: int):
        # ↑ 删除闹钟——用户点击某个闹钟行的 🗑 按钮时调用。
        # index 是闹钟在列表中的位置（从 0 开始）。
        if 0 <= index < len(self.alarms):
            # ↑ 安全检查：确保 index 在有效范围内。
            # len(self.alarms) 返回列表长度（元素个数）。
            # 比如列表有 5 个闹钟，有效 index 是 0-4。

            a = self.alarms.pop(index)
            # ↑ pop(index) 从列表中移除指定位置的元素，并返回被删除的对象。
            # 一举两得：既删除了闹钟，又拿到了它的引用用于后面显示状态消息。

            self._save_alarms()
            # ↑ 保存到文件。

            self._refresh_alarm_list()
            # ↑ 刷新界面。

            self.status_label.config(text=f"已删除闹钟 {a.time_str()}")
            # ↑ 更新底栏状态文字。

    def toggle_alarm(self, index: int):
        # ↑ 切换闹钟的启用/禁用状态——用户点击 🟢 或 🔴 按钮时调用。
        if 0 <= index < len(self.alarms):
            # ↑ 安全检查：确保 index 有效。

            a = self.alarms[index]
            # ↑ 取出对应的闹钟对象。

            a.enabled = not a.enabled
            # ↑ 反转启用状态：True 变 False，False 变 True。
            # not 是逻辑取反运算符。

            self._save_alarms()
            # ↑ 保存到文件。

            self._refresh_alarm_list()
            # ↑ 刷新界面。

            state = "启用" if a.enabled else "禁用"
            # ↑ 根据新状态选择对应的中文词。
            self.status_label.config(text=f"已{state}闹钟 {a.time_str()}")
            # ↑ 更新底栏状态文字，比如"已启用闹钟 08:00"或"已禁用闹钟 08:00"。

    # ── 列表渲染方法 ──

    def _refresh_alarm_list(self):
        # ↑ 刷新闹钟列表的界面显示。
        # 每当闹钟数据发生变化（增加、删除、启用/禁用、贪睡），都要调用这个方法。

        for w in self.alarm_list_frame.winfo_children():
            w.destroy()
        # ↑ 第一步：清空列表框架中所有现有的子组件。
        # winfo_children() 返回框架里所有子组件的列表。
        # 遍历每个子组件，调用 destroy() 逐个销毁。
        # 为什么不直接替换整个框架？因为框架嵌在画布里，重建很麻烦，
        # 清空重建里面的内容是最简单的做法。

        if not self.alarms:
            # ↑ 如果闹钟列表为空（not [] 等于 True）。
            # 空列表在 Python 中被视为"假"，not 空列表就是"真"。

            empty_lbl = tk.Label(
                self.alarm_list_frame,
                text="暂无闹钟\n点击上方「添加闹钟」来创建第一个",
                font=("Microsoft YaHei UI", 12),
                bg=THEME["bg"], fg=THEME["fg_dim"],
                pady=40
            )
            # ↑ 创建一个空状态提示标签。
            # \n 是换行，所以是两行文字。
            # pady=40 → 上下各 40 像素留白，让它看起来不挤。

            empty_lbl.pack(fill="x")
            # ↑ 横向填满显示。

        else:
            # ↑ 列表不为空，有闹钟需要显示。

            for i, alarm in enumerate(self.alarms):
                # ↑ enumerate 是一个很有用的内置函数，它同时返回"索引"和"值"。
                # i → 0, 1, 2, 3...（索引位置）
                # alarm → 对应的 Alarm 对象
                # 等价于：
                #   for i in range(len(self.alarms)):
                #       alarm = self.alarms[i]
                # 但 enumerate 写法更简洁优雅。

                self._create_alarm_row(i, alarm)
                # ↑ 为每个闹钟创建一行界面控件。

        self.alarm_count_label.config(
            text=f"共 {len(self.alarms)} 个闹钟  |  已启用 "
                 f"{sum(a.enabled for a in self.alarms)} 个"
        )
        # ↑ 更新底栏的闹钟数量统计。
        # len(self.alarms) → 闹钟总数。
        # sum(a.enabled for a in self.alarms) → 统计启用的闹钟数量。
        #   Python 中 True 等于 1、False 等于 0，直接对布尔值求和即可。
        #   比如 5 个闹钟中有 3 个启用，sum 就是 1+1+1 = 3。
        # 最终显示类似："共 5 个闹钟  |  已启用 3 个"

    def _create_alarm_row(self, index: int, alarm: Alarm):
        """创建单个闹钟行"""
        # ↑ 为一个闹钟创建一整行界面。
        # 每行的布局：🟢 | 08:00 | 起床 | 💤 贪睡中(08:05) |      🗑
        #            切换    时间    标签    贪睡状态（可选）      删除

        row = tk.Frame(self.alarm_list_frame, bg=THEME["bg_card"],
                       padx=14, pady=8, relief="flat", bd=0,
                       highlightthickness=0)
        # ↑ 创建这行的容器框架。
        # bg=THEME["bg_card"] → 卡片背景色，让每一行都像一张小卡片。
        # padx=14 → 内部左右留白 14 像素。
        # pady=8 → 内部上下留白 8 像素。
        # bd=0, highlightthickness=0 → 去掉所有边框。

        row.pack(fill="x", padx=2, pady=3)
        # ↑ fill="x" 横向填满。padx=2 是行与窗口边缘的间距，
        # pady=3 是行与行之间的间距。

        # ── 启用/禁用开关按钮 ──
        toggle_text = "🟢" if alarm.enabled else "🔴"
        # ↑ 根据闹钟启用状态选择显示绿色圆还是红色圆。
        # 🟢 = 绿色圆，表示启用；🔴 = 红色圆，表示禁用。

        toggle_btn = tk.Button(
            row, text=toggle_text,
            font=("Segoe UI Emoji", 14),
            bg=THEME["bg_card"], fg=THEME["fg"],
            relief="flat", cursor="hand2", bd=0,
            activebackground=THEME["bg_card"],
            command=lambda idx=index: self.toggle_alarm(idx)
        )
        # ↑ 创建切换按钮，显示 🟢 或 🔴。
        # command=lambda idx=index: self.toggle_alarm(idx) → 这里有个常见陷阱！
        #   如果直接写 command=self.toggle_alarm(index)，按钮还没创建完就会执行。
        #   lambda 是一种"延迟执行"的技巧：创建一个匿名函数，等按钮被点击时才调用。
        #   而 idx=index 的写法是为了"捕获"当前 index 的值——
        #   如果不这样做，所有按钮的 lambda 都会引用同一个变量 index，
        #   而这个变量在循环结束后变成了最后一个值，导致所有按钮都删除最后一个闹钟。
        #   这是 Python 闭包的一个经典陷阱！

        toggle_btn.pack(side="left", padx=(0, 10))
        # ↑ 切换按钮放在行最左边，右边留 10 像素间距。

        # ── 时间显示 ──
        time_lbl = tk.Label(
            row, text=alarm.time_str(),
            font=("Consolas", 20, "bold"),
            bg=THEME["bg_card"],
            fg=THEME["fg"] if alarm.enabled else THEME["fg_dim"]
        )
        # ↑ 显示闹钟时间，比如 "08:00"。
        # 字号 20 加粗，很醒目。
        # fg 颜色：启用时用亮色，禁用时用暗色——视觉上区分启用和禁用。

        time_lbl.pack(side="left", padx=(0, 14))
        # ↑ 放在切换按钮右边，右留 14 像素间距。

        # ── 标签显示（可选）──
        if alarm.label:
            # ↑ 如果闹钟有标签文字（非空字符串）。

            lbl = tk.Label(
                row, text=alarm.label,
                font=("Microsoft YaHei UI", 11),
                bg=THEME["bg_card"], fg=THEME["fg_dim"]
            )
            # ↑ 创建标签文字，用暗色显示（次要信息）。

            lbl.pack(side="left", padx=(0, 10))
            # ↑ 放在时间右边。

        # ── 贪睡状态显示（可选）──
        if alarm.snoozed_until:
            # ↑ 如果闹钟正在贪睡中。

            snooze_lbl = tk.Label(
                row, text=f"💤 贪睡中 ({alarm.snoozed_until.strftime('%H:%M')})",
                font=("Microsoft YaHei UI", 9),
                bg=THEME["bg_card"], fg=THEME["accent_warm"]
            )
            # ↑ 显示"💤 贪睡中 (08:05)"。
            # 用暖橙色，让这个状态显眼。

            snooze_lbl.pack(side="left", padx=(0, 10))
            # ↑ 放在标签旁边（或时间旁边，如果没有标签的话）。

        # ── 删除按钮 ──
        delete_btn = tk.Button(
            row, text="🗑",
            font=("Segoe UI Emoji", 12),
            bg=THEME["bg_card"], fg=THEME["danger"],
            relief="flat", cursor="hand2", bd=0,
            activebackground=THEME["bg_card"],
            command=lambda idx=index: self.remove_alarm(idx)
        )
        # ↑ 删除按钮，显示垃圾桶 emoji 🗑。
        # fg=THEME["danger"] → 用危险色（粉红色），提醒用户这是删除操作。
        # 同样用 lambda 捕获 index，确保删除正确的闹钟。

        delete_btn.pack(side="right")
        # ↑ 放在行的最右边。因为它最后 pack，且在 toggle/time/label/snooze 之后，
        # 所以会排在最右侧。另 side="right" 确保它始终靠右。

    # ── 生命周期方法 ──
    # "生命周期"指的是程序从创建到关闭的过程。

    def on_close(self):
        # ↑ 用户点击窗口 ✕ 按钮时调用。
        self._save_alarms()
        # ↑ 先保存闹钟数据到文件，防止丢失。

        self.root.destroy()
        # ↑ 然后销毁主窗口。这会触发 tkinter 的主循环退出，
        # 进而让下面的 run() 方法里的 mainloop() 结束，程序退出。

    def run(self):
        # ↑ 启动应用程序。
        self.root.mainloop()
        # ↑ mainloop() 是 tkinter 的"事件循环"——启动后程序进入等待状态，
        # 不断监听用户的鼠标点击、键盘输入、定时器等事件，并作出响应。
        # 这是所有 GUI（图形界面）程序的"心脏"。
        # mainloop() 会一直运行到窗口被销毁（destroy）才会结束。
        # 所以这行代码会"卡住"这里，直到用户关闭程序。


# ========== 第 7 部分：程序入口 ==========
# 这是 Python 程序的标准入口写法。

if __name__ == "__main__":
    # ↑ 这是一个"魔法判断"。每个 Python 文件都有一个 __name__ 变量：
    #   - 如果这个文件是直接被运行的（比如 python alarm_clock.py），
    #     那么 __name__ 的值就是 "__main__"。
    #   - 如果这个文件是被其他文件 import 导入的，
    #     那么 __name__ 的值就是文件名（"alarm_clock"）。
    # 这样写的好处是：别人可以 import 这个文件使用里面的 Alarm 类，
    # 而不会自动弹出一个闹钟窗口。

    app = AlarmClock()
    # ↑ 创建 AlarmClock 应用实例。
    # 这一行会执行 __init__ 方法，加载闹钟、搭建界面、启动时钟和检查器。

    app.run()
    # ↑ 调用 run() 方法，进入主事件循环。
    # 程序会在这里一直运行，直到用户关闭窗口。
