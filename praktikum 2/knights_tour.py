"""
=============================================================
  THE KNIGHT'S TOUR  -  Tugas Praktikum Graf
  Algoritma: Warnsdorff's Rule (+ tie-breaking, backtracking, rotasi siklus)
  Mode     : Open Tour & Closed Tour
  Ukuran   : Dinamis 5x5 sampai 8x8 (maksimal 8x8)
  GUI      : tkinter (built-in Python)
=============================================================
"""

import tkinter as tk
from tkinter import messagebox

# ---------------------------------------------------------
#  KONSTANTA
# ---------------------------------------------------------
MIN_BOARD_SIZE = 5
MAX_BOARD_SIZE = 8
DEFAULT_SIZE   = 8
BOARD_PIXEL    = 480     # lebar & tinggi area kotak papan (tetap stabil saat ukuran berubah)
PADDING        = 28      # padding kiri/atas papan
ANIM_MS        = 60      # milidetik antar langkah animasi

# Warna tema (kontras tinggi agar garis rute terlihat jelas)
BG_COLOR       = "#1a1a2e"
PANEL_BG       = "#16213e"
CELL_LIGHT     = "#f8f4ec"
CELL_DARK      = "#dfd0b8"
CELL_START     = "#ffeaa7"
CELL_END       = "#fab1a0"
CELL_CURRENT   = "#f9ca24"
OPEN_LINE      = "#1e272e"
CLOSED_LINE    = "#c0392b"
CLOSED_BACK    = "#e84393"
TEXT_COLOR     = "#dfe6e9"
BTN_COLOR      = "#0984e3"
BTN_HOVER      = "#74b9ff"
SIZE_BTN_BG    = "#273c75"
SIZE_BTN_ACT   = "#00a8ff"

# 8 kemungkinan gerakan kuda (dx, dy)
BASE_MOVES = [
    (2, 1), (1, 2), (-1, 2), (-2, 1),
    (-2, -1), (-1, -2), (1, -2), (2, -1),
]


# ---------------------------------------------------------
#  ALGORITMA KNIGHT'S TOUR (WARNSDORFF'S RULE)
# ---------------------------------------------------------

def is_valid(x, y, visited, board_size):
    return 0 <= x < board_size and 0 <= y < board_size and visited[x][y] == -1


def get_degree(x, y, visited, board_size):
    """Hitung jumlah langkah valid dari posisi (x, y) - Warnsdorff's Rule."""
    count = 0
    for dx, dy in BASE_MOVES:
        nx, ny = x + dx, y + dy
        if is_valid(nx, ny, visited, board_size):
            count += 1
    return count


def can_attack(x, y, tx, ty):
    """Cek apakah (x, y) berada pada attacking square dari (tx, ty)."""
    return (abs(x - tx), abs(y - ty)) in ((1, 2), (2, 1))


def edge_distance(x, y, board_size):
    """Jarak dari pusat papan (untuk tie-breaking ke arah tepi terlebih dulu)."""
    center = (board_size - 1) / 2.0
    return -((x - center) ** 2 + (y - center) ** 2)


def check_feasibility(start_x, start_y, board_size, closed=False):
    """
    Cek kelayakan matematis Knight's Tour pada papan N x N.
    Mengembalikan (True, None) jika solusi ada, atau (False, alasan).
    """
    if board_size <= 4:
        return (
            False,
            f"Pada papan {board_size}×{board_size}, secara matematis tidak ada solusi Knight's Tour.\n"
            "Minimal ukuran 5×5 untuk Open Tour dan 6×6 untuk Closed Tour.",
        )

    if closed and board_size % 2 == 1:
        return (
            False,
            f"Closed Tour tidak mungkin ada pada papan {board_size}×{board_size} "
            f"(jumlah kotak ganjil: {board_size * board_size}).\n"
            "Kuda selalu berpindah ke warna kotak yang berlawanan, sehingga tidak bisa membentuk siklus tertutup.\n"
            "Gunakan mode Open Tour atau pilih ukuran genap (6×6 / 8×8).",
        )

    if not closed and board_size % 2 == 1 and (start_x + start_y) % 2 == 1:
        majority = (board_size * board_size + 1) // 2
        return (
            False,
            f"Pada papan ganjil {board_size}×{board_size}, Open Tour hanya bisa dimulai dari kotak warna terang "
            f"(jumlah kotak terang {majority} lebih banyak dari kotak gelap {board_size * board_size - majority}).\n"
            "Silakan klik kotak warna terang sebagai posisi awal!",
        )

    return True, None


def warnsdorff(start_x, start_y, board_size, closed=False, move_order=None, use_edge_tiebreak=False):
    """
    Mencari Knight's Tour dari (start_x, start_y) menggunakan Warnsdorff's Rule.
    """
    moves = move_order if move_order is not None else BASE_MOVES
    visited = [[-1] * board_size for _ in range(board_size)]
    path = [(start_x, start_y)]
    x, y = start_x, start_y
    visited[x][y] = 0

    total = board_size * board_size
    for step in range(1, total):
        neighbors = []
        for idx, (dx, dy) in enumerate(moves):
            nx, ny = x + dx, y + dy
            if is_valid(nx, ny, visited, board_size):
                deg = get_degree(nx, ny, visited, board_size)
                priority = 0
                if closed:
                    if step == total - 1:
                        priority = -100 if can_attack(nx, ny, start_x, start_y) else 100
                    elif can_attack(nx, ny, start_x, start_y) and deg == 0:
                        priority = 50
                tie = edge_distance(nx, ny, board_size) if use_edge_tiebreak else idx
                neighbors.append((priority, deg, tie, nx, ny))

        if not neighbors:
            return None

        neighbors.sort()
        _, _, _, x, y = neighbors[0]
        visited[x][y] = step
        path.append((x, y))

    if closed and not can_attack(path[-1][0], path[-1][1], start_x, start_y):
        return None
    return path


def warnsdorff_backtrack(start_x, start_y, board_size, closed=False, prefer_non_attacking=False, max_nodes=80000):
    """
    Backtracking terarah menggunakan heuristik Warnsdorff sebagai cadangan
    jika pencarian greedy murni menemui jalan buntu (misal pada papan 5x5 / 6x6 / 7x7).
    """
    total = board_size * board_size
    visited = [[-1] * board_size for _ in range(board_size)]
    visited[start_x][start_y] = 0
    path = [(start_x, start_y)]
    nodes = [0]

    def dfs(x, y, step):
        if step == total:
            if closed:
                return can_attack(x, y, start_x, start_y)
            if prefer_non_attacking:
                return not can_attack(x, y, start_x, start_y)
            return True

        nodes[0] += 1
        if nodes[0] > max_nodes:
            return False

        candidates = []
        for dx, dy in BASE_MOVES:
            nx, ny = x + dx, y + dy
            if is_valid(nx, ny, visited, board_size):
                deg = get_degree(nx, ny, visited, board_size)
                # Pruning: jangan buat jalan buntu kecuali langkah terakhir
                if deg == 0 and step < total - 1:
                    continue
                priority = 0
                if closed and step == total - 1:
                    if not can_attack(nx, ny, start_x, start_y):
                        continue
                    priority = -100
                candidates.append((priority, deg, edge_distance(nx, ny, board_size), nx, ny))

        candidates.sort()
        for _, _, _, nx, ny in candidates:
            visited[nx][ny] = step
            path.append((nx, ny))
            if dfs(nx, ny, step + 1):
                return True
            path.pop()
            visited[nx][ny] = -1
        return False

    return path if dfs(start_x, start_y, 1) else None


def _move_rotations():
    """Variasi urutan gerakan untuk tie-breaking Warnsdorff."""
    orders = []
    for shift in range(len(BASE_MOVES)):
        orders.append(BASE_MOVES[shift:] + BASE_MOVES[:shift])
    rev = list(reversed(BASE_MOVES))
    for shift in range(len(rev)):
        orders.append(rev[shift:] + rev[:shift])
    return orders


def find_tour(start_x, start_y, board_size=DEFAULT_SIZE, closed=False):
    """
    Mencari Knight's Tour dari titik awal (start_x, start_y) pada papan board_size x board_size.
    - Open Tour  : mulai di (start_x, start_y), berakhir di kotak non-attacking.
    - Closed Tour: mulai di (start_x, start_y), berakhir di attacking square dari start.
    """
    ok, _ = check_feasibility(start_x, start_y, board_size, closed)
    if not ok:
        return None

    orders = _move_rotations()

    if not closed:
        fallback_open = None
        for use_edge in (True, False):
            for order in orders:
                result = warnsdorff(start_x, start_y, board_size, closed=False,
                                    move_order=order, use_edge_tiebreak=use_edge)
                if result is not None:
                    if not can_attack(result[-1][0], result[-1][1], start_x, start_y):
                        return result
                    if fallback_open is None:
                        fallback_open = result
        # Coba backtracking Warnsdorff jika greedy belum menemukan open tour
        bt = warnsdorff_backtrack(start_x, start_y, board_size, closed=False, prefer_non_attacking=True)
        if bt is not None:
            return bt
        if fallback_open is not None:
            return fallback_open
        return warnsdorff_backtrack(start_x, start_y, board_size, closed=False, prefer_non_attacking=False)

    # Closed tour: coba greedy langsung dari titik awal pilihan user
    for use_edge in (True, False):
        for order in orders:
            result = warnsdorff(start_x, start_y, board_size, closed=True,
                                move_order=order, use_edge_tiebreak=use_edge)
            if result is not None:
                return result

    # Cari siklus Hamilton secara cepat lalu putar agar dimulai tepat di (start_x, start_y)
    for sx in range(board_size):
        for sy in range(board_size):
            for use_edge in (True, False):
                for order in orders:
                    cycle = warnsdorff(sx, sy, board_size, closed=True,
                                       move_order=order, use_edge_tiebreak=use_edge)
                    if cycle is not None:
                        idx = cycle.index((start_x, start_y))
                        return cycle[idx:] + cycle[:idx]

    # Cadangan backtracking Warnsdorff
    bt = warnsdorff_backtrack(start_x, start_y, board_size, closed=True, max_nodes=20000)
    if bt is not None:
        return bt

    for sx in range(board_size):
        for sy in range(board_size):
            cycle = warnsdorff_backtrack(sx, sy, board_size, closed=True, max_nodes=20000)
            if cycle is not None:
                idx = cycle.index((start_x, start_y))
                return cycle[idx:] + cycle[:idx]

    return None


def coord_to_chess(col, row, board_size):
    """Konversi koordinat (col, row) ke notasi catur (misal c6)."""
    return f"{chr(ord('a') + col)}{board_size - row}"


# ---------------------------------------------------------
#  KELAS GUI
# ---------------------------------------------------------

class KnightsTourApp:
    def __init__(self, root):
        self.root = root
        self.root.title("The Knight's Tour  -  Tugas Praktikum Graf")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(True, True)

        self.board_size  = DEFAULT_SIZE
        self.cell_size   = BOARD_PIXEL // self.board_size
        self.start_pos   = None
        self.path        = []
        self.animating   = False
        self.anim_job    = None
        self.tour_type   = tk.StringVar(value="open")
        self.show_nums   = tk.BooleanVar(value=True)
        self.size_btns   = {}

        self._build_ui()
        self._update_size_buttons()
        self._draw_board()

    # == Layout =======================================
    def _build_ui(self):
        # Judul
        title_frame = tk.Frame(self.root, bg=BG_COLOR)
        title_frame.pack(pady=(10, 4))
        tk.Label(title_frame, text="The Knight's Tour",
                 font=("Segoe UI", 20, "bold"),
                 fg="#fdcb6e", bg=BG_COLOR).pack()
        self.lbl_subtitle = tk.Label(
            title_frame,
            text=f"Algoritma Warnsdorff's Rule  |  Papan {self.board_size}×{self.board_size}",
            font=("Segoe UI", 9),
            fg="#a4b0be", bg=BG_COLOR,
        )
        self.lbl_subtitle.pack()

        # Kontainer utama (papan kiri, kontrol kanan)
        main_frame = tk.Frame(self.root, bg=BG_COLOR)
        main_frame.pack(padx=16, pady=(4, 12))

        # Canvas papan (ukuran luar tetap agar jendela stabil saat ukuran papan diubah)
        canvas_size = BOARD_PIXEL + PADDING * 2
        self.canvas = tk.Canvas(main_frame,
                                width=canvas_size, height=canvas_size,
                                bg=BG_COLOR, highlightthickness=0)
        self.canvas.pack(side="left", padx=(0, 12))
        self.canvas.bind("<Button-1>", self._on_click)

        # Panel kontrol di samping kanan
        ctrl = tk.Frame(main_frame, bg=PANEL_BG, pady=10, padx=14, width=265)
        ctrl.pack(side="left", fill="y")

        # Pilih Ukuran Papan (5x5 - 8x8)
        size_frame = tk.LabelFrame(ctrl, text="  Ukuran Papan (5×5 – 8×8)  ",
                                   font=("Segoe UI", 9, "bold"),
                                   fg=TEXT_COLOR, bg=PANEL_BG,
                                   bd=1, relief="groove", padx=6, pady=6)
        size_frame.pack(fill="x", pady=(0, 8))

        for idx, n in enumerate(range(MIN_BOARD_SIZE, MAX_BOARD_SIZE + 1)):
            btn = tk.Button(
                size_frame, text=f"{n}×{n}",
                command=lambda size=n: self._set_board_size(size),
                font=("Segoe UI", 9, "bold"),
                fg="white", bg=SIZE_BTN_BG,
                activebackground=SIZE_BTN_ACT, activeforeground="white",
                relief="flat", padx=6, pady=4, cursor="hand2", bd=0,
            )
            btn.grid(row=0, column=idx, padx=3, pady=2, sticky="ew")
            size_frame.grid_columnconfigure(idx, weight=1)
            self.size_btns[n] = btn

        # Mode Tour
        mode_frame = tk.LabelFrame(ctrl, text="  Mode Tour  ",
                                   font=("Segoe UI", 9, "bold"),
                                   fg=TEXT_COLOR, bg=PANEL_BG,
                                   bd=1, relief="groove")
        mode_frame.pack(fill="x", pady=(0, 8))

        tk.Radiobutton(mode_frame, text="Open Tour (sebarang akhir)",
                       variable=self.tour_type, value="open",
                       command=self._on_mode_change,
                       font=("Segoe UI", 9), fg=TEXT_COLOR,
                       bg=PANEL_BG, selectcolor=BG_COLOR,
                       activebackground=PANEL_BG,
                       activeforeground=BTN_HOVER).pack(anchor="w", padx=8, pady=1)
        tk.Radiobutton(mode_frame, text="Closed Tour (attacking square)",
                       variable=self.tour_type, value="closed",
                       command=self._on_mode_change,
                       font=("Segoe UI", 9), fg="#fd79a8",
                       bg=PANEL_BG, selectcolor=BG_COLOR,
                       activebackground=PANEL_BG,
                       activeforeground="#fd79a8").pack(anchor="w", padx=8, pady=1)

        # Opsi tampilan nomor
        self.chk_nums = tk.Checkbutton(
            ctrl,
            text=f"Tampilkan nomor urutan (1–{self.board_size * self.board_size})",
            variable=self.show_nums,
            command=self._toggle_numbers,
            font=("Segoe UI", 9), fg=TEXT_COLOR,
            bg=PANEL_BG, selectcolor=BG_COLOR,
            activebackground=PANEL_BG,
            activeforeground=TEXT_COLOR,
        )
        self.chk_nums.pack(anchor="w", pady=(0, 8))

        # Tombol aksi
        btn_frame = tk.Frame(ctrl, bg=PANEL_BG)
        btn_frame.pack(fill="x", pady=(0, 8))

        self.btn_solve = self._make_btn(btn_frame, "Selesaikan Sekarang", self._solve, BTN_COLOR)
        self.btn_solve.pack(fill="x", pady=2)

        self.btn_anim = self._make_btn(btn_frame, "Tampilkan Animasi", self._animate, "#6c5ce7")
        self.btn_anim.pack(fill="x", pady=2)

        self.btn_reset = self._make_btn(btn_frame, "Reset", self._reset, "#e17055")
        self.btn_reset.pack(fill="x", pady=2)

        # Info box
        info_frame = tk.LabelFrame(ctrl, text="  Status  ",
                                   font=("Segoe UI", 9, "bold"),
                                   fg=TEXT_COLOR, bg=PANEL_BG,
                                   bd=1, relief="groove", padx=8, pady=5)
        info_frame.pack(fill="x", pady=(0, 8))

        self.lbl_status = tk.Label(info_frame,
                                   text="Klik kotak papan untuk menentukan posisi awal kuda.",
                                   font=("Segoe UI", 9), fg=TEXT_COLOR,
                                   bg=PANEL_BG, wraplength=225, justify="left")
        self.lbl_status.pack(anchor="w")

        self.lbl_pos = tk.Label(info_frame, text="",
                                font=("Segoe UI", 9, "italic"),
                                fg="#74b9ff", bg=PANEL_BG,
                                wraplength=225, justify="left")
        self.lbl_pos.pack(anchor="w", pady=(3, 0))

        self.lbl_steps = tk.Label(info_frame, text="",
                                  font=("Segoe UI", 9),
                                  fg="#55efc4", bg=PANEL_BG,
                                  wraplength=225, justify="left")
        self.lbl_steps.pack(anchor="w", pady=(2, 0))

        # Legenda
        leg = tk.LabelFrame(ctrl, text="  Legenda  ",
                            font=("Segoe UI", 9, "bold"),
                            fg=TEXT_COLOR, bg=PANEL_BG,
                            bd=1, relief="groove", padx=8, pady=4)
        leg.pack(fill="x")
        legends = [
            (CELL_START,  "Titik Awal (•)"),
            (CELL_END,    "Titik Akhir (→)"),
            (OPEN_LINE,   "Garis Rute Open Tour"),
            (CLOSED_LINE, "Garis Rute Closed Tour"),
            (CLOSED_BACK, "Garis Kembali ke Awal"),
        ]
        for color, label in legends:
            f = tk.Frame(leg, bg=PANEL_BG)
            f.pack(anchor="w", pady=1)
            tk.Canvas(f, width=13, height=13, bg=color,
                      highlightthickness=1, highlightbackground="#636e72").pack(side="left", padx=(0, 6))
            tk.Label(f, text=label, font=("Segoe UI", 8),
                     fg="#dfe6e9", bg=PANEL_BG).pack(side="left")

    def _make_btn(self, parent, text, cmd, color):
        btn = tk.Button(parent, text=text, command=cmd,
                        font=("Segoe UI", 9, "bold"),
                        fg="white", bg=color,
                        activebackground=BTN_HOVER,
                        activeforeground="white",
                        relief="flat", padx=12, pady=4,
                        cursor="hand2", bd=0)
        def on_enter(e, b=btn, c=BTN_HOVER): b.config(bg=c, fg=BG_COLOR)
        def on_leave(e, b=btn, c=color):     b.config(bg=c, fg="white")
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn

    def _update_size_buttons(self):
        for n, btn in self.size_btns.items():
            if n == self.board_size:
                btn.config(bg=SIZE_BTN_ACT, fg=BG_COLOR)
            else:
                btn.config(bg=SIZE_BTN_BG, fg="white")

    def _set_board_size(self, new_size):
        new_size = max(MIN_BOARD_SIZE, min(MAX_BOARD_SIZE, new_size))
        if new_size == self.board_size:
            return
        self._cancel_animation()
        self.board_size = new_size
        self.cell_size = BOARD_PIXEL // self.board_size
        self.start_pos = None
        self.path = []
        self._update_size_buttons()
        self.lbl_subtitle.config(
            text=f"Algoritma Warnsdorff's Rule  |  Papan {self.board_size}×{self.board_size}"
        )
        self.chk_nums.config(
            text=f"Tampilkan nomor urutan (1–{self.board_size * self.board_size})"
        )
        self._draw_board()
        self.lbl_status.config(
            text=f"Ukuran papan diubah ke {self.board_size}×{self.board_size}. Klik kotak untuk posisi awal kuda."
        )
        self.lbl_pos.config(text="")
        self.lbl_steps.config(text="")

    # == Papan ========================================
    def _board_origin(self):
        """Offset agar papan selalu tepat di tengah canvas."""
        actual_board = self.board_size * self.cell_size
        offset = PADDING + (BOARD_PIXEL - actual_board) // 2
        return offset, offset

    def _draw_board(self):
        self.canvas.delete("all")
        self.cell_items = {}
        ox, oy = self._board_origin()
        n = self.board_size
        cs = self.cell_size

        for row in range(n):
            for col in range(n):
                x1 = ox + col * cs
                y1 = oy + row * cs
                x2 = x1 + cs
                y2 = y1 + cs
                color = CELL_LIGHT if (row + col) % 2 == 0 else CELL_DARK
                rect = self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color, outline="#8d7b68", width=1,
                    tags=f"cell_{row}_{col}"
                )
                self.cell_items[(row, col)] = rect

        # Bingkai luar papan
        self.canvas.create_rectangle(ox, oy, ox + n * cs, oy + n * cs,
                                     outline="#2d3436", width=2)

        # Label koordinat catur
        for i in range(n):
            cx = ox + i * cs + cs // 2
            cy = oy + i * cs + cs // 2
            self.canvas.create_text(cx, oy - 13,
                                    text=chr(ord('a') + i),
                                    font=("Segoe UI", 9, "bold"), fill="#b2bec3")
            self.canvas.create_text(cx, oy + n * cs + 13,
                                    text=chr(ord('a') + i),
                                    font=("Segoe UI", 9, "bold"), fill="#b2bec3")
            self.canvas.create_text(ox - 13, cy,
                                    text=str(n - i),
                                    font=("Segoe UI", 9, "bold"), fill="#b2bec3")
            self.canvas.create_text(ox + n * cs + 13, cy,
                                    text=str(n - i),
                                    font=("Segoe UI", 9, "bold"), fill="#b2bec3")

    def _cell_center(self, row, col):
        ox, oy = self._board_origin()
        cx = ox + col * self.cell_size + self.cell_size // 2
        cy = oy + row * self.cell_size + self.cell_size // 2
        return cx, cy

    def _color_cell(self, row, col, color):
        self.canvas.itemconfig(self.cell_items[(row, col)], fill=color)

    def _draw_number(self, row, col, number):
        """Tampilkan nomor langkah di pojok kiri atas kotak agar tidak menutupi garis rute."""
        if not self.show_nums.get():
            return
        ox, oy = self._board_origin()
        x = ox + col * self.cell_size + 6
        y = oy + row * self.cell_size + 5
        font_size = max(8, min(11, self.cell_size // 7))
        self.canvas.create_text(x, y, text=str(number),
                                anchor="nw",
                                font=("Segoe UI", font_size, "bold"),
                                fill="#2f3542", tags="numbers")

    def _draw_start_dot(self, row, col, color):
        """Titik awal (•) seperti pada ilustrasi rute Knight's Tour."""
        cx, cy = self._cell_center(row, col)
        r = 6
        self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r,
                                fill=color, outline="white", width=1.5,
                                tags="markers")

    def _draw_knight(self, row, col):
        self.canvas.delete("knight")
        cx, cy = self._cell_center(row, col)
        r = min(26, self.cell_size // 2 - 8)
        self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r,
                                fill=CELL_CURRENT, outline="#2d3436",
                                width=2, tags="knight")
        font_size = max(14, min(28, int(self.cell_size * 0.4)))
        self.canvas.create_text(cx, cy, text="♞",
                                font=("Segoe UI Symbol", font_size, "bold"),
                                fill=BG_COLOR, tags="knight")

    # == Event ========================================
    def _cancel_animation(self):
        if self.anim_job is not None:
            self.root.after_cancel(self.anim_job)
            self.anim_job = None
        self.animating = False

    def _on_mode_change(self):
        self._cancel_animation()
        if self.start_pos is not None and self.path:
            self._solve()

    def _toggle_numbers(self):
        if self.path and not self.animating:
            closed = (self.tour_type.get() == "closed")
            self._render_full_path(self.path, closed)

    def _on_click(self, event):
        self._cancel_animation()
        ox, oy = self._board_origin()
        col = (event.x - ox) // self.cell_size
        row = (event.y - oy) // self.cell_size
        if 0 <= row < self.board_size and 0 <= col < self.board_size:
            self._draw_board()
            self.path = []
            self.start_pos = (row, col)
            self._color_cell(row, col, CELL_START)
            self._draw_knight(row, col)
            pos_str = coord_to_chess(col, row, self.board_size)
            self.lbl_pos.config(
                text=f"Posisi awal: {pos_str} (baris {row + 1}, kolom {col + 1})")
            self.lbl_status.config(
                text="Posisi awal dipilih. Klik 'Selesaikan Sekarang' atau 'Tampilkan Animasi'.")
            self.lbl_steps.config(text="")

    # == Helper pencarian =============================
    def _compute_tour(self):
        if self.start_pos is None:
            messagebox.showinfo(
                "Info",
                "Klik dulu salah satu kotak papan untuk menentukan posisi awal kuda!",
            )
            return None, None

        row, col = self.start_pos
        closed = (self.tour_type.get() == "closed")

        ok, reason = check_feasibility(col, row, self.board_size, closed)
        if not ok:
            messagebox.showwarning("Tidak Ada Solusi Matematis", reason)
            self.lbl_status.config(text=reason.splitlines()[0])
            return None, None

        path = find_tour(col, row, self.board_size, closed)
        if path is None:
            messagebox.showerror(
                "Gagal",
                "Tidak ditemukan solusi untuk posisi, ukuran, dan mode yang dipilih.",
            )
            return None, None

        return path, closed

    # == Selesaikan (tampilkan langsung) ==============
    def _solve(self):
        self._cancel_animation()
        path, closed = self._compute_tour()
        if path is None:
            return
        self.path = path
        self._render_full_path(path, closed)

    def _render_full_path(self, path, closed):
        self._draw_board()
        line_color = CLOSED_LINE if closed else OPEN_LINE
        total = self.board_size * self.board_size

        sx, sy = path[0]
        lx, ly = path[-1]
        self._color_cell(sy, sx, CELL_START)
        self._color_cell(ly, lx, CELL_END)

        # Nomor langkah di pojok tiap sel (opsional)
        for step, (xc, yc) in enumerate(path):
            self._draw_number(yc, xc, step + 1)

        # Gambar rute perjalanan bersih seperti diagram (panah hanya di segmen akhir)
        for i in range(1, len(path)):
            x1c, y1c = path[i - 1]
            x2c, y2c = path[i]
            cx1, cy1 = self._cell_center(y1c, x1c)
            cx2, cy2 = self._cell_center(y2c, x2c)
            is_last = (i == len(path) - 1)
            self.canvas.create_line(
                cx1, cy1, cx2, cy2,
                fill=line_color,
                width=2.2 if is_last else 1.8,
                arrow=tk.LAST if is_last else tk.NONE,
                arrowshape=(10, 12, 4),
                tags="route",
            )

        # Untuk closed tour: gambar garis putus-putus kembali dari attacking square ke titik awal
        if closed and len(path) == total:
            cx1, cy1 = self._cell_center(ly, lx)
            cx2, cy2 = self._cell_center(sy, sx)
            self.canvas.create_line(
                cx1, cy1, cx2, cy2,
                fill=CLOSED_BACK, width=2.5,
                dash=(6, 4), arrow=tk.LAST,
                arrowshape=(10, 12, 4),
                tags="route",
            )

        # Titik awal (•) di pusat kotak start
        self._draw_start_dot(sy, sx, line_color)

        start_str = coord_to_chess(sx, sy, self.board_size)
        end_str = coord_to_chess(lx, ly, self.board_size)
        tour_label = "Closed Tour" if closed else "Open Tour"
        attack_note = (f"Akhir: {end_str} (attacking square ke {start_str} ✓)"
                       if closed else f"Akhir: {end_str} (sebarang kotak)")

        self.lbl_status.config(
            text=f"Selesai! {tour_label} ({self.board_size}×{self.board_size}) — {len(path)}/{total} kotak.")
        self.lbl_pos.config(text=f"Awal: {start_str}  →  {attack_note}")
        self.lbl_steps.config(text=f"Total langkah: {len(path) - 1}")

    # == Animasi (aman di main thread dengan after) ===
    def _animate(self):
        self._cancel_animation()
        path, closed = self._compute_tour()
        if path is None:
            return

        self.path = path
        self.animating = True
        self._draw_board()
        self.lbl_status.config(text="Animasi berjalan...")
        self._animate_step(0, closed)

    def _animate_step(self, step, closed):
        if not self.animating:
            return

        line_color = CLOSED_LINE if closed else OPEN_LINE
        total = self.board_size * self.board_size
        xc, yc = self.path[step]

        if step == 0:
            self._color_cell(yc, xc, CELL_START)
            self._draw_number(yc, xc, 1)
            self._draw_start_dot(yc, xc, line_color)
        else:
            prev_xc, prev_yc = self.path[step - 1]
            cx1, cy1 = self._cell_center(prev_yc, prev_xc)
            cx2, cy2 = self._cell_center(yc, xc)
            is_last = (step == len(self.path) - 1)
            self.canvas.create_line(
                cx1, cy1, cx2, cy2,
                fill=line_color,
                width=2.2 if is_last else 1.8,
                arrow=tk.LAST if is_last else tk.NONE,
                arrowshape=(10, 12, 4),
                tags="route",
            )
            self._draw_number(yc, xc, step + 1)

        self._draw_knight(yc, xc)
        self.lbl_steps.config(text=f"Langkah: {step + 1} / {total}")

        if step + 1 < len(self.path):
            self.anim_job = self.root.after(
                ANIM_MS, lambda: self._animate_step(step + 1, closed)
            )
        else:
            self.anim_job = None
            self.animating = False
            self._render_full_path(self.path, closed)

    # == Reset ========================================
    def _reset(self):
        self._cancel_animation()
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

    app = KnightsTourApp(root)
    root.update_idletasks()
    w = root.winfo_reqwidth()
    h = root.winfo_reqheight()
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    x = max(0, (sw - w) // 2)
    y = max(0, (sh - h) // 2 - 20)
    root.geometry(f"{w}x{h}+{x}+{y}")

    root.mainloop()
