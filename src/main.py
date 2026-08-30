import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import queue
import os
import re
from pathlib import Path
import sys

if getattr(sys, 'frozen', False):
    ROOT_DIR = Path(sys.executable).parent
else:
    ROOT_DIR = Path(__file__).resolve().parent.parent

class MetadataInjectorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Vector Metadata Injector Pro")
        self.geometry("600x550")
        self.configure(bg="#2c3e50")

        self.ui_queue = queue.Queue()
        self.cancel_event = threading.Event()
        self.running = False

        self._setup_ui()
        self._pump_ui_queue()

    def _setup_ui(self):
        main_frame = tk.Frame(self, bg="#2c3e50", padx=20, pady=20)
        main_frame.pack(fill="both", expand=True)

        lbl_title = tk.Label(main_frame, text="Vector Metadata Injector", font=("Segoe UI", 16, "bold"), bg="#2c3e50", fg="white")
        lbl_title.pack(pady=(0, 20))

        # Target Folder
        frame_in = tk.Frame(main_frame, bg="#2c3e50")
        frame_in.pack(fill="x", pady=10)
        tk.Label(frame_in, text="SVG Directory:", bg="#2c3e50", fg="white", font=("Segoe UI", 10)).pack(side="left")
        self.str_in = tk.StringVar(value="")
        tk.Entry(frame_in, textvariable=self.str_in, font=("Segoe UI", 10), state="readonly", width=38).pack(side="left", padx=10)
        tk.Button(frame_in, text="Browse", command=self.browse_in).pack(side="left")

        # Global Metadata
        frame_meta = tk.Frame(main_frame, bg="#2c3e50")
        frame_meta.pack(fill="x", pady=5)
        
        tk.Label(frame_meta, text="Base <title>:", bg="#2c3e50", fg="white", font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w", pady=5)
        self.str_title = tk.StringVar(value="Stock Vector Illustration")
        tk.Entry(frame_meta, textvariable=self.str_title, font=("Segoe UI", 10), width=45).grid(row=0, column=1, pady=5)

        tk.Label(frame_meta, text="Base <desc>:", bg="#2c3e50", fg="white", font=("Segoe UI", 10)).grid(row=1, column=0, sticky="w", pady=5)
        self.str_desc = tk.StringVar(value="High quality vector graphic for design projects.")
        tk.Entry(frame_meta, textvariable=self.str_desc, font=("Segoe UI", 10), width=45).grid(row=1, column=1, pady=5)

        # Controls
        frame_ctrl = tk.Frame(main_frame, bg="#2c3e50")
        frame_ctrl.pack(fill="x", pady=15)

        self.btn_start = tk.Button(frame_ctrl, text="💉 INJECT METADATA", font=("Segoe UI", 11, "bold"), bg="#e67e22", fg="white", command=self.start_inject)
        self.btn_start.pack(side="left", fill="x", expand=True, padx=(0, 5))

        self.btn_cancel = tk.Button(frame_ctrl, text="■ STOP", font=("Segoe UI", 11, "bold"), bg="#c0392b", fg="white", state="disabled", command=self.stop_inject)
        self.btn_cancel.pack(side="left", fill="x", expand=True, padx=(5, 0))

        # Progress and Log
        self.progress = ttk.Progressbar(main_frame, orient="horizontal", mode="determinate")
        self.progress.pack(fill="x", pady=(10, 5))

        self.log_box = tk.Text(main_frame, height=8, font=("Consolas", 9), bg="#1e272e", fg="#d2dae2")
        self.log_box.pack(fill="both", expand=True)

    def browse_in(self):
        folder = filedialog.askdirectory()
        if folder:
            self.str_in.set(folder)

    def log(self, message):
        self.ui_queue.put(("log", message))

    def _pump_ui_queue(self):
        try:
            while True:
                msg_type, data = self.ui_queue.get_nowait()
                if msg_type == "log":
                    self.log_box.insert(tk.END, data + "\n")
                    self.log_box.see(tk.END)
                elif msg_type == "progress":
                    self.progress["value"] = data
                elif msg_type == "progress_max":
                    self.progress["maximum"] = data
                elif msg_type == "finish":
                    self.btn_start.config(state="normal", text="💉 INJECT METADATA", bg="#e67e22")
                    self.btn_cancel.config(state="disabled")
                    self.running = False
        except queue.Empty:
            pass
        finally:
            self.after(100, self._pump_ui_queue)

    def start_inject(self):
        target_dir = self.str_in.get()
        if not target_dir or not os.path.isdir(target_dir):
            messagebox.showwarning("Warning", "Please select a valid directory.")
            return

        self.running = True
        self.cancel_event.clear()
        self.btn_start.config(state="disabled", text="Injecting...", bg="#7f8c8d")
        self.btn_cancel.config(state="normal")
        self.log_box.delete("1.0", tk.END)
        self.progress["value"] = 0

        title_str = self.str_title.get().strip()
        desc_str = self.str_desc.get().strip()

        threading.Thread(target=self._inject_thread, args=(Path(target_dir), title_str, desc_str), daemon=True).start()

    def stop_inject(self):
        if self.running:
            self.cancel_event.set()
            self.log("[!] Stop requested...")
            self.btn_cancel.config(state="disabled", text="Stopping...")

    def _inject_svg(self, svg_content, title_text, desc_text):
        # Remove existing title/desc
        svg_content = re.sub(r'<title.*?>.*?</title>', '', svg_content, flags=re.IGNORECASE | re.DOTALL)
        svg_content = re.sub(r'<desc.*?>.*?</desc>', '', svg_content, flags=re.IGNORECASE | re.DOTALL)
        
        # Inject right after <svg ...>
        injection = f"\n  <title>{title_text}</title>\n  <desc>{desc_text}</desc>"
        # Find the end of the <svg ...> opening tag
        match = re.search(r'<svg[^>]*>', svg_content, re.IGNORECASE)
        if match:
            idx = match.end()
            return svg_content[:idx] + injection + svg_content[idx:]
        return svg_content

    def _inject_thread(self, target_dir, base_title, base_desc):
        try:
            files = []
            for p in target_dir.rglob("*.svg"):
                if not p.name.endswith("_injected.svg"):
                    files.append(p)
            
            if not files:
                self.log("[-] No raw SVG files found in directory.")
                return

            self.ui_queue.put(("progress_max", len(files)))
            self.log(f"[*] Found {len(files)} SVGs. Starting injection...")

            success_count = 0
            out_dir = target_dir / "Injected_SVGs"
            out_dir.mkdir(exist_ok=True)

            for idx, f in enumerate(files, 1):
                if self.cancel_event.is_set():
                    self.log("[!] Aborted.")
                    break
                
                try:
                    with open(f, "r", encoding="utf-8") as fr:
                        content = fr.read()
                    
                    dyn_title = f"{base_title} - {idx:03d}"
                    new_content = self._inject_svg(content, dyn_title, base_desc)
                    
                    dest_file = out_dir / f.name
                    with open(dest_file, "w", encoding="utf-8") as fw:
                        fw.write(new_content)
                    
                    success_count += 1
                except Exception as e:
                    self.log(f"[-] Failed {f.name}: {e}")

                if idx % 5 == 0:
                    self.ui_queue.put(("progress", idx))

            self.ui_queue.put(("progress", len(files)))
            self.log(f"\n[+] Injected metadata into {success_count}/{len(files)} SVGs!")
        except Exception as e:
            self.log(f"[-] Pipeline stopped: {e}")
        finally:
            self.ui_queue.put(("finish", None))
            self.log("[*] Task Completed.")

if __name__ == "__main__":
    app = MetadataInjectorApp()
    app.mainloop()
