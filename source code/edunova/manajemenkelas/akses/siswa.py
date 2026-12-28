"""Hak akses SISWA: hanya kelas yang ia ikuti dan data miliknya sendiri."""
from django.db.models import Q

BACA = {'list', 'retrieve'}

IZIN = {
    'mata-kuliah': BACA,
    'kelas': BACA | {'gabung'},
    'materi': BACA | {'unduh'},
    'tugas': BACA,
    'pengumpulan-tugas': BACA | {'create', 'unduh'},
    'kuis': BACA | {'kerjakan'},
    'soal-kuis': BACA,
    'hasil-kuis': BACA,
    'ujian': BACA | {'kerjakan'},
    'soal-ujian': BACA,
    'hasil-ujian': BACA,
    'nilai-akhir': BACA,
    'pengumuman': BACA,
    'diskusi': BACA | {'create'},
    'komentar-diskusi': BACA | {'create'},
}


def saring(resource, qs, user):
    from django.utils import timezone
    from ..models import Enrollment
    kelas = Enrollment.objects.filter(id_siswa=user, status='aktif').values('id_kelas')

    if resource == 'mata-kuliah':
        return qs
    if resource == 'kelas':
        return qs.filter(pk__in=kelas)
    if resource in ('materi', 'tugas', 'kuis', 'ujian', 'diskusi'):
        return qs.filter(id_kelas__in=kelas)
    if resource == 'pengumuman':
        return qs.filter(Q(id_kelas__isnull=True) | Q(id_kelas__in=kelas))
    if resource == 'komentar-diskusi':
        return qs.filter(id_diskusi__id_kelas__in=kelas)
    if resource in ('soal-kuis', 'soal-ujian'):
        induk = 'id_kuis' if resource == 'soal-kuis' else 'id_ujian'
        now = timezone.now()
        return qs.filter(
            Q(**{f'{induk}__waktu_mulai__isnull': True}) | Q(**{f'{induk}__waktu_mulai__lte': now}),
            Q(**{f'{induk}__waktu_selesai__isnull': True}) | Q(**{f'{induk}__waktu_selesai__gte': now}),
            **{f'{induk}__id_kelas__in': kelas})
    if resource == 'nilai-akhir':
        return qs.filter(id_enrollment__id_siswa=user)
    return qs.filter(id_siswa=user)  # pengumpulan & hasil milik sendiri


def boleh_tulis(resource, data, obj, user):
    from ..models import Enrollment
    if resource == 'pengumpulan-tugas':
        kelas = data['id_tugas'].id_kelas
    elif resource == 'diskusi':
        kelas = data['id_kelas']
    else:
        kelas = data['id_diskusi'].id_kelas
    return Enrollment.objects.filter(id_siswa=user, id_kelas=kelas, status='aktif').exists()
