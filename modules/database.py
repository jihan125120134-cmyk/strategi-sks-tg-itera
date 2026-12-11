import pandas as pd

class DatabaseKurikulum:
    def __init__(self):
        self.data_matkul = [
            # MATA KULIAH WAJIB (SEMESTER 1 - 8)
            {"semester": 1, "kode": "WT25-00001", "nama": "Matematika Dasar", "sks": 3, "kategori": "Wajib"},
            {"semester": 1, "kode": "WT25-00002", "nama": "Biologi Dasar", "sks": 2, "kategori": "Wajib"},
            {"semester": 1, "kode": "WT25-00003", "nama": "Fisika Dasar", "sks": 3, "kategori": "Wajib"},
            {"semester": 1, "kode": "WT25-00004", "nama": "Kimia Dasar", "sks": 2, "kategori": "Wajib"},
            {"semester": 1, "kode": "TG25-11001", "nama": "Pengantar Ilmu Kebumian", "sks": 2, "kategori": "Wajib"},
            {"semester": 1, "kode": "WT25-00005", "nama": "Praktikum Biologi Dasar", "sks": 1, "kategori": "Wajib"},
            {"semester": 1, "kode": "WT25-00006", "nama": "Praktikum Kimia Dasar", "sks": 1, "kategori": "Wajib"},
            {"semester": 1, "kode": "WI25-00001", "nama": "Transformasi Berkelanjutan Sumatra", "sks": 2, "kategori": "Wajib"},
            {"semester": 1, "kode": "WI25-00002", "nama": "Dasar Teknologi Digital", "sks": 2, "kategori": "Wajib"},

            {"semester": 2, "kode": "TG25-12001", "nama": "Fisika Dasar: Termodinamika dan Gelombang", "sks": 3, "kategori": "Wajib"},
            {"semester": 2, "kode": "TG25-12002", "nama": "Fisika Dasar: Listrik dan Magnet", "sks": 3, "kategori": "Wajib"},
            {"semester": 2, "kode": "TG25-12003", "nama": "Fisika Matematika I", "sks": 4, "kategori": "Wajib"},
            {"semester": 2, "kode": "TG25-12004", "nama": "Geologi Fisik", "sks": 2, "kategori": "Wajib"},
            {"semester": 2, "kode": "WI25-00003", "nama": "Bahasa Inggris Interdisipliner", "sks": 2, "kategori": "Wajib"},
            {"semester": 2, "kode": "WU25-00002", "nama": "Pancasila", "sks": 2, "kategori": "Wajib"},
            {"semester": 2, "kode": "WU25-00004", "nama": "Agama", "sks": 2, "kategori": "Wajib"},
            {"semester": 2, "kode": "WI25-00004", "nama": "Pengenalan Komputasi", "sks": 2, "kategori": "Wajib"},

            {"semester": 3, "kode": "TG25-21001", "nama": "Fisika Matematika 2", "sks": 3, "kategori": "Wajib"},
            {"semester": 3, "kode": "TG25-21002", "nama": "Teknik Pemrograman", "sks": 2, "kategori": "Wajib"},
            {"semester": 3, "kode": "TG25-21003", "nama": "Petrofisika", "sks": 3, "kategori": "Wajib"},
            {"semester": 3, "kode": "TG25-21004", "nama": "Instrumentasi Geofisika", "sks": 3, "kategori": "Wajib"},
            {"semester": 3, "kode": "TG25-21005", "nama": "Mineralogi dan Petrologi", "sks": 3, "kategori": "Wajib"},
            {"semester": 3, "kode": "TG25-21006", "nama": "Sedimentologi dan Stratigrafi", "sks": 3, "kategori": "Wajib"},
            {"semester": 3, "kode": "WI25-00005", "nama": "Pola Hidup Sehat dan Kebugaran Fisik", "sks": 2, "kategori": "Wajib"},

            {"semester": 4, "kode": "TG25-22001", "nama": "Gelombang dalam Geofisika", "sks": 3, "kategori": "Wajib"},
            {"semester": 4, "kode": "TG25-22002", "nama": "Teori Medan dan Potensial", "sks": 3, "kategori": "Wajib"},
            {"semester": 4, "kode": "TG25-22003", "nama": "Termodinamika Kerak Bumi dan Fluida", "sks": 2, "kategori": "Wajib"},
            {"semester": 4, "kode": "TG25-22004", "nama": "Geomekanika", "sks": 2, "kategori": "Wajib"},
            {"semester": 4, "kode": "TG25-22005", "nama": "Analisis Data Geofisika", "sks": 3, "kategori": "Wajib"},
            {"semester": 4, "kode": "TG25-22006", "nama": "Geofisika Komputasi", "sks": 3, "kategori": "Wajib"},
            {"semester": 4, "kode": "TG25-22007", "nama": "Geologi Struktur", "sks": 2, "kategori": "Wajib"},
            {"semester": 4, "kode": "TG25-22008", "nama": "Praktikum Geologi Struktur", "sks": 1, "kategori": "Wajib"},

            {"semester": 5, "kode": "WU25-00001", "nama": "Bahasa Indonesia", "sks": 2, "kategori": "Wajib"},
            {"semester": 5, "kode": "WU25-00003", "nama": "Kewarganegaraan", "sks": 2, "kategori": "Wajib"},
            {"semester": 5, "kode": "TG25-31001", "nama": "Geodinamika", "sks": 2, "kategori": "Wajib"},
            {"semester": 5, "kode": "TG25-31002", "nama": "Seismologi", "sks": 3, "kategori": "Wajib"},
            {"semester": 5, "kode": "TG25-31003", "nama": "Metode Seismik", "sks": 3, "kategori": "Wajib"},
            {"semester": 5, "kode": "TG25-31004", "nama": "Metode Geolistrik dan Elektromagnetik", "sks": 3, "kategori": "Wajib"},
            {"semester": 5, "kode": "TG25-31005", "nama": "Metode Gaya Berat dan Magnetik", "sks": 3, "kategori": "Wajib"},
            {"semester": 5, "kode": "WI25-00007", "nama": "Karir, Etika, dan Kewirausahaan", "sks": 2, "kategori": "Wajib"},

            {"semester": 6, "kode": "TG25-30001", "nama": "Metode Penelitian", "sks": 2, "kategori": "Wajib"},
            {"semester": 6, "kode": "TG25-32004", "nama": "Machine Learning dalam Geofisika", "sks": 2, "kategori": "Wajib"},
            {"semester": 6, "kode": "TG25-32001", "nama": "Teknik Survei dan Pemetaan Geofisika", "sks": 3, "kategori": "Wajib"},
            {"semester": 6, "kode": "TG25-32002", "nama": "Inversi Geofisika", "sks": 3, "kategori": "Wajib"},
            {"semester": 6, "kode": "TG25-32003", "nama": "Geostatistika", "sks": 3, "kategori": "Wajib"},

            {"semester": 7, "kode": "WI25-00006", "nama": "Kuliah Kerja Nyata", "sks": 2, "kategori": "Wajib"},
            {"semester": 7, "kode": "TG25-40003", "nama": "Studium Generale", "sks": 2, "kategori": "Wajib"},
            {"semester": 7, "kode": "TG25-40001", "nama": "Kerja Praktik", "sks": 2, "kategori": "Wajib"},
            {"semester": 7, "kode": "TG25-41001", "nama": "Kerja Lapangan", "sks": 4, "kategori": "Wajib"},

            {"semester": 8, "kode": "TG25-40002", "nama": "Tugas Akhir", "sks": 5, "kategori": "Wajib"},

            # MATA KULIAH PILIHAN UMUM
            {"semester": 5, "kode": "TG25-30002", "nama": "Etika Profesi", "sks": 2, "kategori": "Pilihan Umum"},
            {"semester": 5, "kode": "TG25-30011", "nama": "Geofisika Kontemporer", "sks": 2, "kategori": "Pilihan Umum"},
            {"semester": 5, "kode": "TG25-30012", "nama": "Geofisika Ekonomi dan Manajemen", "sks": 2, "kategori": "Pilihan Umum"},
            {"semester": 5, "kode": "TG25-30013", "nama": "Manajemen Teknologi Geofisika", "sks": 2, "kategori": "Pilihan Umum"},
            {"semester": 5, "kode": "TG25-30014", "nama": "Kewirausahaan Geofisika", "sks": 2, "kategori": "Pilihan Umum"},
            {"semester": 5, "kode": "TG25-30015", "nama": "Gelombang Permukaan", "sks": 2, "kategori": "Pilihan Umum"},
            {"semester": 5, "kode": "TG25-30016", "nama": "Vulkanologi", "sks": 3, "kategori": "Pilihan Umum"},
            {"semester": 5, "kode": "TG25-30017", "nama": "Sistem Elektronika dalam Geofisika", "sks": 3, "kategori": "Pilihan Umum"},
            {"semester": 5, "kode": "TG25-30018", "nama": "Coding dan Pemrograman Geofisika", "sks": 3, "kategori": "Pilihan Umum"},
            {"semester": 6, "kode": "TG25-32011", "nama": "Geofisika Lubang Bor", "sks": 3, "kategori": "Pilihan Umum"},
            {"semester": 6, "kode": "TG25-32012", "nama": "Geotomografi", "sks": 3, "kategori": "Pilihan Umum"},
            {"semester": 6, "kode": "TG25-32013", "nama": "Desain dan Analisis Geofisika", "sks": 3, "kategori": "Pilihan Umum"},
            {"semester": 6, "kode": "TG25-32014", "nama": "Geolistrik Terapan", "sks": 2, "kategori": "Pilihan Umum"},
            {"semester": 6, "kode": "TG25-32015", "nama": "Elektromagnetik Terapan", "sks": 2, "kategori": "Pilihan Umum"},
            {"semester": 6, "kode": "TG25-32016", "nama": "Akuisisi dan Pengolahan Data Seismik Refleksi", "sks": 3, "kategori": "Pilihan Umum"},
            {"semester": 7, "kode": "TG25-40011", "nama": "Kapita Selekta Geofisika", "sks": 3, "kategori": "Pilihan Umum"},
            {"semester": 7, "kode": "TG25-40012", "nama": "Topik Khusus Geofisika", "sks": 3, "kategori": "Pilihan Umum"},
            {"semester": 7, "kode": "TG25-40013", "nama": "Seismic Imaging", "sks": 3, "kategori": "Pilihan Umum"},
            {"semester": 7, "kode": "TG25-40014", "nama": "Deep Learning dalam Geofisika", "sks": 3, "kategori": "Pilihan Umum"},
            {"semester": 7, "kode": "TG25-40015", "nama": "Simulasi Numerik Gelombang Seismik", "sks": 3, "kategori": "Pilihan Umum"},
            {"semester": 7, "kode": "TG25-40016", "nama": "Sistem Kontrol Instrumentasi Geofisika", "sks": 3, "kategori": "Pilihan Umum"},

            # MATA KULIAH PILIHAN KK SUMBER DAYA ALAM
            {"semester": 6, "kode": "TG25-32101", "nama": "Eksplorasi Geofisika di Sumatra", "sks": 3, "kategori": "Pilihan KK SDA"},
            {"semester": 6, "kode": "TG25-32102", "nama": "Geofisika Migas", "sks": 3, "kategori": "Pilihan KK SDA"},
            {"semester": 7, "kode": "TG25-40101", "nama": "Interpretasi Seismik Kuantitatif", "sks": 3, "kategori": "Pilihan KK SDA"},
            {"semester": 7, "kode": "TG25-40102", "nama": "Geomekanika Reservoir", "sks": 3, "kategori": "Pilihan KK SDA"},
            {"semester": 7, "kode": "TG25-40103", "nama": "Geofisika Geotermal", "sks": 3, "kategori": "Pilihan KK SDA"},
            {"semester": 7, "kode": "TG25-41103", "nama": "Seismologi Migas", "sks": 3, "kategori": "Pilihan KK SDA"},
            {"semester": 7, "kode": "TG25-41101", "nama": "Seismik Stratigrafi", "sks": 3, "kategori": "Pilihan KK SDA"},
            {"semester": 7, "kode": "TG25-41102", "nama": "Fisika Batuan", "sks": 3, "kategori": "Pilihan KK SDA"},
            {"semester": 8, "kode": "TG25-42101", "nama": "Geofisika Eksplorasi Mineral dan Air Tanah", "sks": 3, "kategori": "Pilihan KK SDA"},
            {"semester": 8, "kode": "TG25-42102", "nama": "Interpretasi Seismik Refleksi", "sks": 3, "kategori": "Pilihan KK SDA"},
            {"semester": 8, "kode": "TG25-42103", "nama": "Seismik Atribut", "sks": 3, "kategori": "Pilihan KK SDA"},

            # MATA KULIAH PILIHAN KK LINGKUNGAN & BENCANA
            {"semester": 6, "kode": "TG25-32201", "nama": "Geofisika Teknik dan Lingkungan Sumatra", "sks": 2, "kategori": "Pilihan KK Lingkungan"},
            {"semester": 6, "kode": "TG25-32202", "nama": "Geofisika Gunung Api", "sks": 3, "kategori": "Pilihan KK Lingkungan"},
            {"semester": 7, "kode": "TG25-40201", "nama": "Mekanika Gempa Bumi dan Patahan Sumatra", "sks": 3, "kategori": "Pilihan KK Lingkungan"},
            {"semester": 7, "kode": "TG25-40202", "nama": "Kebencanaan Sumatra", "sks": 3, "kategori": "Pilihan KK Lingkungan"},
            {"semester": 7, "kode": "TG25-41203", "nama": "Geowisata", "sks": 2, "kategori": "Pilihan KK Lingkungan"},
            {"semester": 7, "kode": "TG25-41201", "nama": "Geodinamika Selat Sunda", "sks": 3, "kategori": "Pilihan KK Lingkungan"},
            {"semester": 7, "kode": "TG25-41202", "nama": "Geofisika Geoteknik", "sks": 3, "kategori": "Pilihan KK Lingkungan"},
            {"semester": 7, "kode": "TG25-41204", "nama": "Geofisika Perkotaan", "sks": 2, "kategori": "Pilihan KK Lingkungan"},
            {"semester": 8, "kode": "TG25-42202", "nama": "Seismologi Teknik", "sks": 3, "kategori": "Pilihan KK Lingkungan"},
            {"semester": 8, "kode": "TG25-42203", "nama": "Agro-Geofisika", "sks": 3, "kategori": "Pilihan KK Lingkungan"},
            {"semester": 8, "kode": "TG25-42204", "nama": "Hidro-Geofisika", "sks": 3, "kategori": "Pilihan KK Lingkungan"},
        ]

    def ambil_semua_matkul(self):
        return pd.DataFrame(self.data_matkul)
