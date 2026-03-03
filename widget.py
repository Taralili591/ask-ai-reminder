import tkinter as tk
import webbrowser
import json
import os

W, H = 230, 115
COLOR1 = "#7C3AED"
COLOR2 = "#2563EB"
CONFIG_FILE = os.path.join(os.path.dirname(__file__), "config.json")

AI_OPTIONS = [
    ("Claude",   "https://claude.ai"),
    ("ChatGPT",  "https://chatgpt.com"),
    ("Gemini",   "https://gemini.google.com"),
    ("豆包",     "https://www.doubao.com"),
    ("千问",     "https://tongyi.aliyun.com"),
    ("元宝",     "https://yuanbao.tencent.com"),
]


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def rgb_to_hex(r, g, b):
    return f"#{int(r):02x}{int(g):02x}{int(b):02x}"


def draw_gradient(canvas, width, height, c1, c2):
    r1, g1, b1 = hex_to_rgb(c1)
    r2, g2, b2 = hex_to_rgb(c2)
    for i in range(width):
        t = i / width
        color = rgb_to_hex(r1+(r2-r1)*t, g1+(g2-g1)*t, b1+(b2-b1)*t)
        canvas.create_line(i, 0, i, height, fill=color)


def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE) as f:
            return json.load(f)
    return None


def save_config(name, url):
    with open(CONFIG_FILE, "w") as f:
        json.dump({"name": name, "url": url}, f)


# ── 首次设置窗口 ──────────────────────────────────────────────
class SetupWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("选择你常用的 AI")
        self.root.resizable(False, False)
        self.root.attributes("-topmost", True)

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"280x420+{(sw-280)//2}+{(sh-420)//2}")
        self.root.configure(bg="#F5F3FF")

        self.selected = tk.StringVar(value=AI_OPTIONS[0][0])
        self._build()

    def _build(self):
        tk.Label(self.root, text="👋 欢迎使用问AI小助手",
                 font=("PingFang SC", 13, "bold"),
                 bg="#F5F3FF", fg="#1E1B4B").pack(pady=(24, 4))

        tk.Label(self.root, text="选择你最常用的 AI，\n之后一键直达。",
                 font=("PingFang SC", 10), bg="#F5F3FF",
                 fg="#6B7280", justify="center").pack(pady=(0, 12))

        # 按钮固定在底部，先 pack（用 Label 避免 macOS 忽略背景色）
        btn = tk.Label(self.root, text="确定，开始使用 →",
                       font=("PingFang SC", 11, "bold"),
                       bg="#4C1D95", fg="white",
                       pady=10, cursor="hand2")
        btn.pack(side="bottom", padx=30, pady=20, fill="x")
        btn.bind("<Button-1>", lambda e: self._confirm())
        btn.bind("<Enter>", lambda e: btn.config(bg="#7C3AED"))
        btn.bind("<Leave>", lambda e: btn.config(bg="#4C1D95"))

        # 列表在按钮上方
        frame = tk.Frame(self.root, bg="#F5F3FF")
        frame.pack(padx=30, fill="x")

        for name, url in AI_OPTIONS:
            row = tk.Frame(frame, bg="white", pady=6, padx=12,
                           highlightbackground="#E0D9FF",
                           highlightthickness=1)
            row.pack(fill="x", pady=4)
            tk.Radiobutton(row, text=name, variable=self.selected, value=name,
                           font=("PingFang SC", 11), bg="white",
                           fg="#1E1B4B", activebackground="white",
                           selectcolor="#7C3AED").pack(anchor="w")

    def _confirm(self):
        name = self.selected.get()
        url = next(u for n, u in AI_OPTIONS if n == name)
        save_config(name, url)
        self.root.destroy()

    def run(self):
        self.root.mainloop()


# ── 主悬浮窗 ─────────────────────────────────────────────────
class FloatingWidget:
    def __init__(self, ai_name, ai_url):
        self.ai_name = ai_name
        self.ai_url = ai_url

        self.root = tk.Tk()
        self.root.title("问AI小助手")
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.96)
        self.root.resizable(False, False)
        self.root.update_idletasks()

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"{W}x{H}+{sw-W-24}+{sh-H-80}")

        self._drag_x = 0
        self._drag_y = 0
        self._build()
        self.root.update()
        self._pin_to_all_spaces()
        self._keep_on_top()

    def _build(self):
        canvas = tk.Canvas(self.root, width=W, height=H,
                           highlightthickness=0, bd=0)
        canvas.pack(fill="both", expand=True)
        draw_gradient(canvas, W, H, COLOR1, COLOR2)

        # 标题
        canvas.create_text(20, 26, text="🤖  有问题？",
                           font=("PingFang SC", 13, "bold"),
                           fill="white", anchor="w")
        # 副标题
        canvas.create_text(20, 45, text="别硬想，先问 AI 一句",
                           font=("PingFang SC", 9),
                           fill="#D4B8FF", anchor="w")

        # 设置按钮（右上角齿轮）
        gear = canvas.create_text(W-14, 14, text="⚙",
                                  font=("Arial", 12), fill="#D4B8FF")
        canvas.tag_bind(gear, "<Button-1>", self._change_ai)
        canvas.tag_bind(gear, "<Enter>",
                        lambda e: canvas.itemconfig(gear, fill="white"))
        canvas.tag_bind(gear, "<Leave>",
                        lambda e: canvas.itemconfig(gear, fill="#D4B8FF"))

        # 主按钮
        bx1, by1, bx2, by2 = 15, 60, W-15, 88
        btn_bg = canvas.create_rectangle(bx1, by1, bx2, by2,
                                         fill="#1E1B4B", outline="")
        btn_txt = canvas.create_text(
            (bx1+bx2)//2, (by1+by2)//2,
            text=f"立即问 {self.ai_name}  →",
            font=("PingFang SC", 10, "bold"), fill="white"
        )

        def on_enter(e):
            canvas.itemconfig(btn_bg, fill="#4C1D95")

        def on_leave(e):
            canvas.itemconfig(btn_bg, fill="#1E1B4B")

        for item in (btn_bg, btn_txt):
            canvas.tag_bind(item, "<Button-1>",
                            lambda e: webbrowser.open(self.ai_url))
            canvas.tag_bind(item, "<Enter>", on_enter)
            canvas.tag_bind(item, "<Leave>", on_leave)

        canvas.bind("<Button-1>", self._start_drag)
        canvas.bind("<B1-Motion>", self._do_drag)

    def _pin_to_all_spaces(self):
        """让窗口出现在所有 Space，包括全屏应用。"""
        try:
            import ctypes, ctypes.util
            lib = ctypes.cdll.LoadLibrary(ctypes.util.find_library('objc'))
            lib.objc_getClass.restype = ctypes.c_void_p
            lib.sel_registerName.restype = ctypes.c_void_p
            lib.objc_msgSend.restype = ctypes.c_void_p
            lib.objc_msgSend.argtypes = [ctypes.c_void_p, ctypes.c_void_p]

            def sel(name):
                return lib.sel_registerName(name.encode())

            app = lib.objc_msgSend(lib.objc_getClass(b'NSApplication'),
                                   sel('sharedApplication'))
            windows = lib.objc_msgSend(app, sel('windows'))

            # 获取窗口数量
            lib.objc_msgSend.restype = ctypes.c_ulong
            count = lib.objc_msgSend(windows, sel('count'))
            lib.objc_msgSend.restype = ctypes.c_void_p

            for i in range(count):
                win = lib.objc_msgSend(windows, sel('objectAtIndex:'),
                                       ctypes.c_ulong(i))
                # 1  = CanJoinAllSpaces   出现在所有 Space
                # 16 = Stationary        切换 Space 时不移动
                # 256= FullScreenAuxiliary 出现在全屏应用所在 Space
                lib.objc_msgSend(win, sel('setCollectionBehavior:'),
                                 ctypes.c_ulong(1 | 16 | 256))
                # NSPopUpMenuWindowLevel=101 高于全屏内容
                lib.objc_msgSend(win, sel('setLevel:'), ctypes.c_long(101))
        except Exception as e:
            print(f"置顶设置失败: {e}")

    def _keep_on_top(self):
        self.root.attributes("-topmost", True)
        self.root.lift()
        self.root.after(2000, self._keep_on_top)

    def _change_ai(self, event=None):
        # 点齿轮重新选择 AI
        self.root.destroy()
        if os.path.exists(CONFIG_FILE):
            os.remove(CONFIG_FILE)
        main()

    def _start_drag(self, event):
        self._drag_x = event.x
        self._drag_y = event.y

    def _do_drag(self, event):
        x = self.root.winfo_x() + event.x - self._drag_x
        y = self.root.winfo_y() + event.y - self._drag_y
        self.root.geometry(f"+{x}+{y}")

    def run(self):
        self.root.mainloop()


# ── 入口 ─────────────────────────────────────────────────────
def main():
    config = load_config()
    if not config:
        setup = SetupWindow()
        setup.run()
        config = load_config()
        if not config:
            return  # 用户关闭了设置窗口

    FloatingWidget(config["name"], config["url"]).run()


if __name__ == "__main__":
    main()
