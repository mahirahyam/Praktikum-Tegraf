# Praktikum 2 – The Knight's Tour

Program penyelesaian masalah **The Knight's Tour** menggunakan algoritma **Warnsdorff's Rule** (dilengkapi *tie-breaking*, *Warnsdorff-guided backtracking*, dan rotasi siklus Hamilton) dengan antarmuka grafis interaktif berbasis `tkinter`.

---

## Deskripsi Masalah

Jika sebuah bidak kuda diletakkan pada **sebarang kotak** di papan catur berukuran $N \times N$ (dapat diubah dari `5×5` hingga maksimal `8×8`), bidak kuda harus mengunjungi **seluruh kotak tepat satu kali** dengan pola gerakan huruf **L** ($\pm 2, \pm 1$ atau $\pm 1, \pm 2$).

Dalam teori graf, papan catur direpresentasikan sebagai graf $G = (V, E)$ dengan setiap kotak adalah simpul (*vertex*) dan setiap langkah sah kuda adalah sisi (*edge*):

1. **Open Tour** (*Hamiltonian Path*): perjalanan kuda mengunjungi seluruh $N^2$ kotak dan dapat berakhir di **sebarang kotak**.
2. **Closed Tour** (*Hamiltonian Cycle*): perjalanan kuda mengunjungi seluruh $N^2$ kotak dan berakhir pada ***attacking square*** (kotak yang dapat langsung menyerang kotak awal kembali dalam 1 langkah kuda).

---

## Penjelasan Kode

### **1. Konstanta Konfigurasi & Gerakan Kuda**

Bagian ini mendefinisikan batas ukuran papan (`5×5` sampai `8×8`), ukuran tampilan canvas, kecepatan animasi, palet warna GUI, serta 8 arah perpindahan kuda.

```python
MIN_BOARD_SIZE = 5
MAX_BOARD_SIZE = 8
DEFAULT_SIZE   = 8
BOARD_PIXEL    = 480     # lebar & tinggi area kotak papan (tetap stabil saat ukuran berubah)
PADDING        = 28      # padding kiri/atas papan
ANIM_MS        = 60      # milidetik antar langkah animasi

# 8 kemungkinan gerakan kuda (dx, dy)
BASE_MOVES = [
    (2, 1), (1, 2), (-1, 2), (-2, 1),
    (-2, -1), (-1, -2), (1, -2), (2, -1),
]
```

* **`MIN_BOARD_SIZE` & `MAX_BOARD_SIZE`**: membatasi ukuran papan dinamis dari `5×5` hingga maksimal `8×8`.
* **`BOARD_PIXEL = 480`**: menjaga ukuran area papan tetap konsisten di layar meskipun jumlah kotak berubah (`cell_size = BOARD_PIXEL // board_size`).
* **`BASE_MOVES`**: daftar 8 vektor perubahan koordinat `(dx, dy)` untuk langkah sah bidak kuda.

---

### **2. Fungsi Helper Validasi, Derajat, & *Attacking Square***

Section ini berisi fungsi pembantu untuk memeriksa keabsahan posisi, menghitung derajat (*degree*) sesuai aturan Warnsdorff, serta mengecek relasi *attacking square*.

```python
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
```

* **`is_valid(...)`**: memastikan kotak `(x, y)` berada di dalam batas papan dan belum pernah dikunjungi (`visited[x][y] == -1`).
* **`get_degree(...)`**: menghitung jumlah tetangga valid yang belum dikunjungi dari `(x, y)` sebagai dasar pemilihan heuristik *Warnsdorff's Rule*.
* **`can_attack(...)`**: mengecek apakah dua kotak saling terhubung oleh 1 langkah kuda — dipakai untuk memverifikasi syarat **Closed Tour**.
* **`edge_distance(...)`**: digunakan sebagai *tie-breaker* saat ada dua kotak berderajat sama, dengan memprioritaskan kotak yang lebih dekat ke tepi papan agar ruang di tengah tetap terbuka.

---

### **3. Validasi Kelayakan Matematis `check_feasibility(...)`**

Sebelum mencari rute, program memverifikasi keberadaan solusi secara matematis berdasarkan sifat **graf bipartit** papan catur dan **Teorema Schwenk**.

```python
def check_feasibility(start_x, start_y, board_size, closed=False):
    if board_size <= 4:
        return (False, "...")

    if closed and board_size % 2 == 1:
        return (False, "...")

    if not closed and board_size % 2 == 1 and (start_x + start_y) % 2 == 1:
        return (False, "...")

    return True, None
```

* **Papan ganjil (`5×5` dan `7×7`) pada Closed Tour**: memiliki jumlah simpul ganjil ($25$ dan $49$). Karena setiap langkah kuda selalu berpindah dari kotak terang ke kotak gelap (graf bipartit), tidak mungkin terbentuk siklus Hamilton ganjil (*Closed Tour*).
* **Papan ganjil (`5×5` dan `7×7`) pada Open Tour**: jumlah kotak terang lebih banyak 1 kotak dibanding kotak gelap ($13$ vs $12$ pada `5×5`, $25$ vs $24$ pada `7×7`), sehingga *Open Tour* hanya dapat dimulai dari kotak warna terang (`(x + y) % 2 == 0`).
* **Papan genap (`6×6` dan `8×8`)**: memiliki solusi **Open Tour** maupun **Closed Tour** dari seluruh kotak.

---

### **4. Algoritma Utama Warnsdorff's Rule `warnsdorff(...)`**

Fungsi ini menerapkan heuristik *greedy* **Warnsdorff's Rule**: pada setiap langkah, kuda selalu berpindah ke kotak tetangga yang memiliki jumlah langkah lanjutan (*degree*) paling sedikit.

```python
def warnsdorff(start_x, start_y, board_size, closed=False, move_order=None, use_edge_tiebreak=False):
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
```

* **`visited`**: matriks 2D berukuran `board_size × board_size` untuk menandai nomor urutan kunjungan setiap kotak.
* **`neighbors.sort()`**: mengurutkan kandidat langkah berdasarkan tuple `(priority, deg, tie)` sehingga kandidat dengan derajat terkecil selalu dipilih lebih dulu.
* **Khusus `closed=True`**: pada langkah terakhir (`step == total - 1`), kotak yang merupakan *attacking square* dari titik awal diberi prioritas tertinggi (`-100`), lalu divalidasi ulang di akhir dengan `can_attack(...)`.

---

### **5. *Backtracking* Terarah `warnsdorff_backtrack(...)` dan Pencarian `find_tour(...)`**

Karena Warnsdorff murni bersifat *greedy* dan pada beberapa titik awal dapat menemui jalan buntu (terutama untuk *Closed Tour*), fungsi `find_tour(...)` menggabungkan tiga strategi agar solusi **100% ditemukan dari sebarang kotak yang valid**:

```python
def find_tour(start_x, start_y, board_size=DEFAULT_SIZE, closed=False):
    ok, _ = check_feasibility(start_x, start_y, board_size, closed)
    if not ok:
        return None

    orders = _move_rotations()

    if not closed:
        # Coba Warnsdorff dengan rotasi urutan gerak + tie-breaker tepi,
        # diprioritaskan yang berakhir di kotak non-attacking;
        # jika belum ketemu, gunakan warnsdorff_backtrack(...)
        ...

    # Closed tour:
    # 1. Coba Warnsdorff langsung dari (start_x, start_y)
    # 2. Jika gagal, cari siklus Hamilton dari titik lain lalu putar (rotasi siklus):
    #    idx = cycle.index((start_x, start_y))
    #    return cycle[idx:] + cycle[:idx]
    # 3. Cadangan warnsdorff_backtrack(...)
```

* **`_move_rotations()`**: menghasilkan 16 variasi urutan gerak (8 rotasi searah jarum jam dan 8 rotasi berlawanan) sebagai *tie-breaker* cepat.
* **Rotasi Siklus Hamilton (*Closed Tour*)**: karena *Closed Tour* membentuk siklus tertutup yang melewati seluruh $N^2$ kotak, siklus mana pun dapat diputar mulai dari indeks `(start_x, start_y)` sehingga tetap merupakan *Closed Tour* valid yang dimulai tepat di kotak pilihan pengguna dan berakhir di *attacking square*-nya.
* **`warnsdorff_backtrack(...)`**: pencarian DFS *backtracking* yang tetap mengurutkan cabang berdasarkan derajat Warnsdorff dan memangkas cabang buntu (`deg == 0` sebelum langkah terakhir).

---

### **6. Antarmuka Grafis Interaktif `KnightsTourApp`**

Kelas `KnightsTourApp` membangun GUI berbasis `tkinter` dengan tata letak dua kolom (papan catur di kiri, panel kontrol di kanan) agar seluruh kontrol terlihat jelas di layar laptop.

Fitur utama pada GUI:
* **Pilihan Ukuran Papan (`_set_board_size`)**: tombol `5×5`, `6×6`, `7×7`, dan `8×8` yang otomatis menyesuaikan ukuran sel dan label koordinat catur (`a–h`, `1–8`).
* **Pemilihan Titik Awal (`_on_click`)**: klik langsung pada kotak mana pun di papan untuk menentukan posisi awal bidak kuda (`♞`).
* **Mode Tour (`_on_mode_change`)**: pilihan radio button **Open Tour** dan **Closed Tour**.
* **Visualisasi Rute (`_render_full_path`)**:
  * Menampilkan garis rute perjalanan antar pusat kotak secara bersih seperti diagram rute Knight's Tour.
  * Menandai titik awal dengan bulatan (`•`), titik akhir dengan panah (`→`), serta garis putus-putus kembali ke titik awal khusus **Closed Tour**.
  * Checkbox **Tampilkan nomor urutan** untuk menampilkan atau menyembunyikan angka urutan di pojok tiap kotak.
* **Animasi Langkah per Langkah (`_animate` & `_animate_step`)**: menggunakan `self.root.after(ANIM_MS, ...)` pada *main thread* sehingga aman saat dibatalkan atau di-reset.

---

### **7. Blok Eksekusi Utama**

```python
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
```

* **`winfo_reqwidth()` & `winfo_reqheight()`**: menyesuaikan ukuran jendela secara dinamis sesuai ukuran komponen dan menempatkannya tepat di tengah layar.

---

## Cara Menjalankan Program

Program hanya menggunakan library bawaan Python (`tkinter`), sehingga tidak memerlukan instalasi library tambahan.

```bash
python knights_tour.py
```

Langkah penggunaan:
1. Pilih ukuran papan (`5×5`, `6×6`, `7×7`, atau `8×8`) di panel kanan.
2. Pilih mode **Open Tour** atau **Closed Tour**.
3. Klik salah satu kotak di papan untuk memilih posisi awal kuda.
4. Klik **Selesaikan Sekarang** untuk melihat seluruh rute sekaligus, atau **Tampilkan Animasi** untuk melihat pergerakan kuda langkah demi langkah.
5. Centang/hapus centang **Tampilkan nomor urutan** sesuai kebutuhan, dan klik **Reset** untuk mengulang.

---

## Hasil Pengujian

Pengujian otomatis dilakukan pada seluruh kombinasi titik awal untuk setiap ukuran papan (`5×5` hingga `8×8`):

| Ukuran Papan | Total Kotak | Open Tour Berhasil | Closed Tour Berhasil | Keterangan |
| :---: | :---: | :---: | :---: | :--- |
| `5×5` | 25 | 13 / 13 kotak terang | Tidak ada (matematis) | Jumlah kotak ganjil; Open Tour hanya dari kotak terang |
| `6×6` | 36 | 36 / 36 semua kotak | 36 / 36 semua kotak | Semua titik awal valid untuk Open & Closed Tour |
| `7×7` | 49 | 25 / 25 kotak terang | Tidak ada (matematis) | Jumlah kotak ganjil; Open Tour hanya dari kotak terang |
| `8×8` | 64 | 64 / 64 semua kotak | 64 / 64 semua kotak | Semua titik awal valid untuk Open & Closed Tour |

---

## Dokumentasi

<!-- Tambahkan screenshot hasil Open Tour dan Closed Tour di folder praktikum 2, lalu sesuaikan nama filenya di bawah ini -->
- **Open Tour (8×8)**: *(tambahkan gambar screenshot di sini)*
- **Closed Tour (8×8)**: *(tambahkan gambar screenshot di sini)*
