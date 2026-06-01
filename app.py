import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import instaloader
import time
import os


class InstagramDownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Instagram Downloader")
        self.root.geometry("480x520")
        self.root.resizable(False, False)
        self.root.configure(bg="#1a1a2e")

        self.L = None
        self.save_dir = os.path.expanduser("~/Downloads")
        self.running = False

        self._build_ui()

    def _build_ui(self):
        # Title
        tk.Label(
            self.root, text="Instagram Downloader",
            bg="#1a1a2e", fg="#e94560",
            font=("Helvetica Neue", 20, "bold")
        ).pack(pady=(30, 4))

        tk.Label(
            self.root, text="Download your posts & stories in full resolution",
            bg="#1a1a2e", fg="#888",
            font=("Helvetica Neue", 11)
        ).pack(pady=(0, 20))

        frame = tk.Frame(self.root, bg="#16213e", padx=24, pady=24)
        frame.pack(fill="x", padx=30)

        def field(label, show=None):
            tk.Label(frame, text=label, bg="#16213e", fg="#ccc",
                     font=("Helvetica Neue", 11)).pack(anchor="w", pady=(8, 2))
            e = tk.Entry(frame, bg="#0f3460", fg="white", insertbackground="white",
                         relief="flat", font=("Helvetica Neue", 12), show=show)
            e.pack(fill="x", ipady=6)
            return e

        self.username_entry = field("Username")
        self.password_entry = field("Password", show="•")

        tk.Label(frame, text="2FA Code (leave blank if not needed)",
                 bg="#16213e", fg="#ccc",
                 font=("Helvetica Neue", 11)).pack(anchor="w", pady=(8, 2))
        self.twofa_entry = tk.Entry(frame, bg="#0f3460", fg="white", insertbackground="white",
                                    relief="flat", font=("Helvetica Neue", 12))
        self.twofa_entry.pack(fill="x", ipady=6)

        # Save location
        dir_frame = tk.Frame(frame, bg="#16213e")
        dir_frame.pack(fill="x", pady=(12, 0))
        tk.Label(dir_frame, text="Save to:", bg="#16213e", fg="#ccc",
                 font=("Helvetica Neue", 11)).pack(side="left")
        self.dir_label = tk.Label(dir_frame, text=self.save_dir, bg="#16213e",
                                   fg="#e94560", font=("Helvetica Neue", 10))
        self.dir_label.pack(side="left", padx=8)
        tk.Button(dir_frame, text="Change", command=self._choose_dir,
                  bg="#e94560", fg="white", relief="flat",
                  font=("Helvetica Neue", 10), padx=8).pack(side="right")

        # Options
        opt_frame = tk.Frame(self.root, bg="#1a1a2e")
        opt_frame.pack(pady=12)
        self.dl_posts = tk.BooleanVar(value=True)
        self.dl_stories = tk.BooleanVar(value=True)
        for text, var in [("Posts", self.dl_posts), ("Stories", self.dl_stories)]:
            tk.Checkbutton(opt_frame, text=text, variable=var,
                           bg="#1a1a2e", fg="white", selectcolor="#0f3460",
                           activebackground="#1a1a2e", activeforeground="white",
                           font=("Helvetica Neue", 12)).pack(side="left", padx=12)

        # Download button
        self.btn = tk.Button(
            self.root, text="Download", command=self._start,
            bg="#e94560", fg="white", relief="flat",
            font=("Helvetica Neue", 14, "bold"),
            padx=20, pady=10, cursor="hand2"
        )
        self.btn.pack(pady=8)

        # Progress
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
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        if not username or not password:
            messagebox.showerror("Missing info", "Please enter your username and password.")
            return
        self.running = True
        self.btn.config(state="disabled")
        self.progress.start(10)
        threading.Thread(target=self._run, args=(username, password), daemon=True).start()

    def _run(self, username, password):
        try:
            L = instaloader.Instaloader(
                download_videos=True,
                download_video_thumbnails=False,
                download_geotags=False,
                download_comments=False,
                save_metadata=False,
                compress_json=False,
                post_metadata_txt_pattern="",
                dirname_pattern=os.path.join(self.save_dir, "{profile}"),
            )

            self._set_status("Logging in...")
            try:
                L.login(username, password)
            except instaloader.exceptions.TwoFactorAuthRequiredException:
                code = self.twofa_entry.get().strip()
                if not code:
                    self._set_status("2FA required — enter your code and try again.")
                    self._reset()
                    return
                L.two_factor_login(code)
            except instaloader.exceptions.BadCredentialsException:
                self._set_status("Wrong username or password.")
                self._reset()
                return

            profile = instaloader.Profile.from_username(L.context, username)

            if self.dl_posts.get():
                posts = list(profile.get_posts())
                total = len(posts)
                for i, post in enumerate(posts, 1):
                    self._set_status(f"Downloading post {i}/{total}…")
                    L.download_post(post, target=os.path.join(self.save_dir, f"@{username}"))
                    time.sleep(1)

            if self.dl_stories.get():
                self._set_status("Downloading stories…")
                try:
                    L.download_stories(userids=[profile.userid],
                                       filename_target=os.path.join(self.save_dir, f"@{username}_stories"))
                except Exception:
                    pass

            self._set_status(f"Done! Saved to {self.save_dir}/@{username}")
            messagebox.showinfo("Done", f"All downloads complete!\n\nSaved to:\n{self.save_dir}/@{username}")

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
