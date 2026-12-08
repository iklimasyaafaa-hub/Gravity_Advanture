# ... existing code ...
def simpan_hasil_kuis_siswa(
    access_token: str,
    student_id: str,
    class_id: str,
    score: float,
    correct_count: int,
    total_questions: int
) -> tuple[bool, str]:
    """Menyimpan skor kuis akhir siswa ke tabel quiz_results di Supabase."""
    try:
        db = get_supabase_client(access_token)
        res = db.table("quiz_results").insert({
            "student_id": student_id,
            "class_id": class_id,
            "score": round(float(score), 2),
            "correct_count": int(correct_count),
            "total_questions": int(total_questions)
        }).execute()
        if res.data:
            return True, "Skor kuis berhasil disimpan ke database kelas!"
        return False, "Skor tidak tersimpan (respons kosong dari database; periksa kebijakan RLS INSERT pada tabel quiz_results)."
    except Exception as exc:
        return False, f"Gagal menyimpan skor kuis ke database: {exc}"
# ... existing code ...
def ambil_rekap_nilai_kelas_guru(access_token: str, class_id: str) -> tuple[list[dict], str | None]:
    """Mengambil daftar siswa & nilai kuis pada kelas tertentu untuk Dashboard Guru."""
    try:
        db = get_supabase_client(access_token)

        anggota_res = (
            db.table("class_members")
            .select("student_id, joined_at, profiles(full_name)")
            .eq("class_id", class_id)
            .order("joined_at", desc=False)
            .execute()
        )

        nilai_res = (
            db.table("quiz_results")
            .select("student_id, score, correct_count, total_questions, submitted_at")
            .eq("class_id", class_id)
            .order("submitted_at", desc=True)
            .execute()
        )

        # Simpan nilai terbaru per siswa
        nilai_per_siswa: dict[str, dict] = {}
        for item in (nilai_res.data or []):
            sid = item["student_id"]
            if sid not in nilai_per_siswa:
                nilai_per_siswa[sid] = item

        rekap = []
        for m in (anggota_res.data or []):
            sid = m["student_id"]
            profil = m.get("profiles") or {}
            nama_siswa = profil.get("full_name") or f"Siswa ({sid[:8]})"
            catatan_nilai = nilai_per_siswa.get(sid)

            if catatan_nilai:
                rekap.append({
                    "Nama Siswa": nama_siswa,
                    "Status Kuis": "Sudah Mengerjakan",
                    "Skor Akhir": float(catatan_nilai["score"]),
                    "Jawaban Benar": f"{catatan_nilai['correct_count']}/{catatan_nilai['total_questions']}",
                    "Waktu Kirim": catatan_nilai["submitted_at"]
                })
            else:
                rekap.append({
                    "Nama Siswa": nama_siswa,
                    "Status Kuis": "Belum Mengerjakan",
                    "Skor Akhir": None,
                    "Jawaban Benar": "-",
                    "Waktu Kirim": "-"
                })
        return rekap, None
    except Exception as exc:
        return [], f"Gagal memuat rekap nilai kelas dari Supabase: {exc}"