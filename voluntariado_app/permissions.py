"""Permisos de la API REST."""
from rest_framework.permissions import DjangoModelPermissions


class PermisosDeModelo(DjangoModelPermissions):
    """
    Igual que DjangoModelPermissions, pero además exige el permiso "view"
    para leer (por defecto DRF permite GET a cualquier usuario autenticado).
    """
    perms_map = {
        **DjangoModelPermissions.perms_map,
        'GET': ['%(app_label)s.view_%(model_name)s'],
        'HEAD': ['%(app_label)s.view_%(model_name)s'],
    }
