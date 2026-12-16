# ============================================================
# Genetic Height & Ideal Body Calculator
# Tugas Akhir Dasar Pemrograman Python - Semester 1
# ============================================================
import streamlit as st
import pandas as pd
from datetime import date

st.set_page_config(page_title="Genetic Height & Ideal Body Calculator", page_icon="↕️")

# ---------- Tampilan: hitam-putih, card membulat ----------
st.markdown("""
<style>
.kartu {background: transparent; border: 1px solid rgba(128, 128, 128, 0.4);
        border-radius: 16px; padding: 18px; margin-bottom: 12px;}
.badge {display: inline-block; padding: 6px 14px; border-radius: 20px;
        color: #ffffff; font-weight: 600;}
div.stButton > button {border-radius: 10px; background: #111111; color: #ffffff; border: none;}
div.stButton > button:hover {background: #404040; color: #ffffff;}

/* Menu titik tiga: sembunyikan menu yang tidak dipakai, pilihan tema tetap ada */
[data-testid="stMainMenuItem-rerun"],
[data-testid="stMainMenuItem-clearCache"],
[data-testid="stMainMenuItem-print"],
[data-testid="stMainMenuItem-recordScreencast"],
[data-testid="stMainMenuDivider"],
[data-testid="stMainMenuList"] ~ div {
    display: none;}
</style>
""", unsafe_allow_html=True)

# ---------- Session State: penyimpan data selama sesi ----------
if "riwayat" not in st.session_state:
    st.session_state.riwayat = []   # list riwayat skrining
if "hasil" not in st.session_state:
    st.session_state.hasil = {}     # hasil skrining terakhir

# Nama kolom tabel riwayat
KOLOM = ["No", "Nama", "Tanggal Skrining", "Umur", "Jenis Kelamin",
         "Tinggi Badan (cm)", "Berat Badan (kg)", "Potensi Tinggi Genetik (cm)",
         "IMT", "Kategori IMT"]

# ====================== FUNGSI ======================
def hitung_tinggi_genetik(tinggi_ayah, tinggi_ibu, jenis_kelamin):
    """Rumus Mid-Parental Height."""
    if jenis_kelamin == "Laki-laki":
        return (tinggi_ayah + tinggi_ibu + 13) / 2
    else:
        return (tinggi_ayah + tinggi_ibu - 13) / 2


def hitung_imt(berat, tinggi_cm):
    """IMT = berat / (tinggi dalam meter x tinggi dalam meter)."""
    tinggi_m = tinggi_cm / 100
    return berat / (tinggi_m * tinggi_m)


def kategori_imt(imt):
    """Mengembalikan tuple: (kategori, warna, penjelasan) - Standar Asia Pasifik / Kemenkes."""
    if imt < 18.5:
        return ("Kurang berat badan", "#3b82f6", "Berat badan di bawah rentang normal.")
    elif imt < 23:
        return ("Normal", "#16a34a", "Berat badan berada dalam rentang normal.")
    elif imt < 25:
        return ("Kelebihan berat badan", "#d97706", "Berat badan di atas rentang normal (berisiko).")
    else:
        return ("Obesitas", "#dc2626", "IMT masuk kategori obesitas, sebaiknya konsultasi ke tenaga kesehatan.")


def validasi_data(nama, jenis_kelamin, data_angka):
    """Mengecek semua input. Mengembalikan list pesan error (kosong = valid)."""
    daftar_error = []
    if nama.strip() == "":
        daftar_error.append("Nama tidak boleh kosong.")
    if jenis_kelamin == "-- Pilih --":
        daftar_error.append("Jenis kelamin wajib dipilih.")

    # While loop: memeriksa setiap data angka satu per satu.
    # Aman dari infinite loop karena i selalu bertambah 1 sampai habis.
    i = 0
    while i < len(data_angka):
        label, nilai, batas_min, batas_maks = data_angka[i]
        if nilai <= 0:
            daftar_error.append(f"{label} harus lebih dari 0.")
        elif nilai < batas_min or nilai > batas_maks:
            daftar_error.append(f"{label} harus antara {batas_min} dan {batas_maks}.")
        i += 1
    return daftar_error


def tambah_riwayat(hasil):
    """Menambahkan satu baris skrining ke riwayat."""
    baris = [hasil["nama"], date.today().strftime("%d-%m-%Y"), hasil["umur"],
             hasil["jk"], hasil["tinggi"], hasil["berat"],
             hasil["tinggi_genetik"], round(hasil["imt"], 2), hasil["kategori"]]
    st.session_state.riwayat.append(baris)


# ====================== HEADER ======================
st.title("Cek Potensi Tinggi & Berat Badan Idealmu")
st.write("Cari tahu perkiraan tinggi genetik dan status berat badan idealmu dalam hitungan detik!  "
         "Cukup lengkapi data di bawah ini, lalu tekan **Proses Skrining**.")
st.divider()

# ====================== INPUT DATA ======================
st.header("Input Data")
daftar_jk = ["-- Pilih --", "Laki-laki", "Perempuan"]

kol_a, kol_b = st.columns(2)
with kol_a:
    nama = st.text_input("Nama")
    umur = st.number_input("Umur (tahun)", min_value=0, max_value=150, value=0, step=1)
    jk = st.selectbox("Jenis Kelamin", daftar_jk)
    tinggi_ayah = st.number_input("Tinggi Ayah (cm)", min_value=0.0, max_value=300.0, step=0.5)
with kol_b:
    tinggi_ibu = st.number_input("Tinggi Ibu (cm)", min_value=0.0, max_value=300.0, step=0.5)
    tinggi = st.number_input("Tinggi Badan Anda Saat Ini (cm)", min_value=0.0, max_value=300.0, step=0.5)
    berat = st.number_input("Berat Badan Anda Saat Ini (kg)", min_value=0.0, max_value=500.0, step=0.5)

if st.button("Proses Skrining"):
    # Matrix (nested list): [label, nilai, batas minimum, batas maksimum]
    data_angka = [["Umur", umur, 5, 100],
                  ["Tinggi ayah", tinggi_ayah, 120, 230],
                  ["Tinggi ibu", tinggi_ibu, 120, 230],
                  ["Tinggi badan", tinggi, 50, 250],
                  ["Berat badan", berat, 10, 300]]
    daftar_error = validasi_data(nama, jk, data_angka)

    if len(daftar_error) > 0:
        for pesan in daftar_error:
            st.error(pesan)
    else:
        tinggi_genetik = hitung_tinggi_genetik(tinggi_ayah, tinggi_ibu, jk)
        imt = hitung_imt(berat, tinggi)
        kategori = kategori_imt(imt)[0]

        # hasilnya disimpan donkkk agar tetap tampil di bawah
        st.session_state.hasil = {
            "nama": nama.strip(), "umur": umur, "jk": jk,
            "tinggi_ayah": tinggi_ayah, "tinggi_ibu": tinggi_ibu,
            "tinggi": tinggi, "berat": berat,
            "tinggi_genetik": tinggi_genetik, "imt": imt, "kategori": kategori}
        tambah_riwayat(st.session_state.hasil)

        st.success("Skrining berhasil!")
        if umur < 18:
            st.warning("Umur di bawah 18 tahun: klasifikasi IMT ini untuk dewasa, "
                       "hasilnya hanya sebagai gambaran umum.")

# ====================== H44S1LL======================
hasil = st.session_state.hasil
if hasil:
    st.divider()
    st.header(f"Hasil untuk {hasil['nama']}")
    kolom_kiri, kolom_kanan = st.columns(2)

    # ----- Genetic Height -----
    with kolom_kiri:
        st.subheader("Genetic Height")
        tinggi_genetik = hasil["tinggi_genetik"]
        batas_bawah = tinggi_genetik - 8.5
        batas_atas = tinggi_genetik + 8.5

        st.metric("Estimasi Potensi Tinggi (rentang)", f"{batas_bawah:.1f} – {batas_atas:.1f} cm")
        st.write(f"Nilai tengah: **{tinggi_genetik:.1f} cm** (±8,5 cm)")
        st.write(f"Tinggi ayah **{hasil['tinggi_ayah']:.1f} cm**, ibu **{hasil['tinggi_ibu']:.1f} cm**, "
                 f"jenis kelamin **{hasil['jk']}**.")

        # Status: bandingkan tinggi saat ini dengan rentang genetik
        if hasil["tinggi"] < batas_bawah:
            st.info("Tinggi saat ini di bawah rentang genetik.")
        elif hasil["tinggi"] > batas_atas:
            st.info("Tinggi saat ini di atas rentang genetik.")
        else:
            st.success("Tinggi saat ini dalam rentang genetik.")
        st.caption("Hanya estimasi, bukan prediksi pasti. Tinggi badan juga dipengaruhi "
                   "nutrisi, lingkungan, kondisi kesehatan, dan faktor lainnya.")

    # ----- Ideal Body -----
    with kolom_kanan:
        st.subheader("Ideal Body")
        kategori, warna, penjelasan = kategori_imt(hasil["imt"])

        st.metric("Nilai IMT", f"{hasil['imt']:.2f}")
        st.write(f"Tinggi **{hasil['tinggi']:.1f} cm**, berat **{hasil['berat']:.1f} kg**.")
        st.markdown(f'<div class="kartu"><span class="badge" style="background:{warna}">'
                    f'{kategori}</span><p style="margin:12px 0 0 0">{penjelasan}</p></div>',
                    unsafe_allow_html=True)
        st.caption("Klasifikasi umum WHO untuk dewasa, bukan diagnosis medis.")

# ====================== RIWAYAT SKRINING ======================
st.divider()
st.header("Riwayat Skrining")

if len(st.session_state.riwayat) == 0:
    st.info("Belum ada riwayat skrining.")
else:
    # For loop: menambahkan nomor urut pada setiap baris riwayat
    baris_tabel = []
    nomor = 1
    for item in st.session_state.riwayat:
        baris_tabel.append([nomor] + item)
        nomor += 1

    tabel = pd.DataFrame(baris_tabel, columns=KOLOM)
    st.dataframe(tabel, hide_index=True, width="stretch")

    # Hapus riwayat dengan konfirmasi
    yakin = st.checkbox("Saya yakin ingin menghapus seluruh riwayat")
    if st.button("Hapus Seluruh Riwayat"):
        if yakin:
            st.session_state.riwayat = []
            st.session_state.hasil = {}
            st.rerun()
        else:
            st.warning("Centang kotak konfirmasi terlebih dahulu.")