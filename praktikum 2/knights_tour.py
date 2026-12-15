"""
=============================================================
  THE KNIGHT'S TOUR  -  Tugas Praktikum Graf
  Algoritma: Warnsdorff's Rule (Heuristik Greedy)
  Mode     : Open Tour & Closed Tour
  GUI      : tkinter (built-in Python)
=============================================================
"""

import tkinter as tk
from tkinter import messagebox
import time
import threading

# ---------------------------------------------------------
#  KONSTANTA
# ---------------------------------------------------------
BOARD_SIZE = 8
CELL_SIZE  = 72          # pixel per kotak
PADDING    = 40          # padding kiri/atas papan
ANIM_DELAY = 0.08        # detik antar langkah animasi

# Warna tema
BG_COLOR     = "#1a1a2e"
PANEL_BG     = "#16213e"
CELL_LIGHT   = "#f0d9b5"
CELL_DARK    = "#b58863"
CELL_VISIT   = "#6ab04c"
CELL_START   = "#e84393"
CELL_CURRENT = "#f9ca24"
LINE_COLOR   = "#00cec9"
CLOSED_COLOR = "#fd79a8"
TEXT_COLOR   = "#dfe6e9"
BTN_COLOR    = "#0984e3"
BTN_HOVER    = "#74b9ff"

# Gerakan kuda (dx, dy)
MOVES = [(2,1),(1,2),(-1,2),(-2,1),
         (-2,-1),(-1,-2),(1,-2),(2,-1)]

# ---------------------------------------------------------
#  ALGORITMA KNIGHT'S TOUR
# ---------------------------------------------------------

def is_valid(x, y, visited):
    return 0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE and visited[x][y] == -1

def get_degree(x, y, visited):
    """Hitung jumlah langkah valid dari posisi (x,y) - Warnsdorff's Rule."""
    count = 0
    for dx, dy in MOVES:
        nx, ny = x + dx, y + dy
        if is_valid(nx, ny, visited):
            count += 1
    return count

def can_attack(x, y, tx, ty):
    """Cek apakah (x,y) bisa menyerang (tx,ty) dengan gerakan kuda."""
    for dx, dy in MOVES:
        if x + dx == tx and y + dy == ty:
            return True
    return False

def warnsdorff(start_x, start_y, closed=False):
    """
    Mencari Knight's Tour dari (start_x, start_y) menggunakan Warnsdorff's heuristic.
    Jika closed=True, tour harus berakhir di kotak yang bisa menyerang start.
    Mengembalikan list koordinat (x,y) urutan kunjungan, atau None jika gagal.
    """
    visited = [[-1] * BOARD_SIZE for _ in range(BOARD_SIZE)]
    path = []
    x, y = start_x, start_y
    visited[x][y] = 0
    path.append((x, y))

    for step in range(1, BOARD_SIZE * BOARD_SIZE):
        neighbors = []
        for dx, dy in MOVES:
            nx, ny = x + dx, y + dy
            if is_valid(nx, ny, visited):
                deg = get_degree(nx, ny, visited)
                # Untuk closed tour: pada langkah terakhir, prioritaskan yg menyerang start
                if closed and step == BOARD_SIZE * BOARD_SIZE - 1:
                    bonus = -100 if can_attack(nx, ny, start_x, start_y) else 0
                    neighbors.append((deg + bonus, nx, ny))
                else:
                    neighbors.append((deg, nx, ny))
        if not neighbors:
            return None
        neighbors.sort()
        _, x, y = neighbors[0]
        visited[x][y] = step
        path.append((x, y))

    # Validasi closed tour
    if closed:
        lx, ly = path[-1]
        if not can_attack(lx, ly, start_x, start_y):
            return None
    return path

def find_tour(start_x, start_y, closed=False):
    """
    Coba titik awal pilihan user, jika closed tour gagal coba titik lain.
    """
    result = warnsdorff(start_x, start_y, closed)
    if result:
        return result
    if closed:
        for sx in range(BOARD_SIZE):
            for sy in range(BOARD_SIZE):
                if sx == start_x and sy == start_y:
                    continue
                result = warnsdorff(sx, sy, closed)
                if result:
                    return result
    return None

# ---------------------------------------------------------
#  KELAS GUI
# ---------------------------------------------------------

class KnightsTourApp:
    def __init__(self, root):
        self.root = root
        self.root.title("The Knight's Tour  -  Tugas Praktikum Graf")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)

        self.start_pos  = None
        self.path       = []
        self.animating  = False
        self.tour_type  = tk.StringVar(value="open")

        self._build_ui()
        self._draw_board()

    # == Layout =======================================
    def _build_ui(self):
        # Judul
        title_frame = tk.Frame(self.root, bg=BG_COLOR)
        title_frame.pack(pady=(16, 4))
        tk.Label(title_frame, text="The Knight's Tour",
                 font=("Segoe UI", 22, "bold"),
                 fg="#fdcb6e", bg=BG_COLOR).pack()
        tk.Label(title_frame, text="Algoritma Warnsdorff's Rule  |  Papan 8x8",
                 font=("Segoe UI", 10),
                 fg="#636e72", bg=BG_COLOR).pack()

        # Canvas papan
        canvas_size = BOARD_SIZE * CELL_SIZE + PADDING * 2
        self.canvas = tk.Canvas(self.root,
                                width=canvas_size, height=canvas_size,
                                bg=BG_COLOR, highlightthickness=0)
        self.canvas.pack(padx=20)
        self.canvas.bind("<Button-1>", self._on_click)

        # Panel kontrol
        ctrl = tk.Frame(self.root, bg=PANEL_BG, pady=12, padx=20)
        ctrl.pack(fill="x", padx=20, pady=(8, 0))

        # Mode
        mode_frame = tk.LabelFrame(ctrl, text="  Mode Tour  ",
                                   font=("Segoe UI", 9, "bold"),
                                   fg=TEXT_COLOR, bg=PANEL_BG,
                                   bd=1, relief="groove")
        mode_frame.grid(row=0, column=0, padx=(0, 16), sticky="ns")

        tk.Radiobutton(mode_frame, text="Open Tour",
                       variable=self.tour_type, value="open",
                       command=self._reset,
                       font=("Segoe UI", 10), fg=TEXT_COLOR,
                       bg=PANEL_BG, selectcolor=BG_COLOR,
                       activebackground=PANEL_BG,
                       activeforeground=BTN_HOVER).pack(anchor="w", padx=8, pady=2)
        tk.Radiobutton(mode_frame, text="Closed Tour",
                       variable=self.tour_type, value="closed",
                       command=self._reset,
                       font=("Segoe UI", 10), fg=CLOSED_COLOR,
                       bg=PANEL_BG, selectcolor=BG_COLOR,
                       activebackground=PANEL_BG,
                       activeforeground=CLOSED_COLOR).pack(anchor="w", padx=8, pady=2)

        # Info box
        info_frame = tk.Frame(ctrl, bg=PANEL_BG)
        info_frame.grid(row=0, column=1, sticky="ns")

        self.lbl_status = tk.Label(info_frame,
                                   text="Klik kotak papan untuk menentukan posisi awal kuda.",
                                   font=("Segoe UI", 9), fg=TEXT_COLOR,
                                   bg=PANEL_BG, wraplength=280, justify="left")
        self.lbl_status.pack(anchor="w")

        self.lbl_pos = tk.Label(info_frame, text="",
                                font=("Segoe UI", 9, "italic"),
                                fg="#74b9ff", bg=PANEL_BG)
        self.lbl_pos.pack(anchor="w")

        self.lbl_steps = tk.Label(info_frame, text="",
                                  font=("Segoe UI", 9),
                                  fg=CELL_VISIT, bg=PANEL_BG)
        self.lbl_steps.pack(anchor="w")

        # Tombol
        btn_frame = tk.Frame(ctrl, bg=PANEL_BG)
        btn_frame.grid(row=0, column=2, padx=(16, 0), sticky="ns")

        self.btn_solve = self._make_btn(btn_frame, "Selesaikan Sekarang", self._solve, BTN_COLOR)
        self.btn_solve.pack(fill="x", pady=2)

        self.btn_anim = self._make_btn(btn_frame, "Tampilkan Animasi", self._animate, "#6c5ce7")
        self.btn_anim.pack(fill="x", pady=2)

        self.btn_reset = self._make_btn(btn_frame, "Reset", self._reset, "#e17055")
        self.btn_reset.pack(fill="x", pady=2)

        # Legenda
        leg = tk.Frame(self.root, bg=BG_COLOR)
        leg.pack(pady=(6, 12))
        legends = [
            (CELL_START,   "Titik Awal"),
            (CELL_CURRENT, "Kuda Saat Ini"),
            (CELL_VISIT,   "Sudah Dikunjungi"),
            (LINE_COLOR,   "Rute Open Tour"),
            (CLOSED_COLOR, "Rute Closed Tour"),
        ]
        for color, label in legends:
            f = tk.Frame(leg, bg=BG_COLOR)
            f.pack(side="left", padx=8)
            tk.Canvas(f, width=14, height=14, bg=color,
                      highlightthickness=0).pack(side="left", padx=2)
            tk.Label(f, text=label, font=("Segoe UI", 8),
                     fg="#b2bec3", bg=BG_COLOR).pack(side="left")

    def _make_btn(self, parent, text, cmd, color):
        btn = tk.Button(parent, text=text, command=cmd,
                        font=("Segoe UI", 9, "bold"),
                        fg="white", bg=color,
                        activebackground=BTN_HOVER,
                        activeforeground="white",
                        relief="flat", padx=12, pady=5,
                        cursor="hand2", bd=0)
        def on_enter(e, b=btn, c=BTN_HOVER): b.config(bg=c, fg=BG_COLOR)
        def on_leave(e, b=btn, c=color):     b.config(bg=c, fg="white")
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn

    # == Papan ========================================
    def _draw_board(self):
        self.canvas.delete("all")
        self.cell_items = {}
        self.text_items = {}

        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                x1 = PADDING + col * CELL_SIZE
                y1 = PADDING + row * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE
                color = CELL_LIGHT if (row + col) % 2 == 0 else CELL_DARK
                rect = self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color, outline="#2d3436", width=1,
                    tags=f"cell_{row}_{col}"
                )
                self.cell_items[(row, col)] = rect

        # Label koordinat
        for i in range(BOARD_SIZE):
            cx = PADDING + i * CELL_SIZE + CELL_SIZE // 2
            cy = PADDING + i * CELL_SIZE + CELL_SIZE // 2
            self.canvas.create_text(cx, PADDING - 14,
                                    text=chr(ord('a') + i),
                                    font=("Segoe UI", 9, "bold"), fill="#636e72")
            self.canvas.create_text(cx, PADDING + BOARD_SIZE * CELL_SIZE + 14,
                                    text=chr(ord('a') + i),
                                    font=("Segoe UI", 9, "bold"), fill="#636e72")
            self.canvas.create_text(PADDING - 14, cy,
                                    text=str(BOARD_SIZE - i),
                                    font=("Segoe UI", 9, "bold"), fill="#636e72")
            self.canvas.create_text(PADDING + BOARD_SIZE * CELL_SIZE + 14, cy,
                                    text=str(BOARD_SIZE - i),
                                    font=("Segoe UI", 9, "bold"), fill="#636e72")

    def _cell_center(self, row, col):
        cx = PADDING + col * CELL_SIZE + CELL_SIZE // 2
        cy = PADDING + row * CELL_SIZE + CELL_SIZE // 2
        return cx, cy

    def _color_cell(self, row, col, color):
        self.canvas.itemconfig(self.cell_items[(row, col)], fill=color)

    def _draw_number(self, row, col, number):
        cx, cy = self._cell_center(row, col)
        self.canvas.create_text(cx, cy, text=str(number),
                                font=("Segoe UI", 11, "bold"),
                                fill="white", tags="numbers")

    def _draw_knight(self, row, col):
        self.canvas.delete("knight")
        cx, cy = self._cell_center(row, col)
        r = CELL_SIZE // 2 - 6
        self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r,
                                fill=CELL_CURRENT, outline="#2d3436",
                                width=2, tags="knight")
        self.canvas.create_text(cx, cy, text="N",
                                font=("Segoe UI", int(CELL_SIZE * 0.35), "bold"),
                                fill=BG_COLOR, tags="knight")

    # == Event klik ===================================
    def _on_click(self, event):
        if self.animating:
            return
        col = (event.x - PADDING) // CELL_SIZE
        row = (event.y - PADDING) // CELL_SIZE
        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
            self._reset(keep_mode=True)
            self.start_pos = (row, col)
            self._color_cell(row, col, CELL_START)
            self._draw_knight(row, col)
            pos_str = f"{chr(ord('a') + col)}{BOARD_SIZE - row}"
            self.lbl_pos.config(
                text=f"Posisi awal: {pos_str}  (baris {row + 1}, kolom {col + 1})")
            self.lbl_status.config(
                text="Posisi awal dipilih. Klik 'Selesaikan' atau 'Animasi'.")

    # == Selesaikan (tampilkan langsung) ==============
    def _solve(self):
        if self.animating:
            return
        if self.start_pos is None:
            messagebox.showinfo("Info",
                "Klik dulu kotak papan untuk menentukan posisi awal kuda!")
            return
        row, col = self.start_pos
        closed = (self.tour_type.get() == "closed")
        path = find_tour(col, row, closed)   # (x=col, y=row)

        if path is None:
            messagebox.showerror("Gagal",
                "Tidak ditemukan solusi untuk posisi dan mode yang dipilih.\n"
                "Coba posisi awal lain atau ganti mode.")
            return

        self.path = path
        self._render_full_path(path, closed)

    def _render_full_path(self, path, closed):
        self._draw_board()
        line_color = CLOSED_COLOR if closed else LINE_COLOR

        # Gambar semua garis rute
        for i in range(1, len(path)):
            x1c, y1c = path[i - 1]
            x2c, y2c = path[i]
            cx1, cy1 = self._cell_center(y1c, x1c)
            cx2, cy2 = self._cell_center(y2c, x2c)
            self.canvas.create_line(cx1, cy1, cx2, cy2,
                                    fill=line_color, width=2,
                                    arrow=tk.LAST,
                                    arrowshape=(10, 13, 4),
                                    tags="route")

        # Garis kembali ke awal (closed tour)
        if closed and len(path) == BOARD_SIZE * BOARD_SIZE:
            x1c, y1c = path[-1]
            x2c, y2c = path[0]
            cx1, cy1 = self._cell_center(y1c, x1c)
            cx2, cy2 = self._cell_center(y2c, x2c)
            self.canvas.create_line(cx1, cy1, cx2, cy2,
                                    fill=CLOSED_COLOR, width=2.5,
                                    dash=(6, 3), arrow=tk.LAST,
                                    arrowshape=(10, 13, 4),
                                    tags="route")

        # Warnai dan beri nomor semua sel
        for step, (xc, yc) in enumerate(path):
            color = CELL_START if step == 0 else CELL_VISIT
            self._color_cell(yc, xc, color)
            self._draw_number(yc, xc, step + 1)

        # Tampilkan kuda di posisi terakhir
        lx, ly = path[-1]
        self._draw_knight(ly, lx)

        tour_label = "Closed Tour" if closed else "Open Tour"
        self.lbl_status.config(
            text=f"Selesai! {tour_label}  -  {len(path)} kotak dikunjungi.")
        self.lbl_steps.config(text=f"Total langkah: {len(path) - 1}")

    # == Animasi ======================================
    def _animate(self):
        if self.animating:
            return
        if self.start_pos is None:
            messagebox.showinfo("Info",
                "Klik dulu kotak papan untuk menentukan posisi awal kuda!")
            return
        row, col = self.start_pos
        closed = (self.tour_type.get() == "closed")
        path = find_tour(col, row, closed)

        if path is None:
            messagebox.showerror("Gagal",
                "Tidak ditemukan solusi untuk posisi dan mode yang dipilih.\n"
                "Coba posisi awal lain atau ganti mode.")
            return

        self.path = path
        self.animating = True
        self.lbl_status.config(text="Animasi berjalan...")
        t = threading.Thread(target=self._run_animation,
                             args=(path, closed), daemon=True)
        t.start()

    def _run_animation(self, path, closed):
        line_color = CLOSED_COLOR if closed else LINE_COLOR
        self._draw_board()

        for step, (xc, yc) in enumerate(path):
            if step == 0:
                self.canvas.itemconfig(self.cell_items[(yc, xc)], fill=CELL_START)
            else:
                prev_xc, prev_yc = path[step - 1]
                self.canvas.itemconfig(self.cell_items[(prev_yc, prev_xc)], fill=CELL_VISIT)
                self._draw_number(prev_yc, prev_xc, step)

                cx1, cy1 = self._cell_center(prev_yc, prev_xc)
                cx2, cy2 = self._cell_center(yc, xc)
                self.canvas.create_line(cx1, cy1, cx2, cy2,
                                        fill=line_color, width=2,
                                        arrow=tk.LAST,
                                        arrowshape=(10, 13, 4),
                                        tags="route")
                self.canvas.itemconfig(self.cell_items[(yc, xc)], fill=CELL_CURRENT)

            self._draw_knight(yc, xc)
            self.lbl_steps.config(
                text=f"Langkah: {step + 1} / {BOARD_SIZE * BOARD_SIZE}")
            self.canvas.update()
            time.sleep(ANIM_DELAY)

        # Nomor langkah terakhir
        last_xc, last_yc = path[-1]
        self.canvas.itemconfig(self.cell_items[(last_yc, last_xc)], fill=CELL_VISIT)
        self._draw_number(last_yc, last_xc, len(path))

        # Garis closed tour kembali ke awal
        if closed and len(path) == BOARD_SIZE * BOARD_SIZE:
            x1c, y1c = path[-1]
            x2c, y2c = path[0]
            cx1, cy1 = self._cell_center(y1c, x1c)
            cx2, cy2 = self._cell_center(y2c, x2c)
            self.canvas.create_line(cx1, cy1, cx2, cy2,
                                    fill=CLOSED_COLOR, width=2.5,
                                    dash=(6, 3), arrow=tk.LAST,
                                    arrowshape=(10, 13, 4),
                                    tags="route")
            self.canvas.update()

        self._draw_knight(last_yc, last_xc)
        tour_label = "Closed Tour" if closed else "Open Tour"
        self.lbl_status.config(
            text=f"Selesai! {tour_label}  -  {len(path)} kotak dikunjungi.")
        self.lbl_steps.config(text=f"Total langkah: {len(path) - 1}")
        self.animating = False

    # == Reset ========================================
    def _reset(self, keep_mode=False):
        if self.animating:
            return
        self.start_pos = None
        self.path = []
        self._draw_board()
        self.lbl_status.config(
            text="Klik kotak papan untuk menentukan posisi awal kuda.")
        self.lbl_pos.config(text="")
        self.lbl_steps.config(text="")


# ---------------------------------------------------------
#  MAIN
# ---------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    root.configure(bg=BG_COLOR)

    w, h = 820, 760
    root.update_idletasks()
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    root.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")

    app = KnightsTourApp(root)
    root.mainloop()
