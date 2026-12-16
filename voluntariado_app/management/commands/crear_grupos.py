"""
Crea los grupos del sistema y les asigna sus permisos.

    python manage.py crear_grupos              # solo grupos y permisos
    python manage.py crear_grupos --usuarios   # además crea usuarios de prueba

La clave de los usuarios de prueba se lee de DEMO_PASSWORD (.env).
"""
from decouple import config
from django.contrib.auth.models import Group, Permission, User
from django.core.management.base import BaseCommand, CommandError
from django.db.models import Q

APP = Q(content_type__app_label='voluntariado_app')

GRUPOS = {
    # Control total de la aplicación y de los grupos.
    'Administradores': APP | Q(content_type__app_label='auth', content_type__model='group'),
    # Consulta todo; registra y modifica la operación diaria.
    'Coordinadores': APP & (
        Q(codename__startswith='view_')
        | Q(codename__in=[
            f'{accion}_{modelo}'
            for accion in ('add', 'change')
            for modelo in ('actividad', 'inscripcion', 'voluntario', 'direccion')
        ])
        | Q(codename='delete_inscripcion')
    ),
    # Solo lectura.
    'Consulta': APP & Q(codename__startswith='view_'),
}

USUARIOS = {
    'admin_demo': 'Administradores',
    'coordinador_demo': 'Coordinadores',
    'consulta_demo': 'Consulta',
}


class Command(BaseCommand):
    help = 'Crea los grupos y permisos del sistema.'

    def add_arguments(self, parser):
        parser.add_argument('--usuarios', action='store_true', help='Crea usuarios de prueba.')

    def handle(self, *args, **opciones):
        for nombre, filtro in GRUPOS.items():
            grupo, _ = Group.objects.get_or_create(name=nombre)
            grupo.permissions.set(Permission.objects.filter(filtro))
            self.stdout.write(f'Grupo {nombre}: {grupo.permissions.count()} permisos')

        if not opciones['usuarios']:
            return
        clave = config('DEMO_PASSWORD', default='')
        if not clave:
            raise CommandError('Defina DEMO_PASSWORD en el archivo .env')
        for username, nombre_grupo in USUARIOS.items():
            usuario, creado = User.objects.get_or_create(username=username)
            if creado:
                usuario.set_password(clave)
                usuario.save()
            usuario.groups.add(Group.objects.get(name=nombre_grupo))
            self.stdout.write(f'Usuario {username} -> {nombre_grupo}')
