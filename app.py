import re
import pdfplumber
import streamlit as st
import pandas as pd
import numpy as np
from scipy.optimize import linprog
from modules.database import DatabaseKurikulum
from modules.visualizer import VisualisasiAkademik

st.set_page_config(
    page_title="Strategi SKS & Analisis Akademik Mahasiswa Teknik Geofisika ITERA",
    page_icon="🎓",
    layout="wide"
)

BOBOT_NILAI = {
    "A": 4.0,
    "AB": 3.5,
    "B": 3.0,
    "BC": 2.5,
    "C": 2.0,
    "D": 1.0,
    "E": 0.0
}

if "sudah_masuk" not in st.session_state:
    st.session_state.sudah_masuk = False
if "profil" not in st.session_state:
    st.session_state.profil = {"nama": "", "nim": ""}
if "daftar_nilai" not in st.session_state:
    st.session_state.daftar_nilai = []
if "daftar_simulasi_krs" not in st.session_state:
    st.session_state.daftar_simulasi_krs = []

db = DatabaseKurikulum()
df_kurikulum = db.ambil_semua_matkul()
vis = VisualisasiAkademik()


def baca_pdf_khs_itera(file_pdf):
    """Mengekstrak Semester, Mata Kuliah, SKS, dan Nilai dari PDF KHS SIAKAD ITERA."""
    hasil_matkul = []
    semester_terdeteksi = 1

    with pdfplumber.open(file_pdf) as pdf:
        for page in pdf.pages:
            teks = page.extract_text() or ""
            match_sem = re.search(r"Semester\s*[:|]?\s*(\d+)", teks, re.IGNORECASE)
            if match_sem:
                semester_terdeteksi = int(match_sem.group(1))

            tables = page.extract_tables()
            for table in tables:
                for row in table:
                    if not row:
                        continue
                    sel = [str(c).replace("\n", " ").strip() if c else "" for c in row]
                    if len(sel) >= 5:
                        kode_mk = sel[1]
                        nama_mk = sel[2]
                        sks_str = sel[3]
                        nilai_str = sel[4].upper()

                        if (
                            re.match(r"^[A-Z]{2}\d{2}-\d+", kode_mk)
                            and sks_str.isdigit()
                            and nilai_str in BOBOT_NILAI
                        ):
                            sks_val = int(sks_str)
                            hasil_matkul.append({
                                "Semester": semester_terdeteksi,
                                "Mata Kuliah": nama_mk,
                                "SKS": sks_val,
                                "Nilai": nilai_str,
                                "Bobot": BOBOT_NILAI[nilai_str],
                                "Mutu": sks_val * BOBOT_NILAI[nilai_str]
                            })
    return hasil_matkul


def baca_pdf_krs_itera(file_pdf):
    """Mengekstrak Mata Kuliah dan SKS dari PDF KRS SIAKAD ITERA (tanpa kolom nilai)."""
    hasil_krs = []

    with pdfplumber.open(file_pdf) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            for table in tables:
                for row in table:
                    if not row:
                        continue
                    sel = [str(c).replace("\n", " ").strip() if c else "" for c in row]
                    kode_mk = ""
                    nama_mk = ""
                    sks_val = None

                    for idx, isi in enumerate(sel):
                        if re.match(r"^[A-Z]{2}\d{2}-\d+", isi):
                            kode_mk = isi
                            if idx + 1 < len(sel) and sel[idx + 1]:
                                nama_mk = sel[idx + 1]
                            for s_kandidat in sel[idx + 2:]:
                                if s_kandidat.isdigit() and 1 <= int(s_kandidat) <= 6:
                                    sks_val = int(s_kandidat)
                                    break
                            break

                    if kode_mk and nama_mk and sks_val is not None:
                        hasil_krs.append({
                            "Mata Kuliah": nama_mk,
                            "SKS": sks_val,
                            "Target Nilai": "A"
                        })
    return hasil_krs


def selesaikan_lp(c_obj, poin_dibutuhkan, sks_rencana, bounds_custom=None):
    A_ub = [[-4.0, -3.5, -3.0, -2.5, -2.0]]
    b_ub = [-poin_dibutuhkan]
    A_eq = [[1, 1, 1, 1, 1]]
    b_eq = [sks_rencana]

    bounds = [(0, sks_rencana) for _ in range(5)] if bounds_custom is None else bounds_custom

    res = linprog(c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")
    if not res.success:
        return None

    hasil = [int(round(val)) for val in res.x]
    selisih = sks_rencana - sum(hasil)
    if selisih != 0:
        idx_max = hasil.index(max(hasil))
        hasil[idx_max] = max(0, hasil[idx_max] + selisih)

    bobot_list = [4.0, 3.5, 3.0, 2.5, 2.0]
    def hitung_poin(arr):
        return sum(arr[i] * bobot_list[i] for i in range(5))

    while hitung_poin(hasil) + 1e-6 < poin_dibutuhkan:
        naik_berhasil = False
        for i in range(4, 0, -1):
            if hasil[i] > 0 and hasil[i - 1] < bounds[i - 1][1]:
                hasil[i] -= 1
                hasil[i - 1] += 1
                naik_berhasil = True
                break
        if not naik_berhasil:
            return None

    return {
        "A": hasil[0],
        "AB": hasil[1],
        "B": hasil[2],
        "BC": hasil[3],
        "C": hasil[4],
    }


def hitung_5_strategi_sks(sks_sekarang, poin_sekarang, sks_rencana, target_ipk):
    if sks_rencana <= 0:
        return {"status": "lulus"}

    total_sks_target = sks_sekarang + sks_rencana
    poin_dibutuhkan = (target_ipk * total_sks_target) - poin_sekarang

    if poin_dibutuhkan > sks_rencana * 4.0 + 1e-6:
        max_ipk = (poin_sekarang + (sks_rencana * 4.0)) / total_sks_target
        df_maksimal = pd.DataFrame([{
            "Strategi": "Strategi Maksimal",
            "Keterangan": "Performa Terbaik (100% Nilai A)",
            "Nilai A (4.0)": f"{sks_rencana} SKS",
            "Nilai AB (3.5)": "0 SKS",
            "Nilai B (3.0)": "0 SKS",
            "Nilai BC (2.5)": "0 SKS",
            "Nilai C (2.0)": "0 SKS",
            "Proyeksi IPK": f"{max_ipk:.2f}"
        }])
        return {
            "status": "tidak_tercapai",
            "max_ipk": max_ipk,
            "tabel": df_maksimal
        }

    kandidat = []

    s1 = selesaikan_lp([10, 6, 3, 2, 1], poin_dibutuhkan, sks_rencana)
    if s1:
        kandidat.append(("Paling Ringan / Minim Nilai Tinggi", s1))

    s2 = selesaikan_lp([8, 1, 2, 6, 10], poin_dibutuhkan, sks_rencana)
    if s2:
        kandidat.append(("Dominan Nilai AB & B", s2))

    s3 = selesaikan_lp([4, 2, 1, 50, 100], poin_dibutuhkan, sks_rencana)
    if s3:
        kandidat.append(("Fokus A, AB, dan B", s3))

    if s1:
        for tambahan_a in [2, 4, 6, 8, 10, 12]:
            target_min_a = min(sks_rencana, s1["A"] + tambahan_a)
            bounds_naik = [(target_min_a, sks_rencana)] + [(0, sks_rencana)] * 4
            s_naik = selesaikan_lp([9, 5, 2, 1, 1], poin_dibutuhkan, sks_rencana, bounds_custom=bounds_naik)
            if s_naik:
                kandidat.append((f"Buffer IPK Aman (+{tambahan_a} SKS A)", s_naik))

    if s1 and s1["A"] >= 2:
        for kurangi_a in [2, 4, 6]:
            if s1["A"] >= kurangi_a:
                batas_a = s1["A"] - kurangi_a
                bounds_turun = [(0, batas_a)] + [(0, sks_rencana)] * 4
                s_turun = selesaikan_lp([9, 1, 2, 5, 9], poin_dibutuhkan, sks_rencana, bounds_custom=bounds_turun)
                if s_turun:
                    kandidat.append((f"Alternatif Dominan AB (Maks {batas_a} SKS A)", s_turun))

    hasil_unik = []
    sudah_ada = set()
    for ket_opsi, komposisi in kandidat:
        kunci = (komposisi["A"], komposisi["AB"], komposisi["B"], komposisi["BC"], komposisi["C"])
        if kunci not in sudah_ada:
            sudah_ada.add(kunci)
            poin_akhir = poin_sekarang + (komposisi["A"] * 4.0) + (komposisi["AB"] * 3.5) + (komposisi["B"] * 3.0) + (komposisi["BC"] * 2.5) + (komposisi["C"] * 2.0)
            estimasi_ipk = poin_akhir / total_sks_target
            hasil_unik.append({
                "Strategi": f"Kemungkinan {len(hasil_unik) + 1}",
                "Keterangan": ket_opsi,
                "Nilai A (4.0)": f"{komposisi['A']} SKS",
                "Nilai AB (3.5)": f"{komposisi['AB']} SKS",
                "Nilai B (3.0)": f"{komposisi['B']} SKS",
                "Nilai BC (2.5)": f"{komposisi['BC']} SKS",
                "Nilai C (2.0)": f"{komposisi['C']} SKS",
                "Proyeksi IPK": f"{estimasi_ipk:.2f}"
            })
        if len(hasil_unik) == 5:
            break

    return {
        "status": "optimal",
        "tabel": pd.DataFrame(hasil_unik)
    }


if not st.session_state.sudah_masuk:
    st.markdown("<br>", unsafe_allow_html=True)
    col_kiri, col_tengah, col_kanan = st.columns([1, 1.8, 1])

    with col_tengah:
        st.title("🎓 Strategi SKS & Analisis Akademik Mahasiswa Teknik Geofisika ITERA")
        st.write("Lengkapi data diri terlebih dahulu sebelum masuk ke dashboard.")

        with st.form("form_masuk"):
            nama_input = st.text_input("Nama Lengkap", placeholder="Contoh: Jihan")
            nim_input = st.text_input("NIM", placeholder="Contoh: 125120134")

            tombol_masuk = st.form_submit_button("Masuk ke Dashboard 🚀", use_container_width=True, type="primary")

            if tombol_masuk:
                if not nama_input.strip() or not nim_input.strip():
                    st.error("Nama dan NIM wajib diisi terlebih dahulu.")
                else:
                    st.session_state.profil = {
                        "nama": nama_input.strip(),
                        "nim": nim_input.strip()
                    }
                    st.session_state.sudah_masuk = True
                    st.rerun()

else:
    profil = st.session_state.profil

    with st.sidebar:
        st.header("🎓 Profil Mahasiswa")
        st.info(f"**{profil['nama']}**\n\nNIM: `{profil['nim']}`\n\nProdi: **Teknik Geofisika ITERA**")

        if st.button("✏️ Ubah Profil", use_container_width=True):
            st.session_state.sudah_masuk = False
            st.rerun()

        st.divider()
        st.subheader("🎯 Target Kelulusan")
        total_sks_lulus = st.number_input("Total SKS Syarat Lulus", min_value=120, max_value=160, value=144)
        target_ipk = st.slider("Target IPK Akhir", min_value=2.50, max_value=4.00, value=3.75, step=0.01)

        st.divider()
        mode_simulasi = st.radio(
            "Mode Simulasi Otomatis:",
            ["Seluruh Sisa SKS Menuju Lulus", "Rencana SKS Semester Depan"]
        )

        sks_semester_depan = 20
        if mode_simulasi == "Rencana SKS Semester Depan":
            sks_semester_depan = st.number_input("Rencana Ambil SKS Semester Depan", min_value=1, max_value=24, value=20)

        st.divider()
        if st.button("🗑️ Reset Semua Data Nilai", use_container_width=True):
            st.session_state.daftar_nilai = []
            st.rerun()

    st.title("📊 Strategi SKS & Analisis Akademik Mahasiswa Teknik Geofisika ITERA")

    df_nilai = pd.DataFrame(st.session_state.daftar_nilai)

    if not df_nilai.empty:
        sks_ditempuh = int(df_nilai["SKS"].sum())
        poin_total = float((df_nilai["SKS"] * df_nilai["Bobot"]).sum())
        ipk_sekarang = poin_total / sks_ditempuh if sks_ditempuh > 0 else 0.0
    else:
        sks_ditempuh = 0
        poin_total = 0.0
        ipk_sekarang = 0.0

    sisa_sks = max(0, total_sks_lulus - sks_ditempuh)
    selisih_target = ipk_sekarang - target_ipk

    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric(
            label="IPK Saat Ini",
            value=f"{ipk_sekarang:.2f}",
            delta=f"{selisih_target:+.2f} dari Target ({target_ipk:.2f})" if sks_ditempuh > 0 else f"Target: {target_ipk:.2f}"
        )
    with m2:
        st.metric(label="Total SKS Ditempuh", value=f"{sks_ditempuh} SKS", delta=f"Syarat Lulus: {total_sks_lulus} SKS", delta_color="off")
    with m3:
        st.metric(label="Sisa SKS Menuju Lulus", value=f"{sisa_sks} SKS")

    st.divider()
    st.subheader("➕ Input Nilai Mata Kuliah (Sudah Ditempuh)")

    tab_file, tab_manual = st.tabs(["📂 Import File KHS (PDF SIAKAD / CSV)", "✍️ Input Manual Satu per Satu"])

    with tab_file:
        st.caption("Langsung upload file **PDF KHS** yang di-download dari SIAKAD ITERA (bisa pilih lebih dari 1 file semester sekaligus), atau gunakan format **CSV**.")

        col_up, col_dl = st.columns([2.2, 1])
        with col_up:
            uploaded_files = st.file_uploader(
                "Upload File KHS (.pdf) atau Daftar Nilai (.csv)",
                type=["pdf", "csv"],
                accept_multiple_files=True,
                key="uploader_khs"
            )
        with col_dl:
            st.markdown("<br>", unsafe_allow_html=True)
            template_csv = (
                "Semester,Mata Kuliah,SKS,Nilai\n"
                "1,Fisika Dasar 1,4,A\n"
                "1,Matematika Dasar 1,4,AB\n"
                "1,Kimia Dasar 1,3,B\n"
            )
            st.download_button(
                label="📥 Download Template CSV",
                data=template_csv,
                file_name="template_transkrip_itera.csv",
                mime="text/csv",
                use_container_width=True
            )

        if uploaded_files:
            semua_data_import = []
            for f in uploaded_files:
                if f.name.lower().endswith(".pdf"):
                    try:
                        data_pdf = baca_pdf_khs_itera(f)
                        if data_pdf:
                            semua_data_import.extend(data_pdf)
                        else:
                            st.warning(f"Tidak menemukan tabel nilai standar KHS ITERA di `{f.name}`.")
                    except Exception as e:
                        st.error(f"Gagal membaca PDF `{f.name}`: {e}")

                elif f.name.lower().endswith(".csv"):
                    try:
                        df_upload = pd.read_csv(f)
                        df_upload.columns = [c.strip().lower() for c in df_upload.columns]
                        kolom_map = {}
                        for c in df_upload.columns:
                            if "sem" in c:
                                kolom_map[c] = "Semester"
                            elif "mata" in c or "mk" in c or "nama" in c:
                                kolom_map[c] = "Mata Kuliah"
                            elif "sks" in c:
                                kolom_map[c] = "SKS"
                            elif "nilai" in c or "huruf" in c:
                                kolom_map[c] = "Nilai"

                        df_upload = df_upload.rename(columns=kolom_map)
                        if {"Semester", "Mata Kuliah", "SKS", "Nilai"}.issubset(set(df_upload.columns)):
                            df_upload["Nilai"] = df_upload["Nilai"].astype(str).str.strip().str.upper()
                            df_upload["SKS"] = pd.to_numeric(df_upload["SKS"], errors="coerce")
                            df_upload["Semester"] = pd.to_numeric(df_upload["Semester"], errors="coerce").fillna(1).astype(int)

                            for _, r in df_upload.iterrows():
                                if pd.notna(r["SKS"]) and r["Nilai"] in BOBOT_NILAI:
                                    sks_val = int(r["SKS"])
                                    nil_val = r["Nilai"]
                                    semua_data_import.append({
                                        "Semester": int(r["Semester"]),
                                        "Mata Kuliah": str(r["Mata Kuliah"]).strip(),
                                        "SKS": sks_val,
                                        "Nilai": nil_val,
                                        "Bobot": BOBOT_NILAI[nil_val],
                                        "Mutu": sks_val * BOBOT_NILAI[nil_val]
                                    })
                        else:
                            st.error(f"Format kolom CSV `{f.name}` tidak sesuai.")
                    except Exception as e:
                        st.error(f"Gagal membaca CSV `{f.name}`: {e}")

            if semua_data_import:
                st.success(f"Berhasil membaca **{len(semua_data_import)} mata kuliah** dari {len(uploaded_files)} file!")
                col_b1, col_b2 = st.columns(2)
                with col_b1:
                    if st.button("🔄 Ganti Semua Data dengan File Ini", type="primary", use_container_width=True):
                        st.session_state.daftar_nilai = semua_data_import
                        st.rerun()
                with col_b2:
                    if st.button("➕ Tambahkan ke Data yang Sudah Ada", use_container_width=True):
                        st.session_state.daftar_nilai.extend(semua_data_import)
                        st.rerun()

    with tab_manual:
        col1, col2, col3, col4, col5, col6 = st.columns([0.9, 1.7, 2.7, 0.8, 1.0, 1.1])

        with col1:
            sem_pilih = st.selectbox("Semester", options=list(range(1, 9)), key="sem_tg")

        with col2:
            jenis_mk = st.selectbox(
                "Jenis Mata Kuliah",
                options=["Mata Kuliah Wajib", "Mata Kuliah Pilihan", "Custom Mata Kuliah"],
                key="jenis_mk_tg"
            )

        with col3:
            if jenis_mk == "Mata Kuliah Wajib":
                df_filter = df_kurikulum[df_kurikulum["kategori"] == "Wajib"].reset_index(drop=True)
                opsi_mk = [f"{row['kode']} - {row['nama']}" for _, row in df_filter.iterrows()]
                mk_terpilih = st.selectbox("Pilih Mata Kuliah Wajib", options=opsi_mk, key="mk_wajib")
                idx_mk = opsi_mk.index(mk_terpilih)
                sks_default = int(df_filter.iloc[idx_mk]["sks"])
                nama_mk_bersih = df_filter.iloc[idx_mk]["nama"]
                idx_key = f"wajib_{idx_mk}"

            elif jenis_mk == "Mata Kuliah Pilihan":
                df_filter = df_kurikulum[df_kurikulum["kategori"] != "Wajib"].reset_index(drop=True)
                opsi_mk = [f"{row['kode']} - {row['nama']} ({row['kategori']})" for _, row in df_filter.iterrows()]
                mk_terpilih = st.selectbox("Pilih Mata Kuliah Pilihan", options=opsi_mk, key="mk_pilihan")
                idx_mk = opsi_mk.index(mk_terpilih)
                sks_default = int(df_filter.iloc[idx_mk]["sks"])
                nama_mk_bersih = df_filter.iloc[idx_mk]["nama"]
                idx_key = f"pilihan_{idx_mk}"

            else:
                nama_mk_custom = st.text_input("Nama Mata Kuliah Custom", placeholder="Ketik nama mata kuliah...", key="mk_custom")
                sks_default = 3
                idx_key = "custom"

        with col4:
            sks_input = st.number_input("SKS", min_value=1, max_value=6, value=sks_default, key=f"sks_tg_{idx_key}")

        with col5:
            nilai_huruf = st.selectbox("Nilai", options=list(BOBOT_NILAI.keys()), key="nilai_tg")

        with col6:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Tambah MK", use_container_width=True, type="primary"):
                if jenis_mk == "Custom Mata Kuliah":
                    if not nama_mk_custom.strip():
                        st.warning("Nama mata kuliah custom tidak boleh kosong.")
                    else:
                        st.session_state.daftar_nilai.append({
                            "Semester": sem_pilih,
                            "Mata Kuliah": nama_mk_custom.strip(),
                            "SKS": sks_input,
                            "Nilai": nilai_huruf,
                            "Bobot": BOBOT_NILAI[nilai_huruf],
                            "Mutu": sks_input * BOBOT_NILAI[nilai_huruf]
                        })
                        st.rerun()
                else:
                    st.session_state.daftar_nilai.append({
                        "Semester": sem_pilih,
                        "Mata Kuliah": nama_mk_bersih,
                        "SKS": sks_input,
                        "Nilai": nilai_huruf,
                        "Bobot": BOBOT_NILAI[nilai_huruf],
                        "Mutu": sks_input * BOBOT_NILAI[nilai_huruf]
                    })
                    st.rerun()

    st.divider()
    st.subheader("🎯 Strategi & Simulasi Target SKS")

    sks_target_hitung = sisa_sks if mode_simulasi == "Seluruh Sisa SKS Menuju Lulus" else min(sks_semester_depan, sisa_sks)

    if sks_target_hitung <= 0:
        st.success("🎉 Selamat! Total SKS kelulusan sudah terpenuhi.")
    else:
        tab_auto, tab_custom = st.tabs([
            "🤖 Rekomendasi Otomatis (5 Kemungkinan)",
            "🎛️ Simulasi Mandiri (Upload PDF KRS / Tambah Matkul Rencana)"
        ])

        with tab_auto:
            hasil_opt = hitung_5_strategi_sks(sks_ditempuh, poin_total, sks_target_hitung, target_ipk)
            if hasil_opt["status"] == "tidak_tercapai":
                st.warning(
                    f"⚠️ Target IPK **{target_ipk:.2f}** melampaui batas maksimal yang dapat diraih pada **{sks_target_hitung} SKS** ini. "
                    f"Berikut adalah **strategi performa maksimal** yang paling mendekati target (IPK maksimal: **{hasil_opt['max_ipk']:.2f}**):"
                )
                st.dataframe(hasil_opt["tabel"], use_container_width=True, hide_index=True)
            else:
                st.info(f"Tabel opsi kombinasi nilai untuk mencapai target IPK **{target_ipk:.2f}** pada **{sks_target_hitung} SKS** berikutnya:")
                st.dataframe(hasil_opt["tabel"], use_container_width=True, hide_index=True)

        with tab_custom:
            st.caption("Upload file **PDF KRS** semester depan (yang belum ada nilainya) atau tambahkan rencana mata kuliah satu per satu, lalu ubah target nilainya langsung di tabel.")

            col_krs1, col_krs2 = st.columns([2.2, 1])
            with col_krs1:
                file_krs = st.file_uploader("Upload PDF KRS SIAKAD (.pdf)", type=["pdf"], key="uploader_krs_sim")
            with col_krs2:
                st.markdown("<br>", unsafe_allow_html=True)
                if file_krs is not None:
                    if st.button("📥 Muat Mata Kuliah dari KRS", type="primary", use_container_width=True):
                        data_krs = baca_pdf_krs_itera(file_krs)
                        if data_krs:
                            st.session_state.daftar_simulasi_krs = data_krs
                            st.rerun()
                        else:
                            st.warning("Tidak menemukan tabel mata kuliah di PDF KRS tersebut.")

            with st.expander("➕ Tambah Mata Kuliah Rencana Secara Manual (Misal: 3 SKS Nilai A, 2 SKS Nilai B)"):
                sc1, sc2, sc3, sc4 = st.columns([2.5, 1, 1, 1])
                with sc1:
                    sim_nama_mk = st.text_input("Nama Mata Kuliah Rencana", placeholder="Contoh: Seismologi Eksplorasi", key="sim_nama_mk")
                with sc2:
                    sim_sks_mk = st.number_input("Jumlah SKS", min_value=1, max_value=6, value=3, key="sim_sks_mk")
                with sc3:
                    sim_nilai_mk = st.selectbox("Target Nilai", options=list(BOBOT_NILAI.keys()), key="sim_nilai_mk")
                with sc4:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("Tambah ke Simulasi", use_container_width=True):
                        nama_final = sim_nama_mk.strip() if sim_nama_mk.strip() else f"Mata Kuliah Rencana ({sim_sks_mk} SKS)"
                        st.session_state.daftar_simulasi_krs.append({
                            "Mata Kuliah": nama_final,
                            "SKS": sim_sks_mk,
                            "Target Nilai": sim_nilai_mk
                        })
                        st.rerun()

            if st.session_state.daftar_simulasi_krs:
                st.write("✏️ **Klik kolom `Target Nilai` di tabel bawah ini untuk mengubah simulasi nilai tiap mata kuliah:**")
                df_sim_awal = pd.DataFrame(st.session_state.daftar_simulasi_krs)

                df_sim_edit = st.data_editor(
                    df_sim_awal,
                    num_rows="dynamic",
                    use_container_width=True,
                    column_config={
                        "Mata Kuliah": st.column_config.TextColumn("Mata Kuliah Rencana", required=True),
                        "SKS": st.column_config.NumberColumn("SKS", min_value=1, max_value=6, step=1, required=True),
                        "Target Nilai": st.column_config.SelectboxColumn(
                            "Target Nilai",
                            options=list(BOBOT_NILAI.keys()),
                            required=True
                        )
                    },
                    key="editor_simulasi_krs"
                )

                df_sim_valid = df_sim_edit.dropna(subset=["SKS", "Target Nilai"]).copy()
                df_sim_valid["SKS"] = df_sim_valid["SKS"].astype(int)
                df_sim_valid["Bobot"] = df_sim_valid["Target Nilai"].map(BOBOT_NILAI).fillna(0.0)
                df_sim_valid["Mutu"] = df_sim_valid["SKS"] * df_sim_valid["Bobot"]

                total_sks_sim = int(df_sim_valid["SKS"].sum())
                poin_sim_baru = float(df_sim_valid["Mutu"].sum())
                ips_sim = poin_sim_baru / total_sks_sim if total_sks_sim > 0 else 0.0
                total_sks_akhir_sim = sks_ditempuh + total_sks_sim
                proyeksi_ipk_sim = (poin_total + poin_sim_baru) / total_sks_akhir_sim if total_sks_akhir_sim > 0 else 0.0

                st.markdown("<br>", unsafe_allow_html=True)
                hs1, hs2, hs3 = st.columns(3)
                with hs1:
                    st.metric(label="Total SKS Rencana KRS", value=f"{total_sks_sim} SKS")
                with hs2:
                    st.metric(label="Proyeksi IPS Semester Depan", value=f"{ips_sim:.2f}")
                with hs3:
                    selisih_sim = proyeksi_ipk_sim - target_ipk
                    st.metric(
                        label="Proyeksi IPK Akhir",
                        value=f"{proyeksi_ipk_sim:.2f}",
                        delta=f"{selisih_sim:+.2f} dari Target ({target_ipk:.2f})"
                    )

                if proyeksi_ipk_sim + 1e-6 >= target_ipk:
                    st.success(f"🎉 **Target Tercapai!** Dengan kombinasi nilai KRS ini, IPK akhirmu mencapai **{proyeksi_ipk_sim:.2f}** (memenuhi target **{target_ipk:.2f}**).")
                else:
                    st.warning(f"⚠️ Dengan kombinasi nilai KRS ini, IPK akhirmu baru mencapai **{proyeksi_ipk_sim:.2f}** (masih kurang **{target_ipk - proyeksi_ipk_sim:.2f}** dari target **{target_ipk:.2f}**).")

                if st.button("🗑️ Kosongkan Tabel Simulasi KRS", use_container_width=False):
                    st.session_state.daftar_simulasi_krs = []
                    st.rerun()
            else:
                st.info("Belum ada daftar mata kuliah rencana. Silakan **upload PDF KRS** atau klik **Tambah Mata Kuliah Rencana Secara Manual** di atas.")

    st.divider()
    st.subheader("📈 Grafik Analisis Performa & Distribusi Nilai")

    g1, g2 = st.columns(2)
    with g1:
        if not df_nilai.empty:
            df_ips = (
                df_nilai.groupby("Semester")
                .apply(lambda x: x["Mutu"].sum() / x["SKS"].sum())
                .reset_index(name="IPS")
                .sort_values("Semester")
            )
        else:
            df_ips = pd.DataFrame()
        st.pyplot(vis.plot_tren_ips(df_ips))

    with g2:
        st.pyplot(vis.plot_distribusi_nilai(df_nilai))

    st.divider()
    st.subheader("📋 Daftar Mata Kuliah yang Sudah Diinput")

    if not df_nilai.empty:
        df_tampil = df_nilai[["Semester", "Mata Kuliah", "SKS", "Nilai", "Mutu"]].sort_values("Semester").reset_index(drop=True)
        st.dataframe(df_tampil, use_container_width=True)

        opsi_hapus = [f"Sem {row['Semester']} - {row['Mata Kuliah']} ({row['Nilai']})" for _, row in df_nilai.iterrows()]
        col_h1, col_h2 = st.columns([3, 1])
        with col_h1:
            mk_dihapus = st.selectbox("Pilih mata kuliah jika ingin menghapus salah satu:", options=opsi_hapus)
        with col_h2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🗑️ Hapus MK Terpilih", use_container_width=True):
                idx_hapus = opsi_hapus.index(mk_dihapus)
                st.session_state.daftar_nilai.pop(idx_hapus)
                st.rerun()
    else:
        st.caption("Belum ada mata kuliah yang ditambahkan. Silakan input nilai di atas.")
