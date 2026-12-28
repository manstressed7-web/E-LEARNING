# EduNova REST API - Panduan Deployment (PythonAnywhere)

Ganti `USERNAME` dengan username PythonAnywhere kamu (huruf kecil).

## 1. Akun
Daftar akun gratis (Beginner) di https://www.pythonanywhere.com.

## 2. Upload
Tab **Files** -> upload `edunova_deploy.zip`. Lalu tab **Consoles** -> **Bash**:

    unzip edunova_deploy.zip
    cd ~/djangotutorial
    python3.13 -m venv ~/venv
    source ~/venv/bin/activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py collectstatic --noinput
    python manage.py buat_admin admin@edunova.com GANTI_PASSWORD

## 3. Buat web app
Tab **Web** -> **Add a new web app** -> **Manual configuration** (bukan "Django") -> **Python 3.13**.

- Source code: `/home/USERNAME/djangotutorial`
- Virtualenv: `/home/USERNAME/venv`
- Static files: URL `/static/` -> Directory `/home/USERNAME/djangotutorial/staticfiles`
- Aktifkan **Force HTTPS**

## 4. File WSGI
Klik link **WSGI configuration file**, hapus semua isinya, ganti dengan:

    import os
    import sys

    path = "/home/USERNAME/djangotutorial"
    if path not in sys.path:
        sys.path.insert(0, path)

    os.environ["DJANGO_SETTINGS_MODULE"] = "edunova.settings"

    from django.core.wsgi import get_wsgi_application
    application = get_wsgi_application()

Simpan, lalu klik **Reload** di tab Web.

## 5. Tes
URL publik: `https://USERNAME.pythonanywhere.com/`

- `GET /` menampilkan daftar endpoint.
- `POST /token/` dengan body `{"email": "admin@edunova.com", "password": "..."}` menghasilkan token.
- `GET /pengguna/` dengan header `Authorization: Bearer <access>`.

Kalau error, buka **Error log** di tab Web.

Web app gratis berhenti setelah 1 bulan. Perpanjang lewat tombol di tab Web sebelum dinilai.

## Endpoint
`/pengguna/` (dan `/pengguna/me/`), `/mata-kuliah/`, `/kelas/`, `/enrollment/`, `/materi/`,
`/tugas/`, `/pengumpulan-tugas/`, `/kuis/`, `/soal-kuis/`, `/hasil-kuis/`, `/ujian/`,
`/soal-ujian/`, `/hasil-ujian/`, `/nilai-akhir/`, `/pengumuman/`, `/diskusi/`,
`/komentar-diskusi/`, `/token/`, `/token/refresh/`, `/logout/`.

Semua data memerlukan login. Akun baru dibuat oleh admin lewat `POST /pengguna/`.
