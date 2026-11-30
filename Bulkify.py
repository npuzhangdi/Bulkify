#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bulkify - 批量文件重命名工具

仅使用 Python 标准库：tkinter / os / re / json / math / tkinter.font
单文件，无需安装任何第三方依赖。
"""

import math
import os
import re
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, font as tkfont

# ---------------------------------------------------------------------------
# 常量
# ---------------------------------------------------------------------------
APP_NAME = "Bulkify"
APP_TITLE = "Bulkify · 批量文件重命名"
CONFIG_FILE = "bulkify_config.json"

# 配色：柔和靛蓝主色 + 近白背景 + 清晰层级
COLOR_PRIMARY = "#4F6BED"
COLOR_PRIMARY_DARK = "#3B54C4"
COLOR_PRIMARY_DEEP = "#2F43A0"
COLOR_PRIMARY_LIGHT = "#EEF2FF"

COLOR_SUCCESS = "#10B981"
COLOR_SUCCESS_DARK = "#0E9F6E"
COLOR_SUCCESS_DEEP = "#0B7F5C"
COLOR_SUCCESS_LIGHT = "#E8F8F1"

COLOR_DANGER = "#EF4444"
COLOR_DANGER_LIGHT = "#FEECEC"
COLOR_DANGER_TEXT = "#B91C1C"

COLOR_WARNING = "#F59E0B"

COLOR_BG = "#F6F8FC"
COLOR_CARD = "#FFFFFF"
COLOR_SIDEBAR = "#FFFFFF"
COLOR_TEXT = "#1F2937"
COLOR_TEXT_MUTED = "#6B7280"
COLOR_BORDER = "#E5E7EB"
COLOR_ROW_ALT = "#F9FAFD"
COLOR_CONFLICT_BG = "#FFF4E5"
COLOR_CONFLICT_TEXT = "#B45309"

FONT_FAMILY = "Microsoft YaHei UI"
FONT_TITLE = (FONT_FAMILY, 18, "bold")
FONT_SECTION = (FONT_FAMILY, 11, "bold")
FONT_BODY = (FONT_FAMILY, 10)
FONT_SMALL = (FONT_FAMILY, 9)
FONT_MONO = ("Consolas", 10)

PAGE_INFO = {
    "files": ("文件与选择", "选择文件夹并挑选需要重命名的文件"),
    "rules": ("重命名规则", "配置命名模式、编号方式与提取规则"),
    "preview": ("效果预览", "确认每个文件的新名称与冲突状态"),
    "exec": ("执行与历史", "执行重命名、撤销操作并查看历史记录"),
}


# ---------------------------------------------------------------------------
# 绘图工具（标准库实现，无第三方依赖）
# ---------------------------------------------------------------------------
def rounded_rect(canvas, x0, y0, x1, y1, radius, fill, outline=None, width=1):
    """在 Canvas 上绘制圆角矩形，返回 polygon 对象。"""
    r = min(radius, (x1 - x0) / 2, (y1 - y0) / 2)
    points = []
    corners = [
        (x1 - r, y0 + r, -90),
        (x1 - r, y1 - r, 0),
        (x0 + r, y1 - r, 90),
        (x0 + r, y0 + r, 180),
    ]
    steps = 6
    for cx, cy, start in corners:
        for i in range(steps + 1):
            angle = math.radians(start + 90.0 * i / steps)
            points.extend((cx + r * math.cos(angle), cy + r * math.sin(angle)))
    return canvas.create_polygon(
        points, smooth=True, fill=fill,
        outline=outline or "", width=width if outline else 0,
    )


def draw_icon(canvas, name, color, ox=0, oy=0, scale=1.0, width=1.8):
    """在 Canvas 上绘制 24x24 坐标系的线性图标。"""
    def pt(px, py):
        return (ox + px * scale, oy + py * scale)

    def line(*coords, **kw):
        points = []
        for i in range(0, len(coords), 2):
            points.extend(pt(coords[i], coords[i + 1]))
        return canvas.create_line(
            *points, fill=color, width=max(1, width * scale),
            capstyle=tk.ROUND, joinstyle=tk.ROUND, **kw
        )

    def poly(coords, **kw):
        points = [v for p in coords for v in pt(p[0], p[1])]
        return canvas.create_polygon(*points, smooth=True, **kw)

    def oval(x0, y0, x1, y1, **kw):
        a, b = pt(x0, y0), pt(x1, y1)
        return canvas.create_oval(a[0], a[1], b[0], b[1], **kw)

    def arc(x0, y0, x1, y1, start, extent):
        a, b = pt(x0, y0), pt(x1, y1)
        return canvas.create_arc(
            a[0], a[1], b[0], b[1], start=start, extent=extent,
            style=tk.ARC, outline=color, width=max(1, width * scale)
        )

    lw = max(1, width * scale)

    if name == "folder":
        line(2, 7, 9, 7, 11, 9, 22, 9, 22, 20, 2, 20, 2, 7)

    elif name == "rules":
        for y, px in ((7, 9), (12, 16), (17, 7)):
            line(3, y, 21, y)
            oval(px - 2.6, y - 2.6, px + 2.6, y + 2.6, fill=color, outline="")

    elif name == "preview":
        poly([(2, 12), (6, 7), (12, 6), (18, 7), (22, 12),
              (18, 17), (12, 18), (6, 17)], outline=color, fill="", width=lw)
        oval(9, 9, 15, 15, outline=color, width=lw)

    elif name == "play":
        poly([(7, 4), (20, 12), (7, 20)], fill=color, outline="")

    elif name == "sparkle":
        poly([(12, 2), (14.5, 9.5), (22, 12), (14.5, 14.5),
              (12, 22), (9.5, 14.5), (2, 12), (9.5, 9.5)], fill=color, outline="")

    elif name == "check":
        line(4, 12, 10, 18, 21, 6)

    elif name == "refresh":
        arc(3, 3, 21, 21, 35, 290)
        poly([(17, 1), (23, 4), (19, 9)], fill=color, outline="")

    elif name == "undo":
        arc(3, 3, 21, 21, 120, 255)
        poly([(2, 8), (3, 15), (9, 12)], fill=color, outline="")

    elif name == "trash":
        line(3, 7, 21, 7)
        line(9, 7, 9, 4, 15, 4, 15, 7)
        line(6, 7, 8, 21, 18, 21, 20, 7)
        line(10, 11, 10, 18)
        line(14, 11, 14, 18)

    elif name == "save":
        poly([(3, 3), (21, 3), (21, 21), (3, 21)], outline=color, fill="", width=lw)
        line(8, 3, 8, 10, 16, 10, 16, 3)
        line(6, 21, 6, 14, 18, 14, 18, 21)

    elif name == "info":
        oval(2, 2, 22, 22, outline=color, width=lw)
        oval(10.7, 6.5, 13.3, 9.1, fill=color, outline="")
        line(12, 11, 12, 17)

    elif name == "external":
        poly([(12, 3), (21, 3), (21, 12)], outline=color, fill="", width=lw)
        line(21, 3, 11, 13)
        poly([(19, 14), (19, 21), (3, 21), (3, 5), (10, 5)],
             outline=color, fill="", width=lw)

    elif name == "clear":
        line(5, 5, 19, 19)
        line(19, 5, 5, 19)

    elif name == "filter":
        line(3, 6, 21, 6)
        line(6, 12, 18, 12)
        line(9, 18, 15, 18)


def _make_window_icon():
    """生成一个简洁的彩色窗口图标（PhotoImage，纯标准库）。"""
    size = 32
    img = tk.PhotoImage(width=size, height=size)

    def in_round_box(x, y, x0, y0, x1, y1, r):
        cx = min(max(x, x0 + r), x1 - r)
        cy = min(max(y, y0 + r), y1 - r)
        return (x - cx) ** 2 + (y - cy) ** 2 <= r * r

    for y in range(size):
        for x in range(size):
            if not in_round_box(x, y, 2, 2, 29, 29, 7):
                continue
            color = COLOR_PRIMARY
            if 8 <= x <= 21 and any(ly <= y <= ly + 1 for ly in (10, 15, 20)):
                color = "#FFFFFF"
            if 23 <= x <= 26 and 13 <= y <= 16:
                color = COLOR_WARNING
            img.put(color, (x, y))
    return img


def _apply_window_icon(window):
    """为窗口设置内置图标，不依赖任何外部文件。"""
    try:
        icon = _make_window_icon()
        window.iconphoto(True, icon)
        window._window_icon = icon  # 保持引用，避免被垃圾回收
    except Exception:
        pass


# ---------------------------------------------------------------------------
# 自定义控件
# ---------------------------------------------------------------------------
BUTTON_STYLES = {
    "primary": {
        "bg": COLOR_PRIMARY, "fg": "#FFFFFF",
        "hover": COLOR_PRIMARY_DARK, "press": COLOR_PRIMARY_DEEP,
        "border": COLOR_PRIMARY_DARK,
        "disabled_bg": "#E8EAF0", "disabled_fg": "#A1A7B5",
    },
    "success": {
        "bg": COLOR_SUCCESS, "fg": "#FFFFFF",
        "hover": COLOR_SUCCESS_DARK, "press": COLOR_SUCCESS_DEEP,
        "border": COLOR_SUCCESS_DARK,
        "disabled_bg": "#E8EAF0", "disabled_fg": "#A1A7B5",
    },
    "secondary": {
        "bg": COLOR_CARD, "fg": COLOR_TEXT,
        "hover": "#F3F5FA", "press": "#E8EBF2",
        "border": COLOR_BORDER,
        "disabled_bg": "#F3F4F6", "disabled_fg": "#B0B5C0",
    },
    "soft": {
        "bg": COLOR_PRIMARY_LIGHT, "fg": COLOR_PRIMARY_DARK,
        "hover": "#E2E8FF", "press": "#D5DEFF",
        "border": "#D9E2FF",
        "disabled_bg": "#F3F4F6", "disabled_fg": "#B0B5C0",
    },
    "danger": {
        "bg": COLOR_DANGER_LIGHT, "fg": COLOR_DANGER_TEXT,
        "hover": "#FBDADA", "press": "#F7C5C5",
        "border": "#F6CACA",
        "disabled_bg": "#F3F4F6", "disabled_fg": "#B0B5C0",
    },
}


class ModernButton(tk.Canvas):
    """圆角、支持悬停与禁用态的自绘按钮。"""

    def __init__(self, master, text="", command=None, style="secondary",
                 icon=None, height=34, padx=14, bg=None, font=FONT_BODY,
                 width=None, **kwargs):
        palette = BUTTON_STYLES.get(style, BUTTON_STYLES["secondary"])
        self._palette = palette
        self._style_name = style
        self._text = text
        self._command = command
        self._icon = icon
        self._state = "normal"
        self._hover = False
        self._pressed = False
        self._font = font
        self._padx = padx

        fobj = tkfont.Font(font=font)
        self._text_w = fobj.measure(text) if text else 0
        self._icon_w = 18 if icon else 0
        self._gap = 8 if (icon and text) else 0
        calc_w = padx * 2 + self._icon_w + self._gap + self._text_w + 4
        self._width = width if width else max(calc_w, 44)
        self._height = height
        self._parent_bg = bg if bg is not None else COLOR_CARD

        super().__init__(
            master, width=self._width, height=height,
            bg=self._parent_bg, highlightthickness=0, bd=0,
            takefocus=0, cursor="hand2", **kwargs
        )
        self._draw()
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _draw(self):
        self.delete("all")
        p = self._palette
        if self._state == "disabled":
            fill, fg = p["disabled_bg"], p["disabled_fg"]
            outline = p["disabled_bg"]
        else:
            if self._pressed:
                fill = p["press"]
            elif self._hover:
                fill = p["hover"]
            else:
                fill = p["bg"]
            fg = p["fg"]
            outline = p["border"]

        rounded_rect(self, 1, 1, self._width - 1, self._height - 1,
                     8, fill, outline=outline, width=1)

        content_w = self._icon_w + self._gap + self._text_w
        start_x = (self._width - content_w) // 2
        icon_color = fg
        if self._icon:
            draw_icon(self, self._icon, icon_color,
                      ox=start_x, oy=(self._height - 18) // 2,
                      scale=0.75)
        if self._text:
            self.create_text(
                start_x + self._icon_w + self._gap, self._height // 2,
                text=self._text, anchor="w", fill=fg, font=self._font
            )

    def _on_enter(self, event):
        if self._state == "normal":
            self._hover = True
            self._draw()

    def _on_leave(self, event):
        self._hover = False
        self._pressed = False
        self._draw()

    def _on_press(self, event):
        if self._state == "normal":
            self._pressed = True
            self._draw()

    def _on_release(self, event):
        if self._state != "normal":
            return
        was_pressed = self._pressed
        self._pressed = False
        self._draw()
        if was_pressed and self._command:
            self._command()

    def set_state(self, state):
        """normal / disabled"""
        self._state = state
        self.configure(cursor="hand2" if state == "normal" else "arrow")
        self._draw()


class NavItem(tk.Frame):
    """侧边栏导航项：图标 + 文字，支持选中与悬停状态。"""

    def __init__(self, master, key, text, icon, command=None, width=180, height=46):
        super().__init__(master, bg=COLOR_SIDEBAR, height=height)
        self._key = key
        self._text = text
        self._icon = icon
        self._command = command
        self._active = False
        self._hover = False
        self._width = width
        self._height = height
        self._canvas = tk.Canvas(
            self, width=width, height=height, bg=COLOR_SIDEBAR,
            highlightthickness=0, bd=0, takefocus=0, cursor="hand2"
        )
        self._canvas.pack(fill=tk.BOTH, expand=True)
        self._draw()
        self._canvas.bind("<Enter>", self._on_enter)
        self._canvas.bind("<Leave>", self._on_leave)
        self._canvas.bind("<Button-1>", self._on_click)
        self.pack_propagate(False)

    def _draw(self):
        c = self._canvas
        c.delete("all")
        w, h = self._width, self._height
        if self._active:
            rounded_rect(c, 2, 3, w - 2, h - 3, 9, COLOR_PRIMARY_LIGHT)
            c.create_rectangle(2, 8, 5, h - 8, fill=COLOR_PRIMARY, outline="")
            fg = COLOR_PRIMARY_DARK
        elif self._hover:
            rounded_rect(c, 2, 3, w - 2, h - 3, 9, "#F3F5FA")
            fg = COLOR_TEXT
        else:
            fg = COLOR_TEXT_MUTED
        draw_icon(c, self._icon, fg, ox=16, oy=(h - 20) // 2, scale=0.83)
        c.create_text(48, h // 2, text=self._text, anchor="w",
                      fill=fg, font=FONT_BODY)

    def _on_enter(self, event):
        self._hover = True
        self._draw()

    def _on_leave(self, event):
        self._hover = False
        self._draw()

    def _on_click(self, event):
        if self._command:
            self._command()

    def set_active(self, active):
        self._active = active
        self._draw()


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------
def parse_extensions(filter_str: str):
    """解析扩展名过滤字符串，如 '.png;.jpg' -> ['.png', '.jpg']"""
    if not filter_str or not filter_str.strip():
        return None
    exts = [ext.strip().lower() for ext in filter_str.split(";") if ext.strip()]
    normalized = []
    for ext in exts:
        if not ext.startswith("."):
            ext = "." + ext
        normalized.append(ext)
    return normalized


def format_file_size(size_bytes: int) -> str:
    """格式化文件大小"""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    return f"{size_bytes / (1024 * 1024):.1f} MB"


def natural_sort_key(name: str):
    """自然排序键：将数字段按数值比较。"""
    parts = re.split(r"(\d+)", name)
    return [(int(part) if part.isdigit() else part.lower()) for part in parts]


# ---------------------------------------------------------------------------
# 主应用
# ---------------------------------------------------------------------------
class BatchRenameApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1180x800")
        self.root.minsize(960, 660)
        self.root.configure(bg=COLOR_BG)
        _apply_window_icon(root)

        # ---------- 数据状态 ----------
        self.folder_path = tk.StringVar(value="")
        self.all_files: list[str] = []
        self.selected_indices: set[int] = set()
        self.preview_dict: dict[str, str] = {}
        self.undo_stack: list[tuple[str, str, str]] = []

        # 手动模式
        self.mode_var = tk.StringVar(value="数字")
        self.regex_var = tk.StringVar(value=r"(\d+)")
        self.prefix_var = tk.StringVar(value="文件")
        self.suffix_var = tk.StringVar(value="")
        self.filter_var = tk.StringVar(value="")

        # 智能模式
        self.smart_template = None
        self.smart_prefix = ""
        self.smart_suffix = ""
        self.smart_digits_only = False

        # 顺序编号模式
        self.seq_enabled_var = tk.BooleanVar(value=False)
        self.seq_prefix_var = tk.StringVar(value="图片")
        self.seq_start_var = tk.StringVar(value="1")
        self.seq_digits_var = tk.StringVar(value="1")
        self.seq_suffix_var = tk.StringVar(value="")

        # 控件引用
        self.listbox: tk.Listbox | None = None
        self.preview_tree: ttk.Treeview | None = None
        self.status_var: tk.StringVar | None = None
        self.smart_status: tk.Label | None = None
        self.rename_btn: ModernButton | None = None
        self.undo_btn: ModernButton | None = None
        self.count_label: tk.Label | None = None
        self.progress: ttk.Progressbar | None = None
        self.history_list: tk.Listbox | None = None
        self.tab_rules: tk.Frame | None = None
        self.pages: dict[str, tk.Frame] = {}
        self.nav_items: dict[str, NavItem] = {}
        self.page_title_var = tk.StringVar(value=PAGE_INFO["files"][0])
        self.page_subtitle_var = tk.StringVar(value=PAGE_INFO["files"][1])
        self.active_page = "files"

        self._apply_styles()
        self._create_widgets()
        self._load_config()
        self.show_page("files")
        self._update_undo_button_state()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ------------------------------------------------------------------
    # 样式
    # ------------------------------------------------------------------
    def _apply_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(".", font=FONT_BODY, background=COLOR_BG,
                        foreground=COLOR_TEXT)
        style.configure("Card.TLabelframe",
                        background=COLOR_CARD, bordercolor=COLOR_BORDER,
                        lightcolor=COLOR_BORDER, darkcolor=COLOR_BORDER,
                        relief="solid", borderwidth=1)
        style.configure("Card.TLabelframe.Label",
                        background=COLOR_CARD, foreground=COLOR_PRIMARY_DARK,
                        font=FONT_SECTION)

        style.configure("TEntry", fieldbackground="white",
                        bordercolor=COLOR_BORDER, lightcolor=COLOR_BORDER,
                        darkcolor=COLOR_BORDER, insertcolor=COLOR_TEXT,
                        padding=5, font=FONT_BODY)
        style.map("TEntry", bordercolor=[("focus", COLOR_PRIMARY)])

        style.configure("TCheckbutton", background=COLOR_CARD,
                        foreground=COLOR_TEXT, font=FONT_BODY)
        style.configure("TRadiobutton", background=COLOR_CARD,
                        foreground=COLOR_TEXT, font=FONT_BODY)

        style.configure("Treeview", background=COLOR_CARD,
                        fieldbackground=COLOR_CARD, foreground=COLOR_TEXT,
                        rowheight=30, borderwidth=0, font=FONT_BODY)
        style.configure("Treeview.Heading", background=COLOR_BG,
                        foreground=COLOR_TEXT_MUTED, font=FONT_SMALL,
                        borderwidth=0, padding=(10, 7))
        style.map("Treeview.Heading", background=[("active", COLOR_PRIMARY_LIGHT)])

        style.configure("Modern.Horizontal.TProgressbar",
                        background=COLOR_PRIMARY, troughcolor="#EDF1F7",
                        borderwidth=0, thickness=8)

        style.configure("TScrollbar", background="#E8EBF2",
                        troughcolor=COLOR_CARD, borderwidth=0,
                        arrowcolor=COLOR_TEXT_MUTED)

    # ------------------------------------------------------------------
    # 界面构建
    # ------------------------------------------------------------------
    def _create_widgets(self):
        main = tk.Frame(self.root, bg=COLOR_BG)
        main.pack(fill=tk.BOTH, expand=True)

        self._build_sidebar(main)

        content = tk.Frame(main, bg=COLOR_BG)
        content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._build_page_header(content)

        pages_area = tk.Frame(content, bg=COLOR_BG)
        pages_area.pack(fill=tk.BOTH, expand=True)

        for key in PAGE_INFO:
            page = tk.Frame(pages_area, bg=COLOR_BG)
            page.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.pages[key] = page

        self._build_page_files(self.pages["files"])
        self._build_page_rules(self.pages["rules"])
        self._build_page_preview(self.pages["preview"])
        self._build_page_exec(self.pages["exec"])

        self._build_status_bar(content)

    def _build_sidebar(self, parent):
        sidebar = tk.Frame(parent, bg=COLOR_SIDEBAR, width=212,
                           highlightbackground=COLOR_BORDER,
                           highlightthickness=1)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)

        # 品牌区
        brand = tk.Frame(sidebar, bg=COLOR_SIDEBAR)
        brand.pack(fill=tk.X, padx=16, pady=(22, 26))

        logo = tk.Canvas(brand, width=42, height=42, bg=COLOR_SIDEBAR,
                         highlightthickness=0, bd=0)
        logo.pack(side=tk.LEFT)
        rounded_rect(logo, 1, 1, 41, 41, 11, COLOR_PRIMARY)
        draw_icon(logo, "folder", "#FFFFFF", ox=10, oy=10, scale=0.92, width=2.0)
        draw_icon(logo, "sparkle", COLOR_WARNING, ox=24, oy=23, scale=0.52, width=2.0)

        texts = tk.Frame(brand, bg=COLOR_SIDEBAR)
        texts.pack(side=tk.LEFT, padx=(10, 0))
        tk.Label(texts, text=APP_NAME, font=(FONT_FAMILY, 15, "bold"),
                 bg=COLOR_SIDEBAR, fg=COLOR_TEXT).pack(anchor="w")
        tk.Label(texts, text="批量文件重命名", font=FONT_SMALL,
                 bg=COLOR_SIDEBAR, fg=COLOR_TEXT_MUTED).pack(anchor="w")

        # 分组标题
        tk.Label(sidebar, text="工作区", font=FONT_SMALL,
                 bg=COLOR_SIDEBAR, fg="#9CA3AF").pack(anchor="w", padx=20, pady=(0, 8))

        nav_defs = [
            ("files", "文件与选择", "folder"),
            ("rules", "重命名规则", "rules"),
            ("preview", "效果预览", "preview"),
            ("exec", "执行与历史", "play"),
        ]
        nav_holder = tk.Frame(sidebar, bg=COLOR_SIDEBAR)
        nav_holder.pack(fill=tk.X, padx=16)
        for key, text, icon in nav_defs:
            item = NavItem(nav_holder, key, text, icon,
                           command=lambda k=key: self.show_page(k))
            item.pack(fill=tk.X, pady=2)
            self.nav_items[key] = item

        # 侧边栏底部
        bottom = tk.Frame(sidebar, bg=COLOR_SIDEBAR)
        bottom.pack(side=tk.BOTTOM, fill=tk.X, padx=16, pady=18)
        tk.Label(bottom, text="仅使用 Python 标准库", font=FONT_SMALL,
                 bg=COLOR_SIDEBAR, fg="#9CA3AF").pack(anchor="w", pady=(0, 10))

        ModernButton(bottom, text="保存配置", icon="save", style="soft",
                     command=self._save_config, bg=COLOR_SIDEBAR,
                     width=180, height=34).pack(pady=(0, 6))
        ModernButton(bottom, text="关于", icon="info", style="secondary",
                     command=self._show_about, bg=COLOR_SIDEBAR,
                     width=180, height=32).pack()

    def _build_page_header(self, parent):
        header = tk.Frame(parent, bg=COLOR_CARD, height=76,
                          highlightbackground=COLOR_BORDER,
                          highlightthickness=1)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        texts = tk.Frame(header, bg=COLOR_CARD)
        texts.pack(side=tk.LEFT, padx=24)
        tk.Label(texts, textvariable=self.page_title_var,
                 font=FONT_TITLE, bg=COLOR_CARD, fg=COLOR_TEXT).pack(anchor="w")
        tk.Label(texts, textvariable=self.page_subtitle_var,
                 font=FONT_SMALL, bg=COLOR_CARD,
                 fg=COLOR_TEXT_MUTED).pack(anchor="w", pady=(2, 0))

        actions = tk.Frame(header, bg=COLOR_CARD)
        actions.pack(side=tk.RIGHT, padx=24)
        ModernButton(actions, text="选择文件夹", icon="folder",
                     style="primary", command=self.browse_folder,
                     bg=COLOR_CARD, height=36).pack(side=tk.LEFT, padx=5)

    def show_page(self, key):
        """切换页面并同步导航与标题状态。"""
        if key not in self.pages:
            return
        self.pages[key].tkraise()
        self.active_page = key
        title, subtitle = PAGE_INFO[key]
        self.page_title_var.set(title)
        self.page_subtitle_var.set(subtitle)
        for nav_key, item in self.nav_items.items():
            item.set_active(nav_key == key)

    # -------- 页面 1：文件与选择 --------
    def _build_page_files(self, page):
        card1 = ttk.LabelFrame(page, text="选择文件夹", style="Card.TLabelframe",
                               padding=16)
        card1.pack(fill=tk.X, padx=20, pady=(18, 10))

        inner = tk.Frame(card1, bg=COLOR_CARD)
        inner.pack(fill=tk.X)
        inner.columnconfigure(0, weight=1)

        path_entry = ttk.Entry(inner, textvariable=self.folder_path, width=70)
        path_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))

        btn_row = tk.Frame(inner, bg=COLOR_CARD)
        btn_row.grid(row=0, column=1, sticky="e")
        ModernButton(btn_row, text="浏览", icon="folder", style="secondary",
                     command=self.browse_folder, bg=COLOR_CARD,
                     height=32).pack(side=tk.LEFT, padx=4)
        ModernButton(btn_row, text="加载文件", icon="refresh", style="primary",
                     command=self.load_files, bg=COLOR_CARD,
                     height=32).pack(side=tk.LEFT, padx=4)

        filter_row = tk.Frame(card1, bg=COLOR_CARD)
        filter_row.pack(fill=tk.X, pady=(12, 0))
        tk.Label(filter_row, text="扩展名过滤", font=FONT_SMALL,
                 bg=COLOR_CARD, fg=COLOR_TEXT_MUTED).pack(side=tk.LEFT)
        ttk.Entry(filter_row, textvariable=self.filter_var,
                  width=20).pack(side=tk.LEFT, padx=10)
        tk.Label(filter_row, text="例：.png;.jpg，留空表示全部",
                 font=FONT_SMALL, bg=COLOR_CARD,
                 fg="#9CA3AF").pack(side=tk.LEFT, padx=4)
        ModernButton(filter_row, text="应用过滤", icon="filter",
                     style="soft", command=self.load_files,
                     bg=COLOR_CARD, height=30).pack(side=tk.RIGHT, padx=4)

        card2 = ttk.LabelFrame(page, text="选择要重命名的文件",
                               style="Card.TLabelframe", padding=14)
        card2.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        list_container = tk.Frame(card2, bg=COLOR_CARD)
        list_container.pack(fill=tk.BOTH, expand=True)
        list_container.columnconfigure(0, weight=1)
        list_container.rowconfigure(0, weight=1)

        scrollbar = ttk.Scrollbar(list_container)
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.listbox = tk.Listbox(
            list_container, selectmode=tk.MULTIPLE,
            yscrollcommand=scrollbar.set, font=FONT_MONO,
            bg="white", fg=COLOR_TEXT,
            selectbackground=COLOR_PRIMARY, selectforeground="white",
            activestyle="none", borderwidth=0, relief="flat",
            highlightthickness=1, highlightbackground=COLOR_BORDER
        )
        self.listbox.grid(row=0, column=0, sticky="nsew")
        scrollbar.config(command=self.listbox.yview)
        self.listbox.bind("<<ListboxSelect>>", self.on_select)
        self._bind_listbox_context_menu()

        btn_list_frame = tk.Frame(card2, bg=COLOR_CARD)
        btn_list_frame.pack(fill=tk.X, pady=(12, 0))
        ModernButton(btn_list_frame, text="全选", icon="check",
                     style="secondary", command=self.select_all,
                     bg=COLOR_CARD, height=30).pack(side=tk.LEFT, padx=4)
        ModernButton(btn_list_frame, text="反选", style="secondary",
                     command=self.invert_selection,
                     bg=COLOR_CARD, height=30).pack(side=tk.LEFT, padx=4)
        ModernButton(btn_list_frame, text="取消选中", icon="clear",
                     style="secondary", command=self.clear_selection,
                     bg=COLOR_CARD, height=30).pack(side=tk.LEFT, padx=4)

        smart_frame = tk.Frame(page, bg=COLOR_CARD,
                               highlightbackground=COLOR_BORDER,
                               highlightthickness=1)
        smart_frame.pack(fill=tk.X, padx=20, pady=(0, 18))

        inner_smart = tk.Frame(smart_frame, bg=COLOR_CARD)
        inner_smart.pack(fill=tk.X, padx=14, pady=12)

        self.smart_btn = ModernButton(
            inner_smart, text="智能提取规律（选中 2 个以上文件）",
            icon="sparkle", style="primary", command=self.analyze_pattern,
            bg=COLOR_CARD, height=34
        )
        self.smart_btn.pack(side=tk.LEFT, padx=(0, 8))
        ModernButton(inner_smart, text="清除模板", icon="clear",
                     style="secondary", command=self.clear_smart_mode,
                     bg=COLOR_CARD, height=34).pack(side=tk.LEFT, padx=4)

        self.smart_status = tk.Label(inner_smart, text="当前：手动模式",
                                     font=FONT_SMALL, bg=COLOR_CARD,
                                     fg=COLOR_TEXT_MUTED)
        self.smart_status.pack(side=tk.LEFT, padx=18)

        self.count_label = tk.Label(inner_smart,
                                    text="已加载 0 个文件，已选中 0 个",
                                    font=FONT_SMALL, bg=COLOR_CARD,
                                    fg=COLOR_TEXT_MUTED)
        self.count_label.pack(side=tk.RIGHT, padx=6)

    # -------- 页面 2：重命名规则 --------
    def _build_page_rules(self, page):
        self.tab_rules = page

        card_seq = ttk.LabelFrame(page, text="顺序编号重命名（按选中顺序）",
                                  style="Card.TLabelframe", padding=16)
        card_seq.pack(fill=tk.X, padx=20, pady=(18, 12))

        ttk.Checkbutton(card_seq, text="启用顺序编号模式",
                        variable=self.seq_enabled_var,
                        command=self._on_seq_toggle).grid(
            row=0, column=0, columnspan=6, sticky="w", pady=(0, 12))

        ttk.Label(card_seq, text="前缀：").grid(row=1, column=0, sticky="e", padx=6, pady=5)
        ttk.Entry(card_seq, textvariable=self.seq_prefix_var,
                  width=14).grid(row=1, column=1, sticky="w", padx=6, pady=5)

        ttk.Label(card_seq, text="起始数字：").grid(row=1, column=2, sticky="e", padx=6, pady=5)
        ttk.Entry(card_seq, textvariable=self.seq_start_var,
                  width=8).grid(row=1, column=3, sticky="w", padx=6, pady=5)

        ttk.Label(card_seq, text="数字位数：").grid(row=2, column=0, sticky="e", padx=6, pady=5)
        ttk.Entry(card_seq, textvariable=self.seq_digits_var,
                  width=8).grid(row=2, column=1, sticky="w", padx=6, pady=5)

        ttk.Label(card_seq, text="后缀：").grid(row=2, column=2, sticky="e", padx=6, pady=5)
        ttk.Entry(card_seq, textvariable=self.seq_suffix_var,
                  width=14).grid(row=2, column=3, sticky="w", padx=6, pady=5)

        tk.Label(card_seq,
                 text="示例：前缀=图片，起始=1，位数=2 → 图片01、图片02；位数为 1 时不补零",
                 font=FONT_SMALL, bg=COLOR_CARD,
                 fg=COLOR_TEXT_MUTED).grid(row=3, column=0, columnspan=6,
                                           sticky="w", pady=(12, 0))

        self._set_seq_widgets_state(False)

        ttk.Separator(page, orient="horizontal").pack(fill=tk.X, padx=20, pady=16)

        card_manual = ttk.LabelFrame(
            page, text="手动规则（智能模式 / 顺序模式生效时将被忽略）",
            style="Card.TLabelframe", padding=16)
        card_manual.pack(fill=tk.X, padx=20, pady=(0, 18))

        ttk.Radiobutton(card_manual, text="提取文件名中的数字部分",
                        variable=self.mode_var, value="数字").grid(
            row=0, column=0, sticky="w", padx=6, pady=5)
        ttk.Radiobutton(card_manual, text="自定义正则提取（需包含捕获组）",
                        variable=self.mode_var, value="正则").grid(
            row=1, column=0, sticky="w", padx=6, pady=5)

        ttk.Label(card_manual, text="正则表达式：").grid(
            row=1, column=1, sticky="e", padx=6, pady=5)
        ttk.Entry(card_manual, textvariable=self.regex_var,
                  width=28).grid(row=1, column=2, sticky="w", padx=6, pady=5)

        ttk.Label(card_manual, text="前缀：").grid(
            row=2, column=0, sticky="e", padx=6, pady=5)
        ttk.Entry(card_manual, textvariable=self.prefix_var,
                  width=14).grid(row=2, column=1, sticky="w", padx=6, pady=5)

        ttk.Label(card_manual, text="后缀：").grid(
            row=2, column=2, sticky="e", padx=6, pady=5)
        ttk.Entry(card_manual, textvariable=self.suffix_var,
                  width=14).grid(row=2, column=3, sticky="w", padx=6, pady=5)

        tk.Label(card_manual,
                 text="提示：正则如 (\\d+) 会提取第一个数字组；新文件名 = 前缀 + 提取内容 + 后缀 + 原扩展名",
                 font=FONT_SMALL, bg=COLOR_CARD,
                 fg=COLOR_TEXT_MUTED).grid(row=3, column=0, columnspan=6,
                                           sticky="w", pady=(12, 0))

    # -------- 页面 3：预览 --------
    def _build_page_preview(self, page):
        card = ttk.LabelFrame(
            page, text="重命名预览（橙色表示新文件名已存在，将跳过）",
            style="Card.TLabelframe", padding=12)
        card.pack(fill=tk.BOTH, expand=True, padx=20, pady=18)

        tree_container = tk.Frame(card, bg=COLOR_CARD)
        tree_container.pack(fill=tk.BOTH, expand=True)
        tree_container.columnconfigure(0, weight=1)
        tree_container.rowconfigure(0, weight=1)

        columns = ("old", "new", "status")
        self.preview_tree = ttk.Treeview(
            tree_container, columns=columns, show="headings",
            selectmode="extended", height=12)
        self.preview_tree.heading("old", text="原文件名")
        self.preview_tree.heading("new", text="新文件名")
        self.preview_tree.heading("status", text="状态")
        self.preview_tree.column("old", width=360, minwidth=200, anchor="w")
        self.preview_tree.column("new", width=360, minwidth=200, anchor="w")
        self.preview_tree.column("status", width=150, minwidth=110, anchor="center")

        vsb = ttk.Scrollbar(tree_container, orient="vertical",
                            command=self.preview_tree.yview)
        hsb = ttk.Scrollbar(tree_container, orient="horizontal",
                            command=self.preview_tree.xview)
        self.preview_tree.configure(yscrollcommand=vsb.set,
                                    xscrollcommand=hsb.set)
        self.preview_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        self.preview_tree.tag_configure(
            "conflict", background=COLOR_CONFLICT_BG,
            foreground=COLOR_CONFLICT_TEXT)
        self.preview_tree.tag_configure("ok", background="white",
                                        foreground=COLOR_TEXT)
        self.preview_tree.tag_configure("alt", background=COLOR_ROW_ALT,
                                        foreground=COLOR_TEXT)

        btn_frame = tk.Frame(card, bg=COLOR_CARD)
        btn_frame.pack(fill=tk.X, side=tk.BOTTOM, pady=(10, 0))
        ModernButton(btn_frame, text="生成预览", icon="preview",
                     style="primary", command=self.generate_preview,
                     bg=COLOR_CARD, height=34).pack(side=tk.LEFT, padx=4)
        ModernButton(btn_frame, text="清空预览", icon="clear",
                     style="secondary", command=self.clear_preview,
                     bg=COLOR_CARD, height=34).pack(side=tk.LEFT, padx=4)
        ModernButton(btn_frame, text="在资源管理器中打开", icon="external",
                     style="secondary", command=self._open_folder_in_explorer,
                     bg=COLOR_CARD, height=34).pack(side=tk.RIGHT, padx=4)

    # -------- 页面 4：执行与历史 --------
    def _build_page_exec(self, page):
        card_exec = ttk.LabelFrame(page, text="执行重命名",
                                   style="Card.TLabelframe", padding=16)
        card_exec.pack(fill=tk.X, padx=20, pady=(18, 12))

        btn_row = tk.Frame(card_exec, bg=COLOR_CARD)
        btn_row.pack(fill=tk.X)

        self.rename_btn = ModernButton(
            btn_row, text="执行重命名", icon="play", style="success",
            command=self.execute_rename, bg=COLOR_CARD, height=38)
        self.rename_btn.pack(side=tk.LEFT, padx=5)

        self.undo_btn = ModernButton(
            btn_row, text="撤销上次重命名", icon="undo", style="danger",
            command=self.undo_last_rename, bg=COLOR_CARD, height=38)
        self.undo_btn.pack(side=tk.LEFT, padx=5)

        ModernButton(btn_row, text="刷新文件列表", icon="refresh",
                     style="secondary", command=self.load_files,
                     bg=COLOR_CARD, height=38).pack(side=tk.LEFT, padx=5)

        prog_frame = tk.Frame(card_exec, bg=COLOR_CARD)
        prog_frame.pack(fill=tk.X, pady=(16, 0))
        prog_frame.columnconfigure(0, weight=1)
        self.progress = ttk.Progressbar(
            prog_frame, orient="horizontal", length=400, mode="determinate",
            style="Modern.Horizontal.TProgressbar")
        self.progress.grid(row=0, column=0, sticky="ew")

        card_hist = ttk.LabelFrame(page, text="操作历史",
                                   style="Card.TLabelframe", padding=14)
        card_hist.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 18))

        hist_container = tk.Frame(card_hist, bg=COLOR_CARD)
        hist_container.pack(fill=tk.BOTH, expand=True)
        hist_container.columnconfigure(0, weight=1)
        hist_container.rowconfigure(0, weight=1)

        self.history_list = tk.Listbox(
            hist_container, font=FONT_MONO, bg="white", fg=COLOR_TEXT,
            borderwidth=0, relief="flat", highlightthickness=1,
            highlightbackground=COLOR_BORDER, height=10)
        self.history_list.grid(row=0, column=0, sticky="nsew")

        hist_scroll = ttk.Scrollbar(hist_container, orient="vertical",
                                    command=self.history_list.yview)
        hist_scroll.grid(row=0, column=1, sticky="ns")
        self.history_list.configure(yscrollcommand=hist_scroll.set)

        ModernButton(card_hist, text="清空历史", icon="trash",
                     style="secondary", command=self.clear_history,
                     bg=COLOR_CARD, height=30).pack(anchor="e", pady=(10, 0))

    def _build_status_bar(self, parent):
        status_frame = tk.Frame(parent, bg=COLOR_CARD, height=30,
                                highlightbackground=COLOR_BORDER,
                                highlightthickness=1)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        status_frame.pack_propagate(False)

        self.status_var = tk.StringVar(value="就绪")
        tk.Label(status_frame, textvariable=self.status_var,
                 bg=COLOR_CARD, fg=COLOR_TEXT_MUTED,
                 font=FONT_SMALL, anchor="w").pack(side=tk.LEFT, padx=16, pady=5)

        tk.Label(status_frame, text="单文件 · 标准库实现",
                 bg=COLOR_CARD, fg="#9CA3AF",
                 font=FONT_SMALL, anchor="e").pack(side=tk.RIGHT, padx=16, pady=5)

    # ------------------------------------------------------------------
    # 右键菜单与列表交互
    # ------------------------------------------------------------------
    def _bind_listbox_context_menu(self):
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="全选", command=self.select_all)
        self.context_menu.add_command(label="反选", command=self.invert_selection)
        self.context_menu.add_command(label="取消选中", command=self.clear_selection)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="在资源管理器中显示",
                                      command=self._show_selected_in_explorer)

        self.listbox.bind("<Button-3>", self._show_context_menu)
        self.listbox.bind("<Double-Button-1>", self._on_double_click)

    def _show_context_menu(self, event):
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()

    def _on_double_click(self, event):
        index = self.listbox.nearest(event.y)
        if index in self.selected_indices:
            self.listbox.selection_clear(index)
        else:
            self.listbox.selection_set(index)
        self.on_select(None)

    def _show_selected_in_explorer(self):
        if self.folder_path.get() and os.name == "nt":
            os.startfile(self.folder_path.get())

    def _open_folder_in_explorer(self):
        if self.folder_path.get() and os.name == "nt":
            os.startfile(self.folder_path.get())

    # ------------------------------------------------------------------
    # 状态刷新
    # ------------------------------------------------------------------
    def _update_counts(self):
        total = len(self.all_files)
        selected = len(self.selected_indices)
        if self.count_label:
            self.count_label.config(text=f"已加载 {total} 个文件，已选中 {selected} 个")

    def _update_undo_button_state(self):
        if self.undo_btn:
            self.undo_btn.set_state("normal" if self.undo_stack else "disabled")

    def _set_seq_widgets_state(self, enabled: bool):
        for child in self.tab_rules.winfo_children():
            self._set_entry_state_recursive(child, enabled)

    def _set_entry_state_recursive(self, widget, enabled: bool):
        try:
            if isinstance(widget, ttk.Entry):
                tv = widget.cget("textvariable")
                if tv in (str(self.seq_prefix_var), str(self.seq_start_var),
                          str(self.seq_digits_var), str(self.seq_suffix_var)):
                    widget.config(state="normal" if enabled else "disabled")
            for child in widget.winfo_children():
                self._set_entry_state_recursive(child, enabled)
        except (tk.TclError, AttributeError):
            pass

    # ------------------------------------------------------------------
    # 文件操作
    # ------------------------------------------------------------------
    def browse_folder(self):
        path = filedialog.askdirectory(title="选择要重命名文件的文件夹")
        if path:
            self.folder_path.set(path)
            self.load_files()

    def load_files(self):
        folder = self.folder_path.get()
        if not folder:
            return
        allowed_exts = parse_extensions(self.filter_var.get())

        try:
            all_names = os.listdir(folder)
        except Exception as e:
            messagebox.showerror("错误", f"无法读取文件夹：{e}")
            return

        self.all_files = []
        for name in all_names:
            full_path = os.path.join(folder, name)
            if not os.path.isfile(full_path):
                continue
            if allowed_exts:
                ext = os.path.splitext(name)[1].lower()
                if ext not in allowed_exts:
                    continue
            self.all_files.append(name)

        self.all_files.sort(key=natural_sort_key)

        self.listbox.delete(0, tk.END)
        for f in self.all_files:
            self.listbox.insert(tk.END, f)
        self.selected_indices.clear()
        self._update_counts()
        self.status_var.set(f"已加载 {len(self.all_files)} 个文件")
        self.show_page("files")

    def on_select(self, event):
        self.selected_indices = set(self.listbox.curselection())
        self._update_counts()

    def select_all(self):
        self.listbox.selection_set(0, tk.END)
        self.selected_indices = set(range(len(self.all_files)))
        self._update_counts()

    def clear_selection(self):
        self.listbox.selection_clear(0, tk.END)
        self.selected_indices.clear()
        self._update_counts()

    def invert_selection(self):
        for i in range(len(self.all_files)):
            if self.listbox.selection_includes(i):
                self.listbox.selection_clear(i)
            else:
                self.listbox.selection_set(i)
        self.selected_indices = set(self.listbox.curselection())
        self._update_counts()

    # ------------------------------------------------------------------
    # 智能提取
    # ------------------------------------------------------------------
    def analyze_pattern(self):
        selected = [self.all_files[i] for i in self.selected_indices]
        if len(selected) < 2:
            messagebox.showwarning("提示", "请至少选择 2 个文件作为样本，才能分析共同规律。")
            return

        stems = []
        for f in selected:
            base, _ = os.path.splitext(f)
            stems.append(base)

        prefix = os.path.commonprefix(stems)
        remains = [s[len(prefix):] for s in stems]
        if remains and any(remains):
            common_rev = os.path.commonprefix([r[::-1] for r in remains])
            suffix = common_rev[::-1] if common_rev else ""
        else:
            suffix = ""

        var_parts = []
        for s in stems:
            core = s
            if prefix and core.startswith(prefix):
                core = core[len(prefix):]
            if suffix and core.endswith(suffix):
                core = core[:-len(suffix)]
            var_parts.append(core)

        if len(set(var_parts)) == 1 and var_parts[0] == "":
            messagebox.showinfo("提示", "所选文件没有变化部分（文件名完全相同），无法提取规律。")
            return

        SmartTemplateWindow(self, stems, prefix, suffix, var_parts, selected)

    def apply_smart_template(self, template: str, prefix: str, suffix: str,
                             digits_only: bool):
        self.smart_template = template
        self.smart_prefix = prefix
        self.smart_suffix = suffix
        self.smart_digits_only = digits_only
        if self.seq_enabled_var.get():
            self.seq_enabled_var.set(False)
            self._set_seq_widgets_state(False)
        if self.smart_status:
            self.smart_status.config(text=f"当前：智能模式 ({template})",
                                     foreground=COLOR_PRIMARY_DARK)
        self.status_var.set("智能模板已应用，请切换到“效果预览”页面查看结果")
        self.show_page("preview")

    def clear_smart_mode(self):
        self.smart_template = None
        self.smart_prefix = ""
        self.smart_suffix = ""
        self.smart_digits_only = False
        if not self.seq_enabled_var.get():
            if self.smart_status:
                self.smart_status.config(text="当前：手动模式",
                                         foreground=COLOR_TEXT_MUTED)
        self.status_var.set("已切换回手动模式")

    # ------------------------------------------------------------------
    # 顺序编号
    # ------------------------------------------------------------------
    def _on_seq_toggle(self):
        enabled = self.seq_enabled_var.get()
        self._set_seq_widgets_state(enabled)
        if enabled:
            if self.smart_status:
                self.smart_status.config(text="当前：顺序编号模式",
                                         foreground=COLOR_SUCCESS_DARK)
            if self.smart_template:
                self.clear_smart_mode()
                if self.smart_status:
                    self.smart_status.config(text="当前：顺序编号模式",
                                             foreground=COLOR_SUCCESS_DARK)
            self.status_var.set("已启用顺序编号模式")
        else:
            if self.smart_template:
                if self.smart_status:
                    self.smart_status.config(
                        text=f"当前：智能模式 ({self.smart_template})",
                        foreground=COLOR_PRIMARY_DARK)
            else:
                if self.smart_status:
                    self.smart_status.config(text="当前：手动模式",
                                             foreground=COLOR_TEXT_MUTED)
            self.status_var.set("已关闭顺序编号模式")

    def _generate_seq_names(self, selected_files):
        try:
            start_num = int(self.seq_start_var.get().strip() or "1")
            digits = int(self.seq_digits_var.get().strip() or "1")
        except ValueError:
            messagebox.showerror("错误", "起始数字和位数必须为有效整数")
            return None, ["起始数字或位数格式错误"]

        if digits < 1:
            digits = 1
        if start_num < 0:
            start_num = 1

        prefix = self.seq_prefix_var.get().strip()
        suffix = self.seq_suffix_var.get().strip()

        results = {}
        errors = []
        for idx, fname in enumerate(selected_files):
            base, ext = os.path.splitext(fname)
            num = start_num + idx
            num_str = str(num) if digits == 1 else str(num).zfill(digits)
            new_name = f"{prefix}{num_str}{suffix}{ext}"
            results[fname] = new_name
        return results, errors

    # ------------------------------------------------------------------
    # 预览生成
    # ------------------------------------------------------------------
    def generate_preview(self):
        selected_files = [self.all_files[i] for i in self.selected_indices]
        if not selected_files:
            messagebox.showwarning("提示", "请先在文件列表中选择要重命名的文件")
            return

        folder = self.folder_path.get()
        existing = set(os.listdir(folder)) if folder else set()

        self.preview_dict = {}

        if self.seq_enabled_var.get():
            seq_results, seq_errors = self._generate_seq_names(selected_files)
            if seq_results is None:
                self._show_preview_errors("顺序编号模式配置错误：\n" + "\n".join(seq_errors))
                return
            self.preview_dict = seq_results
        elif self.smart_template:
            for fname in selected_files:
                base, ext = os.path.splitext(fname)
                core = base
                if self.smart_prefix and core.startswith(self.smart_prefix):
                    core = core[len(self.smart_prefix):]
                if self.smart_suffix and core.endswith(self.smart_suffix):
                    core = core[:-len(self.smart_suffix)]
                var = core
                if self.smart_digits_only:
                    m = re.search(r"\d+", var)
                    var = m.group() if m else var
                new_base = self.smart_template.replace("{var}", var)
                self.preview_dict[fname] = new_base + ext
        else:
            mode = self.mode_var.get()
            prefix = self.prefix_var.get()
            suffix = self.suffix_var.get()
            for fname in selected_files:
                base, ext = os.path.splitext(fname)
                if mode == "数字":
                    m = re.search(r"(\d+)", base)
                    if m:
                        core = m.group(1)
                    else:
                        continue
                else:
                    pattern = self.regex_var.get().strip()
                    if not pattern:
                        continue
                    try:
                        m = re.search(pattern, base)
                    except re.error:
                        continue
                    if m and m.groups():
                        core = m.group(1)
                    else:
                        continue
                self.preview_dict[fname] = f"{prefix}{core}{suffix}{ext}"

        self._render_preview(existing)
        self.show_page("preview")

    def _show_preview_errors(self, msg: str):
        self.preview_tree.delete(*self.preview_tree.get_children())
        self.preview_tree.insert("", tk.END, values=("错误", msg, ""),
                                 tags=("conflict",))
        if self.status_var:
            self.status_var.set("预览生成失败")

    def _render_preview(self, existing: set[str]):
        if self.preview_tree:
            self.preview_tree.delete(*self.preview_tree.get_children())

        folder = self.folder_path.get()
        for i, (old, new) in enumerate(self.preview_dict.items()):
            if new == old:
                status = "无变化"
                tag = "alt"
            elif new in existing:
                status = "已存在，将跳过"
                tag = "conflict"
            else:
                status = "可重命名"
                tag = "ok" if i % 2 == 0 else "alt"
            self.preview_tree.insert("", tk.END,
                                     values=(old, new, status), tags=(tag,))

        count = len(self.preview_dict)
        conflict_count = sum(
            1 for new in self.preview_dict.values()
            if new in existing and new != self._old_for_new(new)
        )
        if self.status_var:
            self.status_var.set(f"预览：{count} 个文件，{conflict_count} 个存在名称冲突")
        if self.count_label:
            self.count_label.config(text=f"预览 {count} 个文件")

    def _old_for_new(self, new_name: str) -> str:
        for old, new in self.preview_dict.items():
            if new == new_name:
                return old
        return ""

    def clear_preview(self):
        if self.preview_tree:
            self.preview_tree.delete(*self.preview_tree.get_children())
        self.preview_dict.clear()
        self.status_var.set("预览已清空")

    # ------------------------------------------------------------------
    # 执行重命名
    # ------------------------------------------------------------------
    def execute_rename(self):
        if not self.preview_dict:
            messagebox.showinfo("提示", "请先生成预览，确认无误后再执行")
            return

        folder = self.folder_path.get()
        if not folder:
            messagebox.showerror("错误", "未指定文件夹")
            return

        count = len(self.preview_dict)
        if not messagebox.askyesno(
                "确认执行",
                f"即将重命名 {count} 个文件，操作不可直接撤销（除非使用“撤销上次重命名”）。\n\n是否继续？"):
            return

        success = 0
        fail = 0
        skipped = 0
        total = count
        self.progress["maximum"] = total
        self.progress["value"] = 0

        existing = set(os.listdir(folder))

        for i, (old_name, new_name) in enumerate(self.preview_dict.items()):
            old_path = os.path.join(folder, old_name)
            new_path = os.path.join(folder, new_name)

            if old_name == new_name:
                skipped += 1
                self.progress["value"] = i + 1
                self.root.update_idletasks()
                continue

            if new_name in existing:
                skipped += 1
                self.progress["value"] = i + 1
                self.root.update_idletasks()
                continue

            try:
                os.rename(old_path, new_path)
                self.undo_stack.append((folder, old_name, new_name))
                success += 1
            except Exception:
                fail += 1

            self.progress["value"] = i + 1
            self.root.update_idletasks()

        self._update_undo_button_state()
        self._add_history(f"执行重命名：成功 {success}，失败/跳过 {fail + skipped}")
        messagebox.showinfo("完成", f"重命名完成！\n成功：{success}\n失败/跳过：{fail + skipped}")

        self.load_files()
        self.clear_preview()
        self.progress["value"] = 0

    def undo_last_rename(self):
        if not self.undo_stack:
            messagebox.showinfo("提示", "没有可撤销的操作")
            return

        folder = self.folder_path.get()
        if not folder:
            messagebox.showerror("错误", "未指定文件夹")
            return

        if not messagebox.askyesno(
                "确认撤销",
                f"将撤销最近的 {len(self.undo_stack)} 个重命名操作，是否继续？"):
            return

        success = 0
        fail = 0
        for fol, old_name, new_name in reversed(self.undo_stack):
            old_path = os.path.join(fol, old_name)
            new_path = os.path.join(fol, new_name)
            if not os.path.exists(new_path):
                fail += 1
                continue
            try:
                os.rename(new_path, old_path)
                success += 1
            except Exception:
                fail += 1

        self.undo_stack.clear()
        self._update_undo_button_state()
        self._add_history(f"撤销重命名：成功 {success}，失败 {fail}")
        messagebox.showinfo("完成", f"撤销完成！\n成功：{success}\n失败：{fail}")
        self.load_files()
        self.clear_preview()

    # ------------------------------------------------------------------
    # 历史记录
    # ------------------------------------------------------------------
    def _add_history(self, text: str):
        if self.history_list:
            self.history_list.insert(tk.END, text)
            self.history_list.see(tk.END)

    def clear_history(self):
        if self.history_list:
            self.history_list.delete(0, tk.END)

    # ------------------------------------------------------------------
    # 配置保存与加载
    # ------------------------------------------------------------------
    def _save_config(self, show_message=True):
        config = {
            "folder_path": self.folder_path.get(),
            "filter_var": self.filter_var.get(),
            "mode_var": self.mode_var.get(),
            "regex_var": self.regex_var.get(),
            "prefix_var": self.prefix_var.get(),
            "suffix_var": self.suffix_var.get(),
            "smart_template": self.smart_template,
            "smart_prefix": self.smart_prefix,
            "smart_suffix": self.smart_suffix,
            "smart_digits_only": self.smart_digits_only,
            "seq_enabled": self.seq_enabled_var.get(),
            "seq_prefix": self.seq_prefix_var.get(),
            "seq_start": self.seq_start_var.get(),
            "seq_digits": self.seq_digits_var.get(),
            "seq_suffix": self.seq_suffix_var.get(),
        }
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            if show_message:
                messagebox.showinfo("保存成功", f"配置已保存到 {CONFIG_FILE}")
        except Exception as e:
            if show_message:
                messagebox.showerror("保存失败", str(e))

    def _load_config(self):
        if not os.path.exists(CONFIG_FILE):
            return
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                config = json.load(f)
            self.folder_path.set(config.get("folder_path", ""))
            self.filter_var.set(config.get("filter_var", ""))
            self.mode_var.set(config.get("mode_var", "数字"))
            self.regex_var.set(config.get("regex_var", r"(\d+)"))
            self.prefix_var.set(config.get("prefix_var", "文件"))
            self.suffix_var.set(config.get("suffix_var", ""))
            self.smart_template = config.get("smart_template")
            self.smart_prefix = config.get("smart_prefix", "")
            self.smart_suffix = config.get("smart_suffix", "")
            self.smart_digits_only = config.get("smart_digits_only", False)
            self.seq_enabled_var.set(config.get("seq_enabled", False))
            self.seq_prefix_var.set(config.get("seq_prefix", "图片"))
            self.seq_start_var.set(config.get("seq_start", "1"))
            self.seq_digits_var.set(config.get("seq_digits", "1"))
            self.seq_suffix_var.set(config.get("seq_suffix", ""))

            if self.smart_template and self.smart_status:
                self.smart_status.config(
                    text=f"当前：智能模式 ({self.smart_template})",
                    foreground=COLOR_PRIMARY_DARK)
            if self.seq_enabled_var.get():
                self._set_seq_widgets_state(True)
                if self.smart_status:
                    self.smart_status.config(text="当前：顺序编号模式",
                                             foreground=COLOR_SUCCESS_DARK)
        except Exception:
            pass

    def _on_close(self):
        try:
            self._save_config(show_message=False)
        except Exception:
            pass
        self.root.destroy()

    # ------------------------------------------------------------------
    # 关于
    # ------------------------------------------------------------------
    def _show_about(self):
        about = (
            f"{APP_NAME} · 批量文件重命名工具\n\n"
            "基于 Python 标准库 tkinter 开发，单文件即可运行。\n\n"
            "主要功能：\n"
            "• 智能提取文件名共同规律（前缀 / 变化部分 / 后缀）\n"
            "• 手动规则：提取数字 / 自定义正则\n"
            "• 顺序编号重命名（支持补零、前缀、后缀）\n"
            "• 文件扩展名过滤与自然排序\n"
            "• 效果预览与名称冲突检测\n"
            "• 撤销上次重命名操作\n"
            "• 配置自动保存与加载\n\n"
            "无需安装任何第三方依赖。"
        )
        messagebox.showinfo("关于", about)


# ---------------------------------------------------------------------------
# 智能模板弹窗
# ---------------------------------------------------------------------------
class SmartTemplateWindow(tk.Toplevel):
    def __init__(self, parent_app: BatchRenameApp, stems, prefix, suffix,
                 var_parts, sample_files):
        super().__init__(parent_app.root)
        self.parent_app = parent_app
        self.stems = stems
        self.prefix = prefix
        self.suffix = suffix
        self.var_parts = var_parts
        self.sample_files = sample_files

        self.title("智能提取 · 文件名规律分析")
        self.geometry("720x680")
        self.resizable(False, False)
        self.configure(bg=COLOR_BG)
        _apply_window_icon(self)

        self.transient(parent_app.root)
        self.grab_set()

        self.template_var = tk.StringVar(value=f"{prefix}{{var}}{suffix}")
        self.digits_only_var = tk.BooleanVar(value=False)

        self._create_content()
        self.update_preview()

        self.update_idletasks()
        x = parent_app.root.winfo_rootx() + (parent_app.root.winfo_width() - 720) // 2
        y = parent_app.root.winfo_rooty() + (parent_app.root.winfo_height() - 680) // 2
        self.geometry(f"720x680+{max(x, 0)}+{max(y, 0)}")

    def _create_content(self):
        # 分析结果卡片
        card_info = tk.Frame(self, bg=COLOR_CARD,
                             highlightbackground=COLOR_BORDER,
                             highlightthickness=1)
        card_info.pack(fill=tk.X, padx=18, pady=(16, 8))
        inner = tk.Frame(card_info, bg=COLOR_CARD)
        inner.pack(fill=tk.X, padx=16, pady=14)

        head = tk.Frame(inner, bg=COLOR_CARD)
        head.pack(fill=tk.X, pady=(0, 10))
        icon = tk.Canvas(head, width=22, height=22, bg=COLOR_CARD,
                         highlightthickness=0, bd=0)
        icon.pack(side=tk.LEFT, padx=(0, 8))
        draw_icon(icon, "sparkle", COLOR_PRIMARY, ox=-1, oy=-1, scale=0.95)
        tk.Label(head, text="分析结果", font=FONT_SECTION,
                 bg=COLOR_CARD, fg=COLOR_TEXT).pack(side=tk.LEFT)

        tk.Label(inner, text=f"共同前缀：“{self.prefix}”",
                 bg=COLOR_CARD, fg=COLOR_TEXT,
                 font=FONT_BODY).pack(anchor="w", pady=2)
        tk.Label(inner, text=f"共同后缀：“{self.suffix}”",
                 bg=COLOR_CARD, fg=COLOR_TEXT,
                 font=FONT_BODY).pack(anchor="w", pady=2)

        var_examples = ", ".join(self.var_parts[:5])
        if len(self.var_parts) > 5:
            var_examples += f" … （共 {len(self.var_parts)} 个）"
        tk.Label(inner, text=f"变化部分示例：{var_examples}",
                 bg=COLOR_CARD, fg=COLOR_PRIMARY_DARK,
                 font=FONT_BODY).pack(anchor="w", pady=(6, 0))

        # 模板编辑卡片
        card_opt = tk.Frame(self, bg=COLOR_CARD,
                            highlightbackground=COLOR_BORDER,
                            highlightthickness=1)
        card_opt.pack(fill=tk.X, padx=18, pady=8)
        inner2 = tk.Frame(card_opt, bg=COLOR_CARD)
        inner2.pack(fill=tk.X, padx=16, pady=14)

        tk.Label(inner2, text="自定义新文件名格式", font=FONT_SECTION,
                 bg=COLOR_CARD, fg=COLOR_TEXT).pack(anchor="w")
        tk.Label(inner2,
                 text="使用 {var} 代表变化部分，例如：文件{var} → 文件01.png",
                 bg=COLOR_CARD, fg=COLOR_TEXT_MUTED,
                 font=FONT_SMALL).pack(anchor="w", pady=(2, 10))

        row = tk.Frame(inner2, bg=COLOR_CARD)
        row.pack(fill=tk.X)
        tk.Label(row, text="模板：", bg=COLOR_CARD, fg=COLOR_TEXT,
                 font=FONT_BODY).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Entry(row, textvariable=self.template_var,
                  width=48).pack(side=tk.LEFT)

        ttk.Checkbutton(
            inner2, text="仅保留变化部分中的数字（如 abc123 → 123）",
            variable=self.digits_only_var,
            command=self.update_preview).pack(anchor="w", pady=(10, 0))

        # 预览卡片
        card_prev = tk.Frame(self, bg=COLOR_CARD,
                             highlightbackground=COLOR_BORDER,
                             highlightthickness=1)
        card_prev.pack(fill=tk.BOTH, expand=True, padx=18, pady=8)
        inner3 = tk.Frame(card_prev, bg=COLOR_CARD)
        inner3.pack(fill=tk.BOTH, expand=True, padx=16, pady=14)

        head2 = tk.Frame(inner3, bg=COLOR_CARD)
        head2.pack(fill=tk.X, pady=(0, 8))
        icon2 = tk.Canvas(head2, width=22, height=22, bg=COLOR_CARD,
                          highlightthickness=0, bd=0)
        icon2.pack(side=tk.LEFT, padx=(0, 8))
        draw_icon(icon2, "preview", COLOR_PRIMARY, ox=-1, oy=-1, scale=0.95)
        tk.Label(head2, text="效果预览", font=FONT_SECTION,
                 bg=COLOR_CARD, fg=COLOR_TEXT).pack(side=tk.LEFT)

        list_container = tk.Frame(inner3, bg=COLOR_CARD)
        list_container.pack(fill=tk.BOTH, expand=True)
        list_container.columnconfigure(0, weight=1)
        list_container.rowconfigure(0, weight=1)

        scroll = ttk.Scrollbar(list_container)
        scroll.grid(row=0, column=1, sticky="ns")

        self.preview_listbox = tk.Listbox(
            list_container, height=7, font=FONT_MONO, bg="white",
            fg=COLOR_TEXT, selectbackground=COLOR_PRIMARY,
            selectforeground="white", borderwidth=0, relief="flat",
            highlightthickness=1, highlightbackground=COLOR_BORDER)
        self.preview_listbox.grid(row=0, column=0, sticky="nsew")
        scroll.config(command=self.preview_listbox.yview)

        # 底部按钮
        btn_frame = tk.Frame(self, bg=COLOR_BG)
        btn_frame.pack(fill=tk.X, padx=18, pady=(4, 14))
        ModernButton(btn_frame, text="取消", command=self.destroy,
                     style="secondary", bg=COLOR_BG,
                     height=36).pack(side=tk.RIGHT, padx=6)
        ModernButton(btn_frame, text="确认并应用模板", command=self.confirm,
                     style="success", icon="check", bg=COLOR_BG,
                     height=36).pack(side=tk.RIGHT, padx=6)

        self.template_var.trace_add("write", lambda *args: self.update_preview())

    def update_preview(self):
        self.preview_listbox.delete(0, tk.END)
        template = self.template_var.get()
        digits_only = self.digits_only_var.get()

        for i, stem in enumerate(self.stems):
            var = self.var_parts[i]
            if digits_only:
                m = re.search(r"\d+", var)
                var = m.group() if m else var
            new_stem = template.replace("{var}", var)
            _, ext = os.path.splitext(self.sample_files[i])
            new_name = new_stem + ext
            self.preview_listbox.insert(
                tk.END, f"{self.sample_files[i]}  →  {new_name}")

    def confirm(self):
        template = self.template_var.get()
        if "{var}" not in template:
            messagebox.showwarning(
                "警告", "模板中必须包含 {var} 占位符，否则所有文件名将完全相同！")
            return
        self.parent_app.apply_smart_template(
            template, self.prefix, self.suffix, self.digits_only_var.get())
        self.destroy()


# ---------------------------------------------------------------------------
# 入口
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = BatchRenameApp(root)
    root.mainloop()
