import random
import string
import streamlit as st
from supabase import create_client, Client


def get_supabase_client(access_token: str | None = None) -> Client:
    """Membuat koneksi klien Supabase menggunakan URL dan anon key dari st.secrets."""
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    client = create_client(url, key)
    if access_token:
        client.postgrest.auth(access_token)
    return client


def daftar_akun_baru(email: str, password: str, full_name: str, role: str) -> tuple[bool, str]:
    """Mendaftarkan akun guru atau siswa baru ke Supabase Auth."""
    if not email.strip() or not password.strip() or not full_name.strip():
        return False, "Nama lengkap, email, dan kata sandi wajib diisi."
    try:
        sb = get_supabase_client()
        res = sb.auth.sign_up({
            "email": email.strip(),
            "password": password,
            "options": {
                "data": {
                    "full_name": full_name.strip(),
                    "role": role
                }
            }
        })
        if res.user:
            return True, "Pendaftaran berhasil! Silakan masuk menggunakan email dan kata sandi Anda pada tab Masuk."
        return False, "Pendaftaran gagal diproses oleh server."
    except Exception as exc:
        return False, f"Gagal mendaftar: {exc}"


def masuk_akun(email: str, password: str) -> tuple[bool, str, dict | None]:
    """Memverifikasi login pengguna dan mengambil profil peran dari tabel profiles."""
    if not email.strip() or not password.strip():
        return False, "Masukkan email dan kata sandi.", None
    try:
        sb = get_supabase_client()
        res = sb.auth.sign_in_with_password({
            "email": email.strip(),
            "password": password
        })
        if not res.user or not res.session:
            return False, "Email atau kata sandi tidak sesuai.", None

        token = res.session.access_token
        uid = res.user.id
        db = get_supabase_client(token)
        profil_res = db.table("profiles").select("full_name, role").eq("id", uid).execute()

        if profil_res.data:
            full_name = profil_res.data[0].get("full_name", "Pengguna")
            role = profil_res.data[0].get("role", "student")
        else:
            meta = res.user.user_metadata or {}
            full_name = meta.get("full_name", "Pengguna")
            role = meta.get("role", "student")

        data_user = {
            "user_id": uid,
            "email": res.user.email,
            "full_name": full_name,
            "role": role,
            "access_token": token
        }
        return True, "Berhasil masuk!", data_user
    except Exception as exc:
        return False, f"Gagal masuk: {exc}", None


def ambil_kelas_siswa(access_token: str, student_id: str) -> dict | None:
    """Mengambil informasi kelas aktif yang diikuti oleh siswa."""
    try:
        db = get_supabase_client(access_token)
        res = (
            db.table("class_members")
            .select("class_id, classes(id, class_name, class_code)")
            .eq("student_id", student_id)
            .limit(1)
            .execute()
        )
        if res.data and res.data[0].get("classes"):
            return res.data[0]["classes"]
        return None
    except Exception:
        return None


def gabung_kelas_dengan_kode(access_token: str, student_id: str, kode_kelas: str) -> tuple[bool, str, dict | None]:
    """Mendaftarkan siswa ke kelas menggunakan kode kelas dari guru."""
    kode_bersih = kode_kelas.strip().upper()
    if not kode_bersih:
        return False, "Masukkan kode kelas terlebih dahulu.", None
    try:
        db = get_supabase_client(access_token)
        cari_res = db.rpc("find_class_by_code", {"input_code": kode_bersih}).execute()
        if not cari_res.data:
            return False, "Kode kelas tidak ditemukan. Periksa kembali huruf dan angkanya.", None

        kelas_info = cari_res.data[0]
        class_id = kelas_info["id"]

        db.table("class_members").insert({
            "class_id": class_id,
            "student_id": student_id
        }).execute()

        return True, f"Berhasil bergabung ke kelas {kelas_info['class_name']}!", kelas_info
    except Exception as exc:
        return False, f"Gagal bergabung ke kelas: {exc}", None


def _buat_kode_acak(panjang: int = 6) -> str:
    karakter = string.ascii_uppercase + string.digits
    return "".join(random.choices(karakter, k=panjang))


def buat_kelas_baru(access_token: str, teacher_id: str, class_name: str) -> tuple[bool, str]:
    """Membuat kelas baru oleh guru dengan kode kelas unik."""
    nama_bersih = class_name.strip()
    if not nama_bersih:
        return False, "Nama kelas tidak boleh kosong."
    try:
        db = get_supabase_client(access_token)
        kode_baru = _buat_kode_acak(6)
        db.table("classes").insert({
            "teacher_id": teacher_id,
            "class_name": nama_bersih,
            "class_code": kode_baru
        }).execute()
        return True, f"Kelas '{nama_bersih}' berhasil dibuat! Kode Kelas: {kode_baru}"
    except Exception as exc:
        return False, f"Gagal membuat kelas: {exc}"


def ambil_daftar_kelas_guru(access_token: str, teacher_id: str) -> list[dict]:
    """Mengambil seluruh daftar kelas yang dibuat oleh guru."""
    try:
        db = get_supabase_client(access_token)
        res = (
            db.table("classes")
            .select("id, class_name, class_code, created_at")
            .eq("teacher_id", teacher_id)
            .order("created_at", desc=True)
            .execute()
        )
        return res.data or []
    except Exception:
        return []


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


def ambil_riwayat_nilai_siswa(access_token: str, student_id: str) -> list[dict]:
    """Mengambil riwayat skor kuis yang pernah dikerjakan siswa."""
    try:
        db = get_supabase_client(access_token)
        res = (
            db.table("quiz_results")
            .select("score, correct_count, total_questions, submitted_at")
            .eq("student_id", student_id)
            .order("submitted_at", desc=True)
            .execute()
        )
        riwayat = []
        for item in (res.data or []):
            riwayat.append({
                "Skor Akhir": float(item["score"]),
                "Jawaban Benar": f"{item['correct_count']}/{item['total_questions']}",
                "Waktu Kirim": item["submitted_at"]
            })
        return riwayat
    except Exception:
        return []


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
