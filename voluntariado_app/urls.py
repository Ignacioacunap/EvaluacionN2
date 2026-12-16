"""
Rutas propias de voluntariado_app.

  /               -> página pública de bienvenida
  /api/           -> API REST completa (DefaultRouter, Evaluación 2)
  /<entidad>/...  -> CRUD web con CBV nativas de Django (Evaluación 3)
"""
from django.urls import include, path
from rest_framework import routers

from . import views

app_name = 'voluntariado_app'

enrutador = routers.DefaultRouter()
enrutador.register(r'paises', views.PaisViewSet)
enrutador.register(r'regiones', views.RegionViewSet)
enrutador.register(r'provincias', views.ProvinciaViewSet)
enrutador.register(r'comunas', views.ComunaViewSet)
enrutador.register(r'direcciones', views.DireccionViewSet)
enrutador.register(r'categorias-actividad', views.CategoriaActividadViewSet)
enrutador.register(r'estados-actividad', views.EstadoActividadViewSet)
enrutador.register(r'organizaciones', views.OrganizacionViewSet)
enrutador.register(r'coordinadores', views.CoordinadorViewSet)
enrutador.register(r'voluntarios', views.VoluntarioViewSet)
enrutador.register(r'actividades', views.ActividadViewSet)
enrutador.register(r'inscripciones', views.InscripcionViewSet)

urlpatterns = [
    path('', views.home, name='home'),
    path('api/', include(enrutador.urls)),

    # Organizaciones
    path('organizaciones/', views.OrganizacionListView.as_view(), name='organizacion_list'),
    path('organizaciones/nueva/', views.OrganizacionCreateView.as_view(), name='organizacion_create'),
    path('organizaciones/<int:pk>/', views.OrganizacionDetailView.as_view(), name='organizacion_detail'),
    path('organizaciones/<int:pk>/editar/', views.OrganizacionUpdateView.as_view(), name='organizacion_update'),
    path('organizaciones/<int:pk>/eliminar/', views.OrganizacionDeleteView.as_view(), name='organizacion_delete'),

    # Coordinadores
    path('coordinadores/', views.CoordinadorListView.as_view(), name='coordinador_list'),
    path('coordinadores/nuevo/', views.CoordinadorCreateView.as_view(), name='coordinador_create'),
    path('coordinadores/<int:pk>/', views.CoordinadorDetailView.as_view(), name='coordinador_detail'),
    path('coordinadores/<int:pk>/editar/', views.CoordinadorUpdateView.as_view(), name='coordinador_update'),
    path('coordinadores/<int:pk>/eliminar/', views.CoordinadorDeleteView.as_view(), name='coordinador_delete'),

    # Voluntarios
    path('voluntarios/', views.VoluntarioListView.as_view(), name='voluntario_list'),
    path('voluntarios/nuevo/', views.VoluntarioCreateView.as_view(), name='voluntario_create'),
    path('voluntarios/<int:pk>/', views.VoluntarioDetailView.as_view(), name='voluntario_detail'),
    path('voluntarios/<int:pk>/editar/', views.VoluntarioUpdateView.as_view(), name='voluntario_update'),
    path('voluntarios/<int:pk>/eliminar/', views.VoluntarioDeleteView.as_view(), name='voluntario_delete'),

    # Actividades
    path('actividades/', views.ActividadListView.as_view(), name='actividad_list'),
    path('actividades/nueva/', views.ActividadCreateView.as_view(), name='actividad_create'),
    path('actividades/<int:pk>/', views.ActividadDetailView.as_view(), name='actividad_detail'),
    path('actividades/<int:pk>/editar/', views.ActividadUpdateView.as_view(), name='actividad_update'),
    path('actividades/<int:pk>/eliminar/', views.ActividadDeleteView.as_view(), name='actividad_delete'),

    # Inscripciones
    path('inscripciones/', views.InscripcionListView.as_view(), name='inscripcion_list'),
    path('inscripciones/nueva/', views.InscripcionCreateView.as_view(), name='inscripcion_create'),
    path('inscripciones/<int:pk>/', views.InscripcionDetailView.as_view(), name='inscripcion_detail'),
    path('inscripciones/<int:pk>/editar/', views.InscripcionUpdateView.as_view(), name='inscripcion_update'),
    path('inscripciones/<int:pk>/eliminar/', views.InscripcionDeleteView.as_view(), name='inscripcion_delete'),

    # Direcciones
    path('direcciones/', views.DireccionListView.as_view(), name='direccion_list'),
    path('direcciones/nueva/', views.DireccionCreateView.as_view(), name='direccion_create'),
    path('direcciones/<int:pk>/', views.DireccionDetailView.as_view(), name='direccion_detail'),
    path('direcciones/<int:pk>/editar/', views.DireccionUpdateView.as_view(), name='direccion_update'),
    path('direcciones/<int:pk>/eliminar/', views.DireccionDeleteView.as_view(), name='direccion_delete'),

    # Categorías de actividad
    path('categorias/', views.CategoriaActividadListView.as_view(), name='categoria_list'),
    path('categorias/nueva/', views.CategoriaActividadCreateView.as_view(), name='categoria_create'),
    path('categorias/<int:pk>/', views.CategoriaActividadDetailView.as_view(), name='categoria_detail'),
    path('categorias/<int:pk>/editar/', views.CategoriaActividadUpdateView.as_view(), name='categoria_update'),
    path('categorias/<int:pk>/eliminar/', views.CategoriaActividadDeleteView.as_view(), name='categoria_delete'),

    # Estados de actividad
    path('estados/', views.EstadoActividadListView.as_view(), name='estado_list'),
    path('estados/nuevo/', views.EstadoActividadCreateView.as_view(), name='estado_create'),
    path('estados/<int:pk>/', views.EstadoActividadDetailView.as_view(), name='estado_detail'),
    path('estados/<int:pk>/editar/', views.EstadoActividadUpdateView.as_view(), name='estado_update'),
    path('estados/<int:pk>/eliminar/', views.EstadoActividadDeleteView.as_view(), name='estado_delete'),

    # Grupos y permisos
    path('grupos/', views.GrupoListView.as_view(), name='grupo_list'),
    path('grupos/nuevo/', views.GrupoCreateView.as_view(), name='grupo_create'),
    path('grupos/<int:pk>/', views.GrupoDetailView.as_view(), name='grupo_detail'),
    path('grupos/<int:pk>/editar/', views.GrupoUpdateView.as_view(), name='grupo_update'),
    path('grupos/<int:pk>/eliminar/', views.GrupoDeleteView.as_view(), name='grupo_delete'),
]
