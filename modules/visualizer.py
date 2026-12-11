import matplotlib.pyplot as plt
import pandas as pd


class VisualisasiAkademik:
    """Menghasilkan grafik analisis performa akademik mahasiswa."""

    def __init__(self):
        plt.rcParams["font.sans-serif"] = "DejaVu Sans"
        plt.rcParams["axes.edgecolor"] = "#CCCCCC"
        plt.rcParams["axes.linewidth"] = 0.8

    def plot_tren_ips(self, df_ips: pd.DataFrame):
        fig, ax = plt.subplots(figsize=(6, 4))

        if df_ips.empty:
            ax.text(
                0.5, 0.5,
                "Belum ada data nilai.\nUpload KHS PDF / CSV atau input manual.",
                ha="center", va="center", fontsize=10, color="#666666"
            )
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_title("Tren Indeks Prestasi Semester (IPS)", fontsize=12, fontweight="bold", pad=12)
            fig.tight_layout()
            return fig

        semester = df_ips["Semester"].astype(str)
        ips = df_ips["IPS"]

        ax.plot(semester, ips, marker="o", linewidth=2.5, markersize=8, color="#1f77b4")
        ax.fill_between(semester, ips, color="#1f77b4", alpha=0.12)

        for idx, val in enumerate(ips):
            ax.annotate(
                f"{val:.2f}",
                (semester.iloc[idx], val),
                textcoords="offset points",
                xytext=(0, 8),
                ha="center",
                fontsize=9,
                fontweight="bold",
                color="#1f77b4"
            )

        ax.set_ylim(0, 4.35)
        ax.set_xlabel("Semester", fontsize=10)
        ax.set_ylabel("IPS", fontsize=10)
        ax.set_title("Tren Indeks Prestasi Semester (IPS)", fontsize=12, fontweight="bold", pad=12)
        ax.grid(axis="y", linestyle="--", alpha=0.5)
        fig.tight_layout()
        return fig

    def plot_distribusi_nilai(self, df_nilai: pd.DataFrame):
        fig, ax = plt.subplots(figsize=(6, 4))

        if df_nilai.empty:
            ax.text(
                0.5, 0.5,
                "Belum ada data distribusi nilai.",
                ha="center", va="center", fontsize=10, color="#666666"
            )
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_title("Distribusi SKS Berdasarkan Nilai Huruf", fontsize=12, fontweight="bold", pad=12)
            fig.tight_layout()
            return fig

        urutan_nilai = ["A", "AB", "B", "BC", "C", "D", "E"]
        warna_bar = ["#2ca02c", "#66bb6a", "#1f77b4", "#ffa726", "#ff7043", "#e53935", "#8e24aa"]

        rekap = df_nilai.groupby("Nilai")["SKS"].sum().reindex(urutan_nilai, fill_value=0)
        bars = ax.bar(rekap.index, rekap.values, color=warna_bar, width=0.6)

        for bar in bars:
            tinggi = bar.get_height()
            if tinggi > 0:
                ax.annotate(
                    f"{int(tinggi)} SKS",
                    xy=(bar.get_x() + bar.get_width() / 2, tinggi),
                    xytext=(0, 4),
                    textcoords="offset points",
                    ha="center",
                    fontsize=9,
                    fontweight="bold"
                )

        max_y = max(rekap.values) if max(rekap.values) > 0 else 10
        ax.set_ylim(0, max_y * 1.2)
        ax.set_xlabel("Nilai Huruf", fontsize=10)
        ax.set_ylabel("Total SKS", fontsize=10)
        ax.set_title("Distribusi SKS Berdasarkan Nilai Huruf", fontsize=12, fontweight="bold", pad=12)
        ax.grid(axis="y", linestyle="--", alpha=0.5)
        fig.tight_layout()
        return fig