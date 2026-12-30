"""Hak akses PENGAJAR: hanya kelas yang ia ampu."""
from django.db.models import Q

BACA = {'list', 'retrieve'}
CRUD = BACA | {'create', 'update', 'partial_update', 'destroy'}

IZIN = {
    'mata-kuliah': BACA,
    'kelas': BACA | {'update', 'partial_update'},      # buat & hapus kelas hanya admin
    'enrollment': BACA,                                   # daftar peserta
    'materi': CRUD | {'unduh'},
    'tugas': CRUD,
    'pengumpulan-tugas': BACA | {'partial_update', 'unduh'},  # memberi nilai
    'kuis': CRUD,
    'soal-kuis': CRUD,
    'hasil-kuis': BACA,
    'ujian': CRUD,
    'soal-ujian': CRUD,
    'hasil-ujian': BACA,
    'nilai-akhir': BACA | {'create', 'update', 'partial_update', 'hitung'},
    'pengumuman': CRUD,
    'diskusi': BACA | {'create'},
    'komentar-diskusi': BACA | {'create'},
}

# jalur dari tiap data menuju kelasnya
JALUR = {
    'kelas': '', 'enrollment': 'id_kelas', 'materi': 'id_kelas', 'tugas': 'id_kelas',
    'pengumpulan-tugas': 'id_tugas__id_kelas', 'kuis': 'id_kelas',
    'soal-kuis': 'id_kuis__id_kelas', 'hasil-kuis': 'id_kuis__id_kelas',
    'ujian': 'id_kelas', 'soal-ujian': 'id_ujian__id_kelas',
    'hasil-ujian': 'id_ujian__id_kelas', 'nilai-akhir': 'id_enrollment__id_kelas',
    'pengumuman': 'id_kelas', 'diskusi': 'id_kelas',
    'komentar-diskusi': 'id_diskusi__id_kelas',
}


def saring(resource, qs, user):
    if resource not in JALUR:
        return qs
    jalur = JALUR[resource]
    q = Q(**{f'{jalur}__pengajar' if jalur else 'pengajar': user})
    if resource == 'pengumuman':
        q |= Q(id_kelas__isnull=True)
    return qs.filter(q)


def boleh_tulis(resource, data, obj, user):
    """Data yang dibuat/diubah harus tetap berada di kelas milik pengajar ini."""
    if resource == 'kelas':
        return data.get('pengajar', user) == user
    if resource == 'pengumuman' and obj is not None:
        if obj.id_user != user or obj.id_kelas is None:
            return False
    nama, *sisa = JALUR[resource].split('__')
    target = data.get(nama, getattr(obj, nama, None))
    for bagian in sisa:
        target = getattr(target, bagian, None)
    return target is not None and target.pengajar == user
