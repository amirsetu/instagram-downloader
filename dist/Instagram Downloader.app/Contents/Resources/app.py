import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import instaloader
import os
import re


def extract_shortcode(url):
    match = re.search(r"instagram\.com/(?:p|reel|tv)/([A-Za-z0-9_-]+)", url)
    return match.group(1) if match else None


class InstagramDownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Instagram Downloader")
        self.root.geometry("480x380")
        self.root.resizable(False, False)
        self.root.configure(bg="#1a1a2e")

        self.save_dir = os.path.expanduser("~/Downloads")
        self.running = False

        self._build_ui()

    def _build_ui(self):
        tk.Label(
            self.root, text="Instagram Downloader",
            bg="#1a1a2e", fg="#e94560",
            font=("Helvetica Neue", 20, "bold")
        ).pack(pady=(30, 4))

        tk.Label(
            self.root, text="Paste a post or reel link to download in full resolution",
            bg="#1a1a2e", fg="#888",
            font=("Helvetica Neue", 11)
        ).pack(pady=(0, 20))

        frame = tk.Frame(self.root, bg="#16213e", padx=24, pady=24)
        frame.pack(fill="x", padx=30)

        tk.Label(frame, text="Post / Reel URL", bg="#16213e", fg="#ccc",
                 font=("Helvetica Neue", 11)).pack(anchor="w", pady=(0, 4))

        self.url_entry = tk.Entry(frame, bg="#0f3460", fg="white", insertbackground="white",
                                  relief="flat", font=("Helvetica Neue", 12))
        self.url_entry.pack(fill="x", ipady=8)
        self.url_entry.bind("<Return>", lambda e: self._start())

        dir_frame = tk.Frame(frame, bg="#16213e")
        dir_frame.pack(fill="x", pady=(14, 0))
        tk.Label(dir_frame, text="Save to:", bg="#16213e", fg="#ccc",
                 font=("Helvetica Neue", 11)).pack(side="left")
        self.dir_label = tk.Label(dir_frame, text=self.save_dir, bg="#16213e",
                                   fg="#e94560", font=("Helvetica Neue", 10))
        self.dir_label.pack(side="left", padx=8)
        tk.Button(dir_frame, text="Change", command=self._choose_dir,
                  bg="#e94560", fg="white", relief="flat",
                  font=("Helvetica Neue", 10), padx=8).pack(side="right")

        self.btn = tk.Button(
            self.root, text="Download", command=self._start,
            bg="#e94560", fg="white", relief="flat",
            font=("Helvetica Neue", 14, "bold"),
            padx=20, pady=10, cursor="hand2"
        )
        self.btn.pack(pady=20)

        self.progress = ttk.Progressbar(self.root, mode="indeterminate", length=300)
        self.progress.pack(pady=4)

        self.status = tk.StringVar(value="Ready")
        tk.Label(self.root, textvariable=self.status, bg="#1a1a2e", fg="#aaa",
                 font=("Helvetica Neue", 11), wraplength=420).pack(pady=(4, 16))

    def _choose_dir(self):
        d = filedialog.askdirectory(initialdir=self.save_dir)
        if d:
            self.save_dir = d
            self.dir_label.config(text=d)

    def _start(self):
        if self.running:
            return
        url = self.url_entry.get().strip()
        shortcode = extract_shortcode(url)
        if not shortcode:
            messagebox.showerror("Invalid URL", "Please paste a valid Instagram post or reel URL.\n\nExample:\nhttps://www.instagram.com/p/ABC123/")
            return
        self.running = True
        self.btn.config(state="disabled")
        self.progress.start(10)
        threading.Thread(target=self._run, args=(shortcode,), daemon=True).start()

    def _run(self, shortcode):
        try:
            L = instaloader.Instaloader(
                download_videos=True,
                download_video_thumbnails=False,
                download_geotags=False,
                download_comments=False,
                save_metadata=False,
                compress_json=False,
                post_metadata_txt_pattern="",
                dirname_pattern=self.save_dir,
            )

            self._set_status("Fetching post…")
            post = instaloader.Post.from_shortcode(L.context, shortcode)
            self._set_status("Downloading…")
            L.download_post(post, target=self.save_dir)

            self._set_status(f"Done! Saved to {self.save_dir}")
            self.root.after(0, lambda: self.url_entry.delete(0, tk.END))
            messagebox.showinfo("Done", f"Downloaded!\n\nSaved to:\n{self.save_dir}")

        except instaloader.exceptions.LoginRequiredException:
            self._set_status("This post is private or requires login.")
            messagebox.showerror("Private Post", "This post is private and can't be downloaded without logging in.")
        except Exception as e:
            self._set_status(f"Error: {e}")
            messagebox.showerror("Error", str(e))
        finally:
            self._reset()

    def _set_status(self, msg):
        self.root.after(0, lambda: self.status.set(msg))

    def _reset(self):
        self.running = False
        self.root.after(0, lambda: [self.btn.config(state="normal"), self.progress.stop()])


if __name__ == "__main__":
    root = tk.Tk()
    app = InstagramDownloaderApp(root)
    root.mainloop()
