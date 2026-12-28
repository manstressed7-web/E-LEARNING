"""Hak akses ADMIN (garis merah di use case)."""
CRUD = {'list', 'retrieve', 'create', 'update', 'partial_update', 'destroy'}

IZIN = {
    'pengguna': CRUD,
    'mata-kuliah': CRUD,
    'kelas': CRUD,          # termasuk menentukan dosen pengampu (id_pengajar)
    'pengumuman': CRUD,
}


def saring(resource, qs, user):
    return qs


def boleh_tulis(resource, data, obj, user):
    return True
