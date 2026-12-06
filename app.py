"""The Arrival 2026 – Lower Third Maker (Tkinter GUI).

Type a church/choir name (and optional place), click Generate, get an MP4.
Also: app.exe --cli "Name" "Place" out.mp4 [green|alpha]   (used by CI smoke test)
"""
import os, re, sys, threading, subprocess, traceback

def _cli():
    import lowerthird
    a = sys.argv[2:]
    mode = a.pop() if a and a[-1] in ('green', 'alpha') else 'green'
    out = a.pop(); name = a[0]; place = a[1] if len(a) > 1 else ''
    lowerthird.make(name, place, out, mode)

if len(sys.argv) > 1 and sys.argv[1] == '--cli':
    _cli(); sys.exit(0)

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import lowerthird

NAVY, GOLD, CREAM = '#0B1F4B', '#E1AD01', '#F3E3B0'

def default_dir():
    for d in (os.path.join(os.path.expanduser('~'), 'Desktop'), os.path.join(os.path.expanduser('~'), 'Downloads')):
        if os.path.isdir(d):
            return d
    return os.path.expanduser('~')

def safe(s):
    return re.sub(r'[\\/:*?"<>|]+', '', s).strip() or 'lower third'

class App:
    def __init__(self, root):
        self.root = root
        root.title('The Arrival 2026 – Lower Third Maker')
        root.configure(bg=NAVY); root.resizable(False, False)
        pad = dict(padx=18, pady=6)
        tk.Label(root, text='★  The Arrival 2026', fg=GOLD, bg=NAVY, font=('Segoe UI', 20, 'bold')).grid(row=0, column=0, columnspan=3, pady=(18, 0))
        tk.Label(root, text='Santa sleigh lower third maker', fg=CREAM, bg=NAVY, font=('Segoe UI', 11)).grid(row=1, column=0, columnspan=3, pady=(0, 12))

        tk.Label(root, text='Church / choir name', fg='white', bg=NAVY, font=('Segoe UI', 11, 'bold')).grid(row=2, column=0, sticky='w', **pad)
        self.name = tk.Entry(root, width=44, font=('Segoe UI', 12)); self.name.grid(row=2, column=1, columnspan=2, sticky='w', **pad)
        tk.Label(root, text='Place (optional)', fg='white', bg=NAVY, font=('Segoe UI', 11, 'bold')).grid(row=3, column=0, sticky='w', **pad)
        self.place = tk.Entry(root, width=44, font=('Segoe UI', 12)); self.place.grid(row=3, column=1, columnspan=2, sticky='w', **pad)

        tk.Label(root, text='Video type', fg='white', bg=NAVY, font=('Segoe UI', 11, 'bold')).grid(row=4, column=0, sticky='w', **pad)
        self.mode = tk.StringVar(value='green')
        f = tk.Frame(root, bg=NAVY); f.grid(row=4, column=1, columnspan=2, sticky='w', **pad)
        for txt, val in (('Green screen (.mp4)', 'green'), ('Transparent (.mov)', 'alpha')):
            tk.Radiobutton(f, text=txt, variable=self.mode, value=val, fg='white', bg=NAVY, selectcolor=NAVY,
                           activebackground=NAVY, activeforeground=GOLD, font=('Segoe UI', 11)).pack(side='left', padx=(0, 16))

        tk.Label(root, text='Save to', fg='white', bg=NAVY, font=('Segoe UI', 11, 'bold')).grid(row=5, column=0, sticky='w', **pad)
        self.folder = tk.StringVar(value=default_dir())
        tk.Entry(root, textvariable=self.folder, width=36, font=('Segoe UI', 10)).grid(row=5, column=1, sticky='w', padx=(18, 4), pady=6)
        tk.Button(root, text='Browse…', command=self.browse).grid(row=5, column=2, sticky='w', padx=(0, 18))

        self.btn = tk.Button(root, text='Generate video', command=self.go, bg=GOLD, fg=NAVY, activebackground='#F5D46B',
                             font=('Segoe UI', 13, 'bold'), relief='flat', padx=20, pady=6)
        self.btn.grid(row=6, column=0, columnspan=3, pady=(14, 6))
        self.bar = ttk.Progressbar(root, length=520, maximum=100); self.bar.grid(row=7, column=0, columnspan=3, padx=18, pady=4)
        self.status = tk.Label(root, text='', fg=CREAM, bg=NAVY, font=('Segoe UI', 10)); self.status.grid(row=8, column=0, columnspan=3)
        self.open_btn = tk.Button(root, text='Open folder', command=self.open_folder, state='disabled')
        self.open_btn.grid(row=9, column=0, columnspan=3, pady=(4, 18))
        self.name.focus_set()
        root.bind('<Return>', lambda e: self.go())

    def browse(self):
        d = filedialog.askdirectory(initialdir=self.folder.get())
        if d: self.folder.set(d)

    def open_folder(self):
        d = self.folder.get()
        if os.name == 'nt': os.startfile(d)
        else: subprocess.Popen(['xdg-open', d])

    def go(self):
        name = self.name.get().strip()
        if not name:
            messagebox.showwarning('Name missing', 'Please type the church or choir name.'); return
        place = self.place.get().strip()
        mode = self.mode.get()
        ext = '.mov' if mode == 'alpha' else '.mp4'
        tag = 'transparent' if mode == 'alpha' else 'green screen'
        out = os.path.join(self.folder.get(), f'{safe(name)} ({tag}){ext}')
        self.btn.config(state='disabled'); self.open_btn.config(state='disabled')
        self.bar['value'] = 0; self.status.config(text='Making the video… (about 30–60 seconds)')
        def prog(f): self.root.after(0, lambda: self.bar.configure(value=f * 100))
        def work():
            try:
                lowerthird.make(name, place, out, mode, prog)
                self.root.after(0, lambda: self.done(out, None))
            except Exception as e:
                tb = traceback.format_exc()
                self.root.after(0, lambda: self.done(out, tb))
        threading.Thread(target=work, daemon=True).start()

    def done(self, out, err):
        self.btn.config(state='normal')
        if err:
            self.status.config(text='Something went wrong.')
            messagebox.showerror('Error', err[-1500:])
        else:
            self.bar['value'] = 100
            self.status.config(text='Saved: ' + os.path.basename(out))
            self.open_btn.config(state='normal')

if __name__ == '__main__':
    root = tk.Tk(); App(root); root.mainloop()
