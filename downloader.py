import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import yt_dlp
import os

class VideoDownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("محمّل الفيديوهات الشخصي")
        self.root.geometry("520x360")
        self.root.resizable(False, False)
        self.root.configure(bg="#f4f6f9")

        self.download_folder = os.path.join(os.path.expanduser("~"), "Downloads")

        # العنوان
        title_label = tk.Label(
            root, text="محمّل الفيديوهات متعدد الجودات",
            font=("Tahoma", 14, "bold"), bg="#f4f6f9", fg="#1e293b"
        )
        title_label.pack(pady=15)

        # حقل الرابط
        url_frame = tk.Frame(root, bg="#f4f6f9")
        url_frame.pack(fill="x", padx=25, pady=5)
        tk.Label(url_frame, text="رابط الفيديو:", font=("Tahoma", 10), bg="#f4f6f9").pack(anchor="e")
        self.url_entry = tk.Entry(url_frame, font=("Tahoma", 10), justify="left")
        self.url_entry.pack(fill="x", pady=5, ipady=4)

        # اختيار الجودة
        quality_frame = tk.Frame(root, bg="#f4f6f9")
        quality_frame.pack(fill="x", padx=25, pady=5)
        tk.Label(quality_frame, text="الجودة المطلوبة:", font=("Tahoma", 10), bg="#f4f6f9").pack(anchor="e")
        self.quality_var = tk.StringVar(value="أفضل جودة متاحة (MP4)")
        qualities = [
            "أفضل جودة متاحة (MP4)",
            "1080p Full HD",
            "720p HD",
            "480p متوسطة",
            "صوت فقط (MP3)"
        ]
        self.quality_menu = ttk.Combobox(
            quality_frame, textvariable=self.quality_var, values=qualities, state="readonly", font=("Tahoma", 10)
        )
        self.quality_menu.pack(fill="x", pady=5)

        # مجلد الحفظ
        folder_frame = tk.Frame(root, bg="#f4f6f9")
        folder_frame.pack(fill="x", padx=25, pady=5)
        self.folder_label = tk.Label(
            folder_frame, text=f"الحفظ في: {self.download_folder}",
            font=("Tahoma", 8), bg="#f4f6f9", fg="#475569"
        )
        self.folder_label.pack(side="right")
        tk.Button(
            folder_frame, text="تغيير المجلد", command=self.choose_folder,
            font=("Tahoma", 8), bg="#e2e8f0", relief="flat"
        ).pack(side="left")

        # شريط التقدم والحالة
        self.progress = ttk.Progressbar(root, orient="horizontal", length=470, mode="determinate")
        self.progress.pack(pady=15)

        self.status_label = tk.Label(root, text="جاهز للتحميل", font=("Tahoma", 9), bg="#f4f6f9", fg="#0f172a")
        self.status_label.pack()

        # زر التحميل
        self.download_btn = tk.Button(
            root, text="بدء التحميل", command=self.start_download_thread,
            font=("Tahoma", 11, "bold"), bg="#2563eb", fg="white",
            activebackground="#1d4ed8", relief="flat", cursor="hand2"
        )
        self.download_btn.pack(pady=15, ipadx=30, ipady=6)

    def choose_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.download_folder = folder
            self.folder_label.config(text=f"الحفظ في: {self.download_folder}")

    def progress_hook(self, d):
        if d['status'] == 'downloading':
            total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
            downloaded = d.get('downloaded_bytes', 0)
            if total > 0:
                percent = (downloaded / total) * 100
                self.progress['value'] = percent
                speed = d.get('_speed_str', '0 KB/s')
                self.status_label.config(text=f"جاري التحميل: {percent:.1f}% | السرعة: {speed}")
                self.root.update_idletasks()
        elif d['status'] == 'finished':
            self.progress['value'] = 100
            self.status_label.config(text="اكتمل التحميل بنجاح!")

    def get_format_selector(self):
        choice = self.quality_var.get()
        if choice == "1080p Full HD":
            return "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080]"
        elif choice == "720p HD":
            return "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720]"
        elif choice == "480p متوسطة":
            return "bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/best[height<=480]"
        elif choice == "صوت فقط (MP3)":
            return "bestaudio/best"
        return "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best"

    def download_video(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("تنبيه", "يرجى إدخال رابط الفيديو أولاً.")
            self.download_btn.config(state="normal")
            return

        ydl_opts = {
            'format': self.get_format_selector(),
            'outtmpl': os.path.join(self.download_folder, '%(title)s.%(ext)s'),
            'progress_hooks': [self.progress_hook],
            'noplaylist': True,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            messagebox.showinfo("تم", "تم حفظ الفيديو بنجاح في المجلد المحدد.")
        except Exception as e:
            self.status_label.config(text="حدث خطأ أثناء التحميل")
            messagebox.showerror("خطأ", f"تعذر تحميل الفيديو:\n{str(e)}")
        finally:
            self.download_btn.config(state="normal")

    def start_download_thread(self):
        self.progress['value'] = 0
        self.status_label.config(text="جاري جلب معلومات الفيديو...")
        self.download_btn.config(state="disabled")
        threading.Thread(target=self.download_video, daemon=True).start()

if __name__ == "__main__":
    root = tk.Tk()
    app = VideoDownloaderApp(root)
    root.mainloop()
