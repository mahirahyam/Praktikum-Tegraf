# Laporan Praktikum Teori Graf

**Kelas C · Kelompok C08**

| Praktikum | Topik | Berkas |
| --- | --- | --- |
| 1 | Longest Increasing Subsequence (LIS) | [Kode Python](Praktikum%201/praktikum01.py) · [Penjelasan kode](Praktikum%201/README.md) |
| 2 | Knight’s Tour | [Kode Python](praktikum%202/knights_tour.py) |

## Praktikum 1 — Longest Increasing Subsequence

### Tujuan dan dasar teori

Praktikum ini bertujuan menentukan panjang subsekuens naik terpanjang dan menampilkan elemen penyusunnya. Elemen boleh dilompati selama urutan indeksnya tetap dan setiap nilai berikutnya lebih besar dari nilai sebelumnya.

Masalah ini dapat dimodelkan sebagai graf berarah tanpa siklus. Setiap indeks menjadi simpul. Sisi dari indeks `j` ke `i` ada jika `j < i` dan `arr[j] < arr[i]`. Karena setiap sisi menuju indeks yang lebih besar, lintasan tidak dapat kembali ke indeks sebelumnya. Panjang LIS sama dengan **jumlah simpul** pada lintasan terpanjang.

### Metode

Fungsi `find_lis(arr)` menggunakan pemrograman dinamis tanpa membangun graf secara eksplisit.

1. Tetapkan `dp[i] = 1` karena setiap elemen dapat membentuk subsekuens sendiri. Nilai awal `parent[i] = -1` menandakan bahwa elemen tersebut belum memiliki pendahulu.
2. Untuk setiap indeks `i`, periksa semua indeks sebelumnya. Jika `arr[j] < arr[i]` dan `dp[j] + 1 > dp[i]`, perbarui `dp[i]` menjadi `dp[j] + 1` dan simpan `j` pada `parent[i]`.
3. Mulai dari indeks dengan nilai `dp` terbesar, telusuri `parent` sampai mencapai `-1`. Balik urutan hasil penelusuran untuk memperoleh LIS.

Dua perulangan bersarang memerlukan waktu **O(n²)**. Larik `dp`, `parent`, dan hasil penelusuran memerlukan ruang tambahan **O(n)**.

### Hasil pengujian dan pembahasan

| Masukan | Panjang LIS | Subsekuens yang dihasilkan |
| --- | ---: | --- |
| `[10, 22, 9, 33, 21, 50, 41, 60, 80]` | 6 | `[10, 22, 33, 50, 60, 80]` |
| `[3, 1, 2, 2, 4]` | 3 | `[1, 2, 4]` |
| `[5, 4, 3]` | 1 | `[5]` |
| `[]` | 0 | `[]` |

Pada masukan pertama, nilai 50 dapat diganti dengan 41 tanpa mengubah panjang LIS. Program memilih 50 karena indeksnya diperiksa lebih dahulu. Saat memproses 60, jalur melalui 41 memberikan panjang yang sama sehingga program mempertahankan pendahulu sebelumnya.

Pada masukan kedua, hanya satu nilai 2 yang dapat dipilih karena syarat kenaikan menggunakan operator `<`. Pada masukan menurun, setiap elemen hanya dapat membentuk subsekuens sepanjang satu. Kasus kosong diuji langsung melalui fungsi `find_lis` karena menu interaktif menghentikan proses jika masukan kosong.

## Praktikum 2 — Knight’s Tour

### Tujuan dan dasar teori

Praktikum ini bertujuan mencari rute kuda yang mengunjungi setiap kotak pada papan 8 × 8 tepat satu kali. Papan dimodelkan sebagai graf dengan 64 simpul. Dua simpul terhubung jika kuda dapat berpindah di antara keduanya dengan bergerak dua kotak pada satu sumbu dan satu kotak pada sumbu lainnya.

- **Open tour** membentuk lintasan Hamilton. Program mengutamakan rute yang titik akhirnya tidak dapat mencapai titik awal dalam satu langkah.
- **Closed tour** membentuk siklus Hamilton karena kuda dapat kembali dari kotak terakhir ke kotak awal dalam satu langkah.

### Metode

1. Program menandai kotak awal sebagai sudah dikunjungi dan mencatatnya dalam `path`.
2. Fungsi `get_degree` menghitung banyaknya langkah lanjutan yang masih tersedia dari setiap calon kotak tujuan.
3. Berdasarkan aturan Warnsdorff, program mendahulukan kotak dengan pilihan lanjutan paling sedikit. Tujuannya agar kotak yang sulit dijangkau tidak tersisa di akhir perjalanan.
4. Jika pencarian gagal, `find_tour` mencoba variasi urutan gerakan dan cara memilih kandidat dengan derajat yang sama.
5. Untuk *closed tour*, program memeriksa apakah kotak terakhir terhubung ke kotak awal. Jika pencarian langsung gagal, program dapat mencari siklus dari kotak lain lalu menggeser urutan siklus agar dimulai dari kotak pilihan pengguna.

### Hasil pengujian dan pembahasan

Fungsi `find_tour` diuji dari seluruh 64 posisi awal untuk setiap mode. Pengujian memeriksa titik awal, batas papan, jumlah kotak unik, keabsahan setiap gerakan, dan hubungan kotak terakhir dengan kotak pertama.

| Mode | Posisi awal yang lulus | Contoh awal | Contoh akhir | Bisa kembali dalam satu langkah? |
| --- | ---: | --- | --- | --- |
| Open tour | 64/64 | `(0, 0)` | `(2, 3)` | Tidak |
| Closed tour | 64/64 | `(0, 0)` | `(2, 1)` | Ya |

Koordinat mengikuti indeks program, dari 0 hingga 7. Pada kedua contoh, kuda menempuh 63 langkah untuk mengunjungi 64 kotak unik. Pada *closed tour*, selisih koordinat akhir dan awal adalah 2 dan 1. Satu langkah tambahan dapat menutup siklus.

Seluruh 128 pengujian berhasil pada papan 8 × 8. Aturan Warnsdorff merupakan heuristik, sehingga hasil ini belum menjamin keberhasilan pada ukuran papan lain.

## Cara menjalankan program

Gunakan Python 3 dari direktori utama repositori. Praktikum 2 juga memerlukan Tkinter dan lingkungan desktop.

**Praktikum 1**

```sh
python "Praktikum 1/praktikum01.py"
```

Pilih `1` untuk data bawaan atau `2` untuk memasukkan bilangan bulat yang dipisahkan spasi, misalnya `3 1 2 2 4`.

**Praktikum 2**

```sh
python "praktikum 2/knights_tour.py"
```

Tentukan kotak awal dan mode tur pada antarmuka untuk melihat rute kuda.

## Kesimpulan

Pada Praktikum 1, pemrograman dinamis menghasilkan LIS sepanjang 6 untuk data bawaan. Pencatatan pendahulu memungkinkan program menampilkan kembali elemen penyusunnya. Pada Praktikum 2, aturan Warnsdorff dengan variasi urutan gerakan dan rotasi siklus menghasilkan tur yang valid dari semua posisi awal yang diuji. Perbedaan kedua masalah terletak pada tujuan pencarian. LIS mencari lintasan terpanjang yang memenuhi urutan indeks dan nilai, sedangkan Knight’s Tour harus mencakup seluruh simpul papan tepat satu kali.
