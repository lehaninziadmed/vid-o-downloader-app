import os
import sys
import shutil
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import yt_dlp


def get_base_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def find_ffmpeg():
    base_dir = get_base_dir()
    candidates = [
        os.path.join(base_dir, "ffmpeg.exe"),
        os.path.join(base_dir, "bin", "ffmpeg.exe"),
        shutil.which("ffmpeg"),
    ]
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None


class VideoDownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("محمّل الفيديوهات الشخصي - متوافق مع Windows 8.1")
        self.root.geometry("620x430")
        self.root.resizable(False, False)

        self.is_downloading = False
        self.cancel_flag = False
        self.ffmpeg_path = find_ffmpeg()

        self.build_ui()

    def build_ui(self):
        pad_x = 18
        pad_y = 8

        title_lbl = tk.Label(
            self.root,
            text="محمّل الفيديوهات الشخصي",
            font=("Tahoma", 15, "bold"),
        )
        title_lbl.pack(pady=(14, 4))

        ffmpeg_status = (
            "FFmpeg متوفر (تحويل MP3 مفعّل)"
            if self.ffmpeg_path
            else "تنبيه: FFmpeg غير موجود بجانب البرنامج (قد لا يكتمل تحويل MP3)"
        )
        self.ffmpeg_lbl = tk.Label(
            self.root,
            text=ffmpeg_status,
            font=("Tahoma", 9),
            fg="#1b6e3c" if self.ffmpeg_path else "#b05a00",
        )
        self.ffmpeg_lbl.pack(pady=(0, 8))

        # حقل الرابط
        url_frame = tk.Frame(self.root)
        url_frame.pack(fill="x", padx=pad_x, pady=pad_y)

        tk.Label(url_frame, text=":رابط الفيديو", font=("Tahoma", 10, "bold")).pack(anchor="e")

        entry_row = tk.Frame(url_frame)
        entry_row.pack(fill="x", pady=(4, 0))

        self.paste_btn = tk.Button(
            entry_row, text="لصق", font=("Tahoma", 9), width=7, command=self.paste_url
        )
        self.paste_btn.pack(side="left", padx=(0, 6))

        self.url_var = tk.StringVar()
        self.url_entry = tk.Entry(entry_row, textvariable=self.url_var, font=("Tahoma", 10))
        self.url_entry.pack(side="left", fill="x", expand=True)

        # خيارات الجودة والصيغة
        opts_frame = tk.Frame(self.root)
        opts_frame.pack(fill="x", padx=pad_x, pady=pad_y)

        tk.Label(opts_frame, text=":الجودة / الصيغة", font=("Tahoma", 10, "bold")).pack(anchor="e")

        self.quality_var = tk.StringVar(value="أفضل جودة (MP4)")
        self.quality_combo = ttk.Combobox(
            opts_frame,
            textvariable=self.quality_var,
            state="readonly",
            font=("Tahoma", 10),
            values=[
                "أفضل جودة (MP4)",
                "جودة متوسطة 720p (MP4)",
                "صوت فقط (MP3)",
            ],
        )
        self.quality_combo.pack(fill="x", pady=(4, 0))

        # مجلد الحفظ
        folder_frame = tk.Frame(self.root)
        folder_frame.pack(fill="x", padx=pad_x, pady=pad_y)

        tk.Label(folder_frame, text=":مجلد الحفظ", font=("Tahoma", 10, "bold")).pack(anchor="e")

        folder_row = tk.Frame(folder_frame)
        folder_row.pack(fill="x", pady=(4, 0))

        self.browse_btn = tk.Button(
            folder_row, text="اختيار", font=("Tahoma", 9), width=7, command=self.choose_folder
        )
        self.browse_btn.pack(side="left", padx=(0, 6))

        default_dir = os.path.join(os.path.expanduser("~"), "Downloads")
        self.folder_var = tk.StringVar(value=default_dir)
        self.folder_entry = tk.Entry(folder_row, textvariable=self.folder_var, font=("Tahoma", 9))
        self.folder_entry.pack(side="left", fill="x", expand=True)

        # شريط التقدم والحالة
        prog_frame = tk.Frame(self.root)
        prog_frame.pack(fill="x", padx=pad_x, pady=(12, 4))

        self.progress_var = tk.DoubleVar(value=0.0)
        self.progress_bar = ttk.Progressbar(
            prog_frame, variable=self.progress_var, maximum=100.0
        )
        self.progress_bar.pack(fill="x")

        self.status_var = tk.StringVar(value="جاهز للتحميل")
        self.status_lbl = tk.Label(
            prog_frame, textvariable=self.status_var, font=("Tahoma", 9), fg="#333333"
        )
        self.status_lbl.pack(anchor="e", pady=(4, 0))

        # أزرار التحكم
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=14)

        self.start_btn = tk.Button(
            btn_frame,
            text="بدء التحميل",
            font=("Tahoma", 10, "bold"),
            bg="#1f6feb",
            fg="white",
            width=14,
            command=self.start_download,
        )
        self.start_btn.pack(side="left", padx=8)

        self.cancel_btn = tk.Button(
            btn_frame,
            text="إلغاء",
            font=("Tahoma", 10),
            width=10,
            state="disabled",
            command=self.cancel_download,
        )
        self.cancel_btn.pack(side="left", padx=8)

    def paste_url(self):
        try:
            clip = self.root.clipboard_get().strip()
            if clip:
                self.url_var.set(clip)
        except tk.TclError:
            pass

    def choose_folder(self):
        selected = filedialog.askdirectory(initialdir=self.folder_var.get() or os.path.expanduser("~"))
        if selected:
            self.folder_var.set(selected)

    def cancel_download(self):
        if self.is_downloading:
            self.cancel_flag = True
            self.status_var.set("جارٍ إيقاف التحميل...")

    def start_download(self):
        if self.is_downloading:
            return

        url = self.url_var.get().strip()
        out_dir = self.folder_var.get().strip()

        if not url:
            messagebox.showwarning("تنبيه", "يرجى إدخال رابط الفيديو أولاً.")
            return

        if not out_dir:
            messagebox.showwarning("تنبيه", "يرجى تحديد مجلد الحفظ.")
            return

        os.makedirs(out_dir, exist_ok=True)
        self.ffmpeg_path = find_ffmpeg()

        self.is_downloading = True
        self.cancel_flag = False
        self.progress_var.set(0.0)
        self.status_var.set("جارٍ فحص الرابط وتجهيز التحميل...")
        self.start_btn.config(state="disabled")
        self.cancel_btn.config(state="normal")

        worker = threading.Thread(
            target=self._download_worker,
            args=(url, out_dir, self.quality_var.get()),
            daemon=True,
        )
        worker.start()

    def _progress_hook(self, d):
        if self.cancel_flag:
            raise yt_dlp.utils.DownloadError("تم إلغاء التحميل بواسطة المستخدم.")

        status = d.get("status")
        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            downloaded = d.get("downloaded_bytes", 0)
            speed = d.get("speed")
            speed_str = f"{speed / 1024 / 1024:.2f} MB/s" if speed else "غير معروفة"

            if total:
                pct = min(100.0, (downloaded / total) * 100.0)
                self.root.after(0, self.progress_var.set, pct)
                msg = f"جارٍ التحميل: {pct:.1f}% | السرعة: {speed_str}"
            else:
                msg = f"جارٍ التحميل... | السرعة: {speed_str}"

            self.root.after(0, self.status_var.set, msg)

        elif status == "finished":
            self.root.after(0, self.progress_var.set, 100.0)
            self.root.after(0, self.status_var.set, "اكتمل التنزيل، جارٍ المعالجة النهائية...")

    def _build_ydl_opts(self, out_dir, quality_choice):
        outtmpl = os.path.join(out_dir, "%(title)s.%(ext)s")
        opts = {
            "outtmpl": outtmpl,
            "noplaylist": True,
            "progress_hooks": [self._progress_hook],
            "retries": 5,
            "fragment_retries": 5,
            "nocheckcertificate": True,
            "quiet": True,
            "no_warnings": True,
        }

        if self.ffmpeg_path:
            opts["ffmpeg_location"] = self.ffmpeg_path

        if quality_choice == "صوت فقط (MP3)":
            opts["format"] = "bestaudio/best"
            opts["postprocessors"] = [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }
            ]
        elif quality_choice == "جودة متوسطة 720p (MP4)":
            opts["format"] = "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best[height<=720]/best"
            opts["merge_output_format"] = "mp4"
        else:
            opts["format"] = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
            opts["merge_output_format"] = "mp4"

        return opts

    def _download_worker(self, url, out_dir, quality_choice):
        try:
            ydl_opts = self._build_ydl_opts(out_dir, quality_choice)
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            self.root.after(0, self._on_success)

        except Exception as exc:
            err_text = str(exc).strip()
            if self.cancel_flag or "تم إلغاء التحميل" in err_text:
                self.root.after(0, self._on_cancelled)
            else:
                detailed_msg = (
                    f"تعذر الوصول إلى رابط الفيديو أو إتمام التحميل.\n\n"
                    f"التفاصيل الفنية:\n{err_text[:450]}"
                )
                self.root.after(0, self._on_error, detailed_msg)

    def _on_success(self):
        self.is_downloading = False
        self.start_btn.config(state="normal")
        self.cancel_btn.config(state="disabled")
        self.status_var.set("تم التحميل بنجاح!")
        messagebox.showinfo("نجاح", "تم تحميل الملف وحفظه بنجاح.")

    def _on_cancelled(self):
        self.is_downloading = False
        self.cancel_flag = False
        self.progress_var.set(0.0)
        self.start_btn.config(state="normal")
        self.cancel_btn.config(state="disabled")
        self.status_var.set("تم إلغاء التحميل.")

    def _on_error(self, message):
        self.is_downloading = False
        self.start_btn.config(state="normal")
        self.cancel_btn.config(state="disabled")
        self.status_var.set("حدث خطأ أثناء التحميل.")
        messagebox.showerror("خطأ في التحميل", message)


def main():
    root = tk.Tk()
    app = VideoDownloaderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
