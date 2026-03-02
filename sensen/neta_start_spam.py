import random
import tkinter as tk
from pathlib import Path

try:
    from win10toast import ToastNotifier
    HAS_TOAST = True
except ImportError:
    HAS_TOAST = False

APP_TITLE = "Neta Notification Show"
TOTAL_NOTIFICATIONS = 120
BURST_SIZE = 6
BURST_INTERVAL_MS = 130


class NetaNotificationApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("840x560")
        self.root.configure(bg="#10131c")

        self.toast = ToastNotifier() if HAS_TOAST else None
        self.current_count = 0
        self.running = False
        self.hero_image = None

        self.start_frame = tk.Frame(self.root, bg="#10131c")
        self.start_frame.pack(fill="both", expand=True)

        title = tk.Label(
            self.start_frame,
            text="ネタ作品: 宣戦布告",
            font=("Yu Gothic UI", 30, "bold"),
            fg="#f6f8ff",
            bg="#10131c",
        )
        title.pack(pady=(90, 18))

        subtitle = tk.Label(
            self.start_frame,
            text="STARTを押してください",
            font=("Yu Gothic UI", 13),
            fg="#9da6c2",
            bg="#10131c",
        )
        subtitle.pack(pady=(0, 30))

        self.start_button = tk.Button(
            self.start_frame,
            text="START",
            font=("Yu Gothic UI", 18, "bold"),
            bg="#f35f40",
            fg="white",
            activebackground="#ff7a55",
            activeforeground="white",
            bd=0,
            padx=34,
            pady=14,
            cursor="hand2",
            command=self.start_show,
        )
        self.start_button.pack()

        self.main_frame = tk.Frame(self.root, bg="#141a26")

    def start_show(self) -> None:
        if self.running:
            return

        self.running = True
        self.start_button.configure(state="disabled")
        self.start_frame.pack_forget()
        self.main_frame.pack(fill="both", expand=True)

        image_container = tk.Frame(self.main_frame, bg="#141a26")
        image_container.pack(fill="both", expand=True, padx=40, pady=40)

        image_label = tk.Label(image_container, bg="#141a26")
        image_label.pack(pady=(0, 20))

        status = tk.Label(
            image_container,
            text="画像表示中...",
            font=("Yu Gothic UI", 16, "bold"),
            fg="#eef2ff",
            bg="#141a26",
        )
        status.pack()

        self.hero_image = self.load_image()
        if self.hero_image is not None:
            image_label.configure(image=self.hero_image)
        else:
            fallback = tk.Canvas(
                image_container,
                width=640,
                height=330,
                bg="#1f2a3f",
                highlightthickness=0,
            )
            fallback.pack(pady=(0, 20))
            fallback.create_rectangle(30, 30, 610, 300, fill="#2c3c5b", outline="#95a5cf", width=2)
            fallback.create_text(
                320,
                165,
                text="SURPRISE IMAGE",
                fill="#f6f8ff",
                font=("Yu Gothic UI", 30, "bold"),
            )

        self.root.after(1500, self.begin_notification_storm)

    def load_image(self):
        base_dir = Path(__file__).resolve().parent
        for candidate in ("IMG_9529.png",):
            path = base_dir / candidate
            if path.exists():
                try:
                    return tk.PhotoImage(file=str(path))
                except tk.TclError:
                    pass

        generated = tk.PhotoImage(width=640, height=330)
        for y in range(330):
            shade = 25 + int(130 * (y / 329))
            color = f"#{shade:02x}{(shade + 20):02x}{(shade + 50):02x}"
            generated.put(color, to=(0, y, 640, y + 1))

        for x in range(0, 640, 8):
            y1 = 40 + (x % 60)
            y2 = min(329, y1 + 180)
            generated.put("#f35f40", to=(x, y1, x + 2, y2))

        return generated

    def begin_notification_storm(self) -> None:
        self.spawn_burst()

    def spawn_burst(self) -> None:
        if self.current_count >= TOTAL_NOTIFICATIONS:
            self.show_finish()
            return

        for _ in range(BURST_SIZE):
            if self.current_count >= TOTAL_NOTIFICATIONS:
                break
            self.current_count += 1
            self.spawn_popup(self.current_count)
            if self.toast is not None and self.current_count % 10 == 0:
                self.send_toast(self.current_count)

        self.root.after(BURST_INTERVAL_MS, self.spawn_burst)

    def spawn_popup(self, index: int) -> None:
        popup = tk.Toplevel(self.root)
        popup.title(f"通知 {index}")
        popup.attributes("-topmost", True)
        popup.resizable(False, False)

        w, h = 280, 110
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = random.randint(0, max(0, sw - w - 20))
        y = random.randint(0, max(0, sh - h - 80))
        popup.geometry(f"{w}x{h}+{x}+{y}")

        frame = tk.Frame(popup, bg="#232a3a")
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text=f"通知 {index}/{TOTAL_NOTIFICATIONS}",
            font=("Yu Gothic UI", 11, "bold"),
            fg="#ffffff",
            bg="#232a3a",
        ).pack(anchor="w", padx=10, pady=(10, 4))

        tk.Label(
            frame,
            text="アメリカに宣戦布告しました",
            font=("Yu Gothic UI", 10),
            fg="#c8d0e8",
            bg="#232a3a",
        ).pack(anchor="w", padx=10)

        popup.after(6000, popup.destroy)

    def send_toast(self, index: int) -> None:
        try:
            self.toast.show_toast(
                "ネタ通知",
                f"通知 {index}/{TOTAL_NOTIFICATIONS}",
                duration=2,
                threaded=True,
            )
        except Exception:
            pass

    def show_finish(self) -> None:
        tk.Label(
            self.main_frame,
            text="通知ラッシュ完了!",
            font=("Yu Gothic UI", 18, "bold"),
            fg="#9cffb6",
            bg="#141a26",
        ).pack(pady=(0, 24))


def main() -> None:
    root = tk.Tk()
    app = NetaNotificationApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
