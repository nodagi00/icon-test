#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
키보드/마우스 잠금 '서프라이즈' 장난 프로그램 (무서운+웃긴 버전)
--------------------------------------------------------------
실행하면 전체 화면 잠금 화면이 떠서 마우스/키보드 입력을 전부 가로챕니다.
정해 둔 비밀번호를 입력하면 잠금이 풀립니다.

연출 기능 (아래 설정에서 켜고 끌 수 있음)
  · 가짜 "바이러스 감염" 경고 화면
  · 카운트다운 (사실은 아무 일도 안 일어나는 뻥)
  · 깜빡이는 빨간 경고등
  · 효과음 (윈도우 전용 비프음)

⚠️  사용 규칙 (중요)
 - 재미/서프라이즈 용도로만, 동의한 친구에게만 사용하세요.
 - 이 프로그램은 OS를 진짜로 잠그지 않고, 파일을 지우거나 건드리지 않습니다.
   카운트다운이 0이 돼도 실제로는 아무 일도 일어나지 않습니다(그냥 뻥).
 - 혹시 비밀번호가 기억나지 않아도 아래 '비상 탈출'로 언제든 빠져나옵니다.
       · Windows: Ctrl + Alt + Del  → 작업 관리자 → 작업 끝내기
       · macOS:   Cmd + Option + Esc → 강제 종료
"""

import tkinter as tk
from tkinter import font as tkfont

# ===================== 설정 =====================
PASSWORD = "1234"              # ← 풀기 비밀번호. 원하는 값으로 바꾸세요.

SCARY_MODE = True             # 가짜 '바이러스 감염' 경고 화면
SHOW_COUNTDOWN = True         # 카운트다운 표시 (뻥)
COUNTDOWN_SECONDS = 30        # 카운트다운 시작 숫자
BLINK = True                  # 빨간 경고등 깜빡임
SOUND = True                  # 효과음 (윈도우에서만 소리남)

AUTO_UNLOCK_SECONDS = 0       # 안전장치. 0=끄기. 예: 300 = 5분 뒤 자동 해제

# 문구
TITLE_SCARY  = "⚠️  경고: 바이러스가 감지되었습니다"
TITLE_NORMAL = "🔒  컴퓨터가 잠겼습니다"
SUBTITLE     = "잠금 해제 비밀번호를 입력하고 Enter 를 누르세요"
HINT         = "힌트: 우리 둘만 아는 그거 😏"
BUSTED       = "에이~ 거짓말이지 😜  그냥 비밀번호 쳐 ㅋㅋ"
# ===============================================

# 윈도우 효과음 (없으면 조용히 무시)
try:
    import winsound
    def beep(freq=660, dur=120):
        if SOUND:
            try:
                winsound.Beep(freq, dur)
            except Exception:
                pass
except ImportError:
    def beep(freq=660, dur=120):
        pass


class Locker:
    def __init__(self, root):
        self.root = root
        self.typed = ""
        self.wrong = 0
        self.remaining = COUNTDOWN_SECONDS
        self.blink_on = False

        self.bg_normal = "#0b0f1a"
        self.bg_alert = "#2a0000"
        self.cur_bg = self.bg_alert if SCARY_MODE else self.bg_normal

        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()

        root.title("")
        root.configure(bg=self.cur_bg)
        root.geometry(f"{sw}x{sh}+0+0")
        root.attributes("-topmost", True)
        try:
            root.attributes("-fullscreen", True)
        except tk.TclError:
            pass
        root.overrideredirect(True)                       # 타이틀바/닫기 제거
        root.protocol("WM_DELETE_WINDOW", lambda: None)   # 닫기 시도 무시

        self.wrap = tk.Frame(root, bg=self.cur_bg)
        self.wrap.place(relx=0.5, rely=0.5, anchor="center")

        self.f_skull = tkfont.Font(family="Segoe UI Emoji", size=64)
        f_title = tkfont.Font(family="Malgun Gothic", size=38, weight="bold")
        f_sub   = tkfont.Font(family="Malgun Gothic", size=16)
        f_dots  = tkfont.Font(family="Consolas", size=28)
        f_hint  = tkfont.Font(family="Malgun Gothic", size=12)
        self.f_count = tkfont.Font(family="Consolas", size=22, weight="bold")

        self.skull = tk.Label(self.wrap, text="💀" if SCARY_MODE else "🔒",
                               bg=self.cur_bg, font=self.f_skull)
        self.skull.pack(pady=(0, 10))

        self.title = tk.Label(
            self.wrap, text=TITLE_SCARY if SCARY_MODE else TITLE_NORMAL,
            fg="#ff4d4d" if SCARY_MODE else "#e8ecf5",
            bg=self.cur_bg, font=f_title)
        self.title.pack(pady=(0, 16))

        self.countdown = tk.Label(self.wrap, text="", fg="#ffcf4d",
                                   bg=self.cur_bg, font=self.f_count)
        if SHOW_COUNTDOWN:
            self.countdown.pack(pady=(0, 16))

        tk.Label(self.wrap, text=SUBTITLE, fg="#9aa6c0", bg=self.cur_bg,
                 font=f_sub).pack(pady=(0, 24))

        self.dots = tk.Label(self.wrap, text="_ _ _ _", fg="#5ee6a0",
                             bg="#141a2b", font=f_dots, width=16, pady=10)
        self.dots.pack(pady=(0, 8))

        self.msg = tk.Label(self.wrap, text=HINT, fg="#6b7691",
                            bg=self.cur_bg, font=f_hint)
        self.msg.pack(pady=(14, 0))

        root.bind("<Key>", self.on_key)
        if hasattr(root, "grab_set_global"):
            try:
                root.grab_set_global()
            except Exception:
                root.grab_set()
        else:
            root.grab_set()
        root.after(100, root.focus_force)

        beep(880, 150)
        if SHOW_COUNTDOWN:
            self.tick()
        if BLINK:
            self.blink()
        if AUTO_UNLOCK_SECONDS > 0:
            root.after(AUTO_UNLOCK_SECONDS * 1000, self.unlock)

    # --- 연출 ---
    def tick(self):
        if self.remaining > 0:
            self.countdown.config(text=f"⏱  {self.remaining} 초 남음...")
            if self.remaining <= 5:
                beep(1000, 90)
            self.remaining -= 1
            self.root.after(1000, self.tick)
        else:
            # 카운트다운 종료 = 아무 일도 안 일어남 (뻥)
            self.countdown.config(text="")
            self.msg.config(text=BUSTED, fg="#5ee6a0")
            beep(500, 200)

    def blink(self):
        if not BLINK:
            return
        self.blink_on = not self.blink_on
        c = "#ff1a1a" if self.blink_on else self.cur_bg
        self.title.config(fg=c if SCARY_MODE else "#e8ecf5")
        self.skull.config(fg=c)
        self.root.after(500, self.blink)

    # --- 입력 ---
    def update_display(self):
        self.dots.config(text=" ".join("●" * len(self.typed)) or "_ _ _ _")

    def on_key(self, event):
        ks = event.keysym
        if ks == "Return":
            self.check()
        elif ks == "BackSpace":
            self.typed = self.typed[:-1]
            self.update_display()
        elif len(event.char) == 1 and event.char.isprintable():
            self.typed += event.char
            self.update_display()
            beep(440, 40)
        return "break"      # 입력이 다른 곳으로 새지 않게 차단

    def check(self):
        if self.typed == PASSWORD:
            self.unlock()
        else:
            self.wrong += 1
            self.typed = ""
            self.update_display()
            self.msg.config(text=f"❌ 틀렸어요! 다시 ({self.wrong})", fg="#ff6b6b")
            beep(200, 300)

    def unlock(self):
        beep(784, 120)
        beep(988, 160)
        try:
            self.root.grab_release()
        except Exception:
            pass
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    Locker(root)
    root.mainloop()
