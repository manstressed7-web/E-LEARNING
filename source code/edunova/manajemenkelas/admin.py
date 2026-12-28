from django.contrib import admin
from django.contrib.auth.hashers import identify_hasher, make_password
from . import models

admin.site.register([
    models.MataKuliah, models.Kelas, models.Enrollment,
    models.Materi, models.Tugas, models.PengumpulanTugas, models.Kuis,
    models.SoalKuis, models.HasilKuis, models.Ujian, models.SoalUjian,
    models.HasilUjian, models.NilaiAkhir, models.Pengumuman,
    models.Diskusi, models.KomentarDiskusi,
])


@admin.register(models.Users)
class UsersAdmin(admin.ModelAdmin):
    def save_model(self, request, obj, form, change):
        try:
            identify_hasher(obj.password)
        except ValueError:
            obj.password = make_password(obj.password)
        super().save_model(request, obj, form, change)
