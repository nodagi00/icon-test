#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
키보드/마우스 잠금 '서프라이즈' 장난 프로그램
--------------------------------------------------
실행하면 전체 화면 잠금 화면이 떠서 마우스/키보드 입력을 전부 가로챕니다.
정해 둔 비밀번호를 입력하면 잠금이 풀립니다.

⚠️  사용 규칙 (중요)
 - 재미/서프라이즈 용도로만, 동의한 친구에게만 사용하세요.
 - 이 프로그램은 OS를 진짜로 잠그지 않습니다. 혹시라도 비밀번호가
   기억나지 않으면 아래 '비상 탈출'로 언제든 빠져나올 수 있습니다.
       · Windows: Ctrl + Alt + Del  → 작업 관리자 → 작업 끝내기
       · macOS:   Cmd + Option + Esc → 강제 종료
   (덕분에 친구가 영영 갇히는 일은 없습니다.)
"""

import tkinter as tk
from tkinter import font as tkfont

# ===================== 설정 =====================
PASSWORD = "1234"          # ← 풀기 비밀번호. 원하는 값으로 바꾸세요.
TITLE    = "🔒  컴퓨터가 잠겼습니다"
SUBTITLE = "비밀번호를 입력하고 Enter 를 누르세요"
HINT     = "힌트: 우리 둘만 아는 그거 😏"
AUTO_UNLOCK_SECONDS = 0    # 안전장치. 0이면 자동 해제 안 함. 예: 300 = 5분 뒤 자동 해제
# ===============================================


class Locker:
    def __init__(self, root):
        self.root = root
        self.typed = ""
        self.wrong = 0

        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()

        root.title("")
        root.configure(bg="#0b0f1a")
        root.geometry(f"{sw}x{sh}+0+0")
        root.attributes("-topmost", True)
        try:
            root.attributes("-fullscreen", True)
        except tk.TclError:
            pass
        root.overrideredirect(True)          # 타이틀바/닫기 버튼 제거
        root.protocol("WM_DELETE_WINDOW", lambda: None)  # 닫기 시도 무시

        wrap = tk.Frame(root, bg="#0b0f1a")
        wrap.place(relx=0.5, rely=0.5, anchor="center")

        f_title = tkfont.Font(family="Malgun Gothic", size=40, weight="bold")
        f_sub   = tkfont.Font(family="Malgun Gothic", size=16)
        f_dots  = tkfont.Font(family="Consolas", size=28)
        f_hint  = tkfont.Font(family="Malgun Gothic", size=12)

        tk.Label(wrap, text=TITLE, fg="#e8ecf5", bg="#0b0f1a",
                 font=f_title).pack(pady=(0, 18))
        tk.Label(wrap, text=SUBTITLE, fg="#9aa6c0", bg="#0b0f1a",
                 font=f_sub).pack(pady=(0, 30))

        self.dots = tk.Label(wrap, text="_ _ _ _", fg="#5ee6a0",
                             bg="#141a2b", font=f_dots, width=16, pady=10)
        self.dots.pack(pady=(0, 8))

        self.msg = tk.Label(wrap, text=HINT, fg="#6b7691", bg="#0b0f1a",
                            font=f_hint)
        self.msg.pack(pady=(14, 0))

        # 모든 키 입력을 이 창이 독점
        root.bind("<Key>", self.on_key)
        root.grab_set_global() if hasattr(root, "grab_set_global") else root.grab_set()
        root.after(100, root.focus_force)

        if AUTO_UNLOCK_SECONDS > 0:
            root.after(AUTO_UNLOCK_SECONDS * 1000, self.unlock)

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
        return "break"      # 입력이 다른 곳으로 새지 않게 차단

    def check(self):
        if self.typed == PASSWORD:
            self.unlock()
        else:
            self.wrong += 1
            self.typed = ""
            self.update_display()
            self.msg.config(text=f"❌ 틀렸어요! 다시 시도 ({self.wrong})", fg="#ff6b6b")

    def unlock(self):
        try:
            self.root.grab_release()
        except Exception:
            pass
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    Locker(root)
    root.mainloop()
