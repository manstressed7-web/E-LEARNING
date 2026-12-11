from django.contrib import admin
from . import models

admin.site.register([
    models.Users, models.MataKuliah, models.Kelas, models.Enrollment,
    models.Materi, models.Tugas, models.PengumpulanTugas, models.Kuis,
    models.SoalKuis, models.HasilKuis, models.Ujian, models.SoalUjian,
    models.HasilUjian, models.NilaiAkhir, models.Pengumuman,
    models.Diskusi, models.KomentarDiskusi,
])
