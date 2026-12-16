from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.models import Group
from django.shortcuts import render
from django.urls import reverse_lazy
from django.utils.timezone import localtime
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from rest_framework import viewsets

from .forms import (
    GrupoForm,
    ActividadForm,
    CategoriaActividadForm,
    CoordinadorForm,
    DireccionForm,
    EstadoActividadForm,
    InscripcionForm,
    OrganizacionForm,
    VoluntarioForm,
)
from .models import (
    Actividad,
    CategoriaActividad,
    Comuna,
    Coordinador,
    Direccion,
    EstadoActividad,
    Inscripcion,
    Organizacion,
    Pais,
    Provincia,
    Region,
    Voluntario,
)
from .serializers import (
    ActividadSerializer,
    CategoriaActividadSerializer,
    ComunaSerializer,
    CoordinadorSerializer,
    DireccionSerializer,
    EstadoActividadSerializer,
    InscripcionSerializer,
    OrganizacionSerializer,
    PaisSerializer,
    ProvinciaSerializer,
    RegionSerializer,
    VoluntarioSerializer,
)


def _fmt_fecha(valor):
    if not valor:
        return '—'
    return localtime(valor).strftime('%d/%m/%Y %H:%M')


def _fmt_bool(valor):
    return 'Sí' if valor else 'No'


def _permisos_de(usuario, modelo):
    """Indica qué botones puede ver el usuario para un modelo."""
    app, nombre = modelo._meta.app_label, modelo._meta.model_name
    return {
        f'puede_{clave}': usuario.has_perm(f'{app}.{accion}_{nombre}')
        for clave, accion in (('crear', 'add'), ('editar', 'change'), ('eliminar', 'delete'))
    }


# ---------------------------------------------------------------------------
# Vistas públicas (FBV)
# ---------------------------------------------------------------------------
def home(request):
    """Vista pública principal de bienvenida con métricas rápidas y accesos."""
    contexto = {
        'titulo_proyecto': 'Plataforma de Voluntariados y Actividades Comunitarias',
        'descripcion': (
            'Sistema para centralizar la gestión de organizaciones sociales, '
            'voluntarios, coordinadores y actividades comunitarias, manteniendo '
            'el historial de participación e inscripciones en tiempo real.'
        ),
        'resumen': {
            'organizaciones': Organizacion.objects.count(),
            'coordinadores': Coordinador.objects.count(),
            'voluntarios': Voluntario.objects.count(),
            'actividades': Actividad.objects.count(),
            'inscripciones': Inscripcion.objects.count(),
        },
    }
    return render(request, 'voluntariado_app/home.html', contexto)


def error_404(request, exception):
    """Vista personalizada para el error 404."""
    return render(request, 'voluntariado_app/404.html', status=404)


# ---------------------------------------------------------------------------
# Mixins reutilizables para el CRUD web (CBV nativas de Django)
# ---------------------------------------------------------------------------
class BaseListaView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    template_name = 'voluntariado_app/crud/lista.html'
    context_object_name = 'objetos'
    titulo = ''
    titulo_singular = ''
    columnas = []
    url_crear = ''
    url_detalle = ''
    url_editar = ''
    url_eliminar = ''

    def get_filas(self, objetos):
        raise NotImplementedError

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto.update({
            'titulo': self.titulo,
            'titulo_singular': self.titulo_singular,
            'columnas': self.columnas,
            'filas': self.get_filas(contexto['objetos']),
            'url_crear': self.url_crear,
            'url_detalle': self.url_detalle,
            'url_editar': self.url_editar,
            'url_eliminar': self.url_eliminar,
            **_permisos_de(self.request.user, self.model),
        })
        return contexto


class BaseDetalleView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    template_name = 'voluntariado_app/crud/detalle.html'
    context_object_name = 'objeto'
    titulo_singular = ''
    url_lista = ''
    url_editar = ''
    url_eliminar = ''

    def get_campos(self, obj):
        raise NotImplementedError

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto.update({
            'titulo_singular': self.titulo_singular,
            'campos': self.get_campos(self.object),
            'url_lista': self.url_lista,
            'url_editar': self.url_editar,
            'url_eliminar': self.url_eliminar,
            **_permisos_de(self.request.user, self.model),
        })
        return contexto


class BaseCrearView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    template_name = 'voluntariado_app/crud/formulario.html'
    titulo_singular = ''
    url_lista = ''

    def get_success_url(self):
        return reverse_lazy(self.url_lista)

    def form_valid(self, form):
        respuesta = super().form_valid(form)
        messages.success(self.request, f'{self.titulo_singular} creado correctamente.')
        return respuesta

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto.update({
            'titulo_pagina': f'Nuevo {self.titulo_singular}',
            'boton_texto': 'Guardar registro',
            'url_volver': self.url_lista,
        })
        return contexto


class BaseEditarView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    template_name = 'voluntariado_app/crud/formulario.html'
    titulo_singular = ''
    url_lista = ''

    def get_success_url(self):
        return reverse_lazy(self.url_lista)

    def form_valid(self, form):
        respuesta = super().form_valid(form)
        messages.success(self.request, f'{self.titulo_singular} actualizado correctamente.')
        return respuesta

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto.update({
            'titulo_pagina': f'Editar {self.titulo_singular}: {self.object}',
            'boton_texto': 'Actualizar registro',
            'url_volver': self.url_lista,
        })
        return contexto


class BaseEliminarView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    template_name = 'voluntariado_app/crud/eliminar.html'
    context_object_name = 'objeto'
    titulo_singular = ''
    url_lista = ''

    def get_success_url(self):
        return reverse_lazy(self.url_lista)

    def form_valid(self, form):
        nombre_objeto = str(self.object)
        respuesta = super().form_valid(form)
        messages.success(
            self.request,
            f'{self.titulo_singular} "{nombre_objeto}" eliminado correctamente.',
        )
        return respuesta

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto.update({
            'titulo_singular': self.titulo_singular,
            'url_volver': self.url_lista,
        })
        return contexto


# ---------------------------------------------------------------------------
# 1. CRUD CBV: Organizacion
# ---------------------------------------------------------------------------
class OrganizacionListView(BaseListaView):
    permission_required = 'voluntariado_app.view_organizacion'
    model = Organizacion
    queryset = Organizacion.objects.select_related('direccion__comuna').order_by('nombre')
    titulo = 'Organizaciones Sociales'
    titulo_singular = 'Organización'
    columnas = ['ID', 'Nombre', 'Correo', 'Teléfono', 'Dirección', 'Habilitado']
    url_crear = 'voluntariado_app:organizacion_create'
    url_detalle = 'voluntariado_app:organizacion_detail'
    url_editar = 'voluntariado_app:organizacion_update'
    url_eliminar = 'voluntariado_app:organizacion_delete'

    def get_filas(self, objetos):
        return [
            {
                'pk': o.pk,
                'valores': [
                    o.pk, o.nombre, o.correo or '—',
                    o.telefono or '—', str(o.direccion) if o.direccion else '—',
                    _fmt_bool(o.habilitado),
                ],
            }
            for o in objetos
        ]


class OrganizacionDetailView(BaseDetalleView):
    permission_required = 'voluntariado_app.view_organizacion'
    model = Organizacion
    queryset = Organizacion.objects.select_related('direccion__comuna')
    titulo_singular = 'Organización'
    url_lista = 'voluntariado_app:organizacion_list'
    url_editar = 'voluntariado_app:organizacion_update'
    url_eliminar = 'voluntariado_app:organizacion_delete'

    def get_campos(self, obj):
        return [
            ('ID', obj.pk),
            ('Nombre', obj.nombre),
            ('Descripción', obj.descripcion or '—'),
            ('Sitio web', obj.web or '—'),
            ('Correo electrónico', obj.correo or '—'),
            ('Teléfono', obj.telefono or '—'),
            ('Dirección', str(obj.direccion) if obj.direccion else '—'),
            ('Habilitado', _fmt_bool(obj.habilitado)),
            ('Fecha creación', _fmt_fecha(obj.created_at)),
            ('Última actualización', _fmt_fecha(obj.updated_at)),
        ]


class OrganizacionCreateView(BaseCrearView):
    permission_required = 'voluntariado_app.add_organizacion'
    model = Organizacion
    form_class = OrganizacionForm
    titulo_singular = 'Organización'
    url_lista = 'voluntariado_app:organizacion_list'


class OrganizacionUpdateView(BaseEditarView):
    permission_required = 'voluntariado_app.change_organizacion'
    model = Organizacion
    form_class = OrganizacionForm
    titulo_singular = 'Organización'
    url_lista = 'voluntariado_app:organizacion_list'


class OrganizacionDeleteView(BaseEliminarView):
    permission_required = 'voluntariado_app.delete_organizacion'
    model = Organizacion
    titulo_singular = 'Organización'
    url_lista = 'voluntariado_app:organizacion_list'


# ---------------------------------------------------------------------------
# 2. CRUD CBV: Coordinador
# ---------------------------------------------------------------------------
class CoordinadorListView(BaseListaView):
    permission_required = 'voluntariado_app.view_coordinador'
    model = Coordinador
    queryset = Coordinador.objects.select_related('organizacion').order_by('nombre')
    titulo = 'Coordinadores'
    titulo_singular = 'Coordinador'
    columnas = ['ID', 'Nombre', 'RUT', 'Correo', 'Organización', 'Habilitado']
    url_crear = 'voluntariado_app:coordinador_create'
    url_detalle = 'voluntariado_app:coordinador_detail'
    url_editar = 'voluntariado_app:coordinador_update'
    url_eliminar = 'voluntariado_app:coordinador_delete'

    def get_filas(self, objetos):
        return [
            {
                'pk': o.pk,
                'valores': [
                    o.pk, o.nombre, o.rut, o.correo or '—',
                    o.organizacion.nombre, _fmt_bool(o.habilitado),
                ],
            }
            for o in objetos
        ]


class CoordinadorDetailView(BaseDetalleView):
    permission_required = 'voluntariado_app.view_coordinador'
    model = Coordinador
    queryset = Coordinador.objects.select_related('organizacion')
    titulo_singular = 'Coordinador'
    url_lista = 'voluntariado_app:coordinador_list'
    url_editar = 'voluntariado_app:coordinador_update'
    url_eliminar = 'voluntariado_app:coordinador_delete'

    def get_campos(self, obj):
        return [
            ('ID', obj.pk),
            ('Nombre', obj.nombre),
            ('RUT', obj.rut),
            ('Correo electrónico', obj.correo or '—'),
            ('Teléfono', obj.telefono or '—'),
            ('Organización', obj.organizacion.nombre),
            ('Habilitado', _fmt_bool(obj.habilitado)),
            ('Fecha creación', _fmt_fecha(obj.created_at)),
            ('Última actualización', _fmt_fecha(obj.updated_at)),
        ]


class CoordinadorCreateView(BaseCrearView):
    permission_required = 'voluntariado_app.add_coordinador'
    model = Coordinador
    form_class = CoordinadorForm
    titulo_singular = 'Coordinador'
    url_lista = 'voluntariado_app:coordinador_list'


class CoordinadorUpdateView(BaseEditarView):
    permission_required = 'voluntariado_app.change_coordinador'
    model = Coordinador
    form_class = CoordinadorForm
    titulo_singular = 'Coordinador'
    url_lista = 'voluntariado_app:coordinador_list'


class CoordinadorDeleteView(BaseEliminarView):
    permission_required = 'voluntariado_app.delete_coordinador'
    model = Coordinador
    titulo_singular = 'Coordinador'
    url_lista = 'voluntariado_app:coordinador_list'


# ---------------------------------------------------------------------------
# 3. CRUD CBV: Voluntario
# ---------------------------------------------------------------------------
class VoluntarioListView(BaseListaView):
    permission_required = 'voluntariado_app.view_voluntario'
    model = Voluntario
    queryset = Voluntario.objects.select_related('organizacion', 'nacionalidad').order_by('nombre')
    titulo = 'Voluntarios'
    titulo_singular = 'Voluntario'
    columnas = ['ID', 'Nombre', 'RUT', 'Fecha Nac.', 'Organización', 'Habilitado']
    url_crear = 'voluntariado_app:voluntario_create'
    url_detalle = 'voluntariado_app:voluntario_detail'
    url_editar = 'voluntariado_app:voluntario_update'
    url_eliminar = 'voluntariado_app:voluntario_delete'

    def get_filas(self, objetos):
        return [
            {
                'pk': o.pk,
                'valores': [
                    o.pk, o.nombre, o.rut, o.fecha_nacimiento.strftime('%d/%m/%Y'),
                    o.organizacion.nombre, _fmt_bool(o.habilitado),
                ],
            }
            for o in objetos
        ]


class VoluntarioDetailView(BaseDetalleView):
    permission_required = 'voluntariado_app.view_voluntario'
    model = Voluntario
    queryset = Voluntario.objects.select_related('organizacion', 'nacionalidad', 'direccion__comuna')
    titulo_singular = 'Voluntario'
    url_lista = 'voluntariado_app:voluntario_list'
    url_editar = 'voluntariado_app:voluntario_update'
    url_eliminar = 'voluntariado_app:voluntario_delete'

    def get_campos(self, obj):
        return [
            ('ID', obj.pk),
            ('Nombre', obj.nombre),
            ('RUT', obj.rut),
            ('Correo electrónico', obj.correo or '—'),
            ('Teléfono', obj.telefono or '—'),
            ('Fecha de nacimiento', obj.fecha_nacimiento.strftime('%d/%m/%Y')),
            ('Nacionalidad', obj.nacionalidad.nacionalidad if obj.nacionalidad else '—'),
            ('Dirección', str(obj.direccion) if obj.direccion else '—'),
            ('Organización', obj.organizacion.nombre),
            ('Habilitado', _fmt_bool(obj.habilitado)),
            ('Fecha creación', _fmt_fecha(obj.created_at)),
            ('Última actualización', _fmt_fecha(obj.updated_at)),
        ]


class VoluntarioCreateView(BaseCrearView):
    permission_required = 'voluntariado_app.add_voluntario'
    model = Voluntario
    form_class = VoluntarioForm
    titulo_singular = 'Voluntario'
    url_lista = 'voluntariado_app:voluntario_list'


class VoluntarioUpdateView(BaseEditarView):
    permission_required = 'voluntariado_app.change_voluntario'
    model = Voluntario
    form_class = VoluntarioForm
    titulo_singular = 'Voluntario'
    url_lista = 'voluntariado_app:voluntario_list'


class VoluntarioDeleteView(BaseEliminarView):
    permission_required = 'voluntariado_app.delete_voluntario'
    model = Voluntario
    titulo_singular = 'Voluntario'
    url_lista = 'voluntariado_app:voluntario_list'


# ---------------------------------------------------------------------------
# 4. CRUD CBV: Actividad
# ---------------------------------------------------------------------------
class ActividadListView(BaseListaView):
    permission_required = 'voluntariado_app.view_actividad'
    model = Actividad
    queryset = Actividad.objects.select_related(
        'categoria', 'estado', 'organizacion', 'coordinador'
    ).order_by('-fecha_inicio')
    titulo = 'Actividades Comunitarias'
    titulo_singular = 'Actividad'
    columnas = ['ID', 'Nombre', 'Inicio', 'Cupos', 'Categoría', 'Estado', 'Organización']
    url_crear = 'voluntariado_app:actividad_create'
    url_detalle = 'voluntariado_app:actividad_detail'
    url_editar = 'voluntariado_app:actividad_update'
    url_eliminar = 'voluntariado_app:actividad_delete'

    def get_filas(self, objetos):
        return [
            {
                'pk': o.pk,
                'valores': [
                    o.pk, o.nombre, _fmt_fecha(o.fecha_inicio), o.cupos,
                    o.categoria.categoria, o.estado.estado, o.organizacion.nombre,
                ],
            }
            for o in objetos
        ]


class ActividadDetailView(BaseDetalleView):
    permission_required = 'voluntariado_app.view_actividad'
    model = Actividad
    queryset = Actividad.objects.select_related(
        'categoria', 'estado', 'organizacion', 'coordinador', 'direccion__comuna'
    )
    titulo_singular = 'Actividad'
    url_lista = 'voluntariado_app:actividad_list'
    url_editar = 'voluntariado_app:actividad_update'
    url_eliminar = 'voluntariado_app:actividad_delete'

    def get_campos(self, obj):
        return [
            ('ID', obj.pk),
            ('Nombre', obj.nombre),
            ('Descripción', obj.descripcion or '—'),
            ('Fecha y hora inicio', _fmt_fecha(obj.fecha_inicio)),
            ('Fecha y hora término', _fmt_fecha(obj.fecha_termino)),
            ('Cupos', obj.cupos),
            ('Categoría', obj.categoria.categoria),
            ('Estado', obj.estado.estado),
            ('Organización', obj.organizacion.nombre),
            ('Coordinador', obj.coordinador.nombre),
            ('Dirección', str(obj.direccion) if obj.direccion else '—'),
            ('Habilitado', _fmt_bool(obj.habilitado)),
            ('Fecha creación', _fmt_fecha(obj.created_at)),
            ('Última actualización', _fmt_fecha(obj.updated_at)),
        ]


class ActividadCreateView(BaseCrearView):
    permission_required = 'voluntariado_app.add_actividad'
    model = Actividad
    form_class = ActividadForm
    titulo_singular = 'Actividad'
    url_lista = 'voluntariado_app:actividad_list'


class ActividadUpdateView(BaseEditarView):
    permission_required = 'voluntariado_app.change_actividad'
    model = Actividad
    form_class = ActividadForm
    titulo_singular = 'Actividad'
    url_lista = 'voluntariado_app:actividad_list'


class ActividadDeleteView(BaseEliminarView):
    permission_required = 'voluntariado_app.delete_actividad'
    model = Actividad
    titulo_singular = 'Actividad'
    url_lista = 'voluntariado_app:actividad_list'


# ---------------------------------------------------------------------------
# 5. CRUD CBV: Inscripcion
# ---------------------------------------------------------------------------
class InscripcionListView(BaseListaView):
    permission_required = 'voluntariado_app.view_inscripcion'
    model = Inscripcion
    queryset = Inscripcion.objects.select_related('voluntario', 'actividad').order_by('-fecha_inscripcion')
    titulo = 'Inscripciones de Voluntarios'
    titulo_singular = 'Inscripción'
    columnas = ['ID', 'Voluntario', 'Actividad', 'Fecha Inscripción', 'Asistió', 'Horas']
    url_crear = 'voluntariado_app:inscripcion_create'
    url_detalle = 'voluntariado_app:inscripcion_detail'
    url_editar = 'voluntariado_app:inscripcion_update'
    url_eliminar = 'voluntariado_app:inscripcion_delete'

    def get_filas(self, objetos):
        return [
            {
                'pk': o.pk,
                'valores': [
                    o.pk, o.voluntario.nombre, o.actividad.nombre,
                    _fmt_fecha(o.fecha_inscripcion), _fmt_bool(o.asistio), o.horas_aportadas,
                ],
            }
            for o in objetos
        ]


class InscripcionDetailView(BaseDetalleView):
    permission_required = 'voluntariado_app.view_inscripcion'
    model = Inscripcion
    queryset = Inscripcion.objects.select_related('voluntario', 'actividad')
    titulo_singular = 'Inscripción'
    url_lista = 'voluntariado_app:inscripcion_list'
    url_editar = 'voluntariado_app:inscripcion_update'
    url_eliminar = 'voluntariado_app:inscripcion_delete'

    def get_campos(self, obj):
        return [
            ('ID', obj.pk),
            ('Voluntario', obj.voluntario.nombre),
            ('Actividad', obj.actividad.nombre),
            ('Fecha inscripción', _fmt_fecha(obj.fecha_inscripcion)),
            ('Asistió', _fmt_bool(obj.asistio)),
            ('Horas aportadas', obj.horas_aportadas),
            ('Observación', obj.observacion or '—'),
            ('Habilitado', _fmt_bool(obj.habilitado)),
            ('Última actualización', _fmt_fecha(obj.updated_at)),
        ]


class InscripcionCreateView(BaseCrearView):
    permission_required = 'voluntariado_app.add_inscripcion'
    model = Inscripcion
    form_class = InscripcionForm
    titulo_singular = 'Inscripción'
    url_lista = 'voluntariado_app:inscripcion_list'


class InscripcionUpdateView(BaseEditarView):
    permission_required = 'voluntariado_app.change_inscripcion'
    model = Inscripcion
    form_class = InscripcionForm
    titulo_singular = 'Inscripción'
    url_lista = 'voluntariado_app:inscripcion_list'


class InscripcionDeleteView(BaseEliminarView):
    permission_required = 'voluntariado_app.delete_inscripcion'
    model = Inscripcion
    titulo_singular = 'Inscripción'
    url_lista = 'voluntariado_app:inscripcion_list'


# ---------------------------------------------------------------------------
# 6. CRUD CBV: Direccion
# ---------------------------------------------------------------------------
class DireccionListView(BaseListaView):
    permission_required = 'voluntariado_app.view_direccion'
    model = Direccion
    queryset = Direccion.objects.select_related('comuna__provincia__region').order_by('comuna__comuna', 'calle')
    titulo = 'Direcciones'
    titulo_singular = 'Dirección'
    columnas = ['ID', 'Calle', 'Número', 'Depto/Of.', 'Comuna', 'Habilitado']
    url_crear = 'voluntariado_app:direccion_create'
    url_detalle = 'voluntariado_app:direccion_detail'
    url_editar = 'voluntariado_app:direccion_update'
    url_eliminar = 'voluntariado_app:direccion_delete'

    def get_filas(self, objetos):
        return [
            {
                'pk': o.pk,
                'valores': [
                    o.pk, o.calle or '—', o.numero or '—',
                    o.departamento or '—', o.comuna.comuna, _fmt_bool(o.habilitado),
                ],
            }
            for o in objetos
        ]


class DireccionDetailView(BaseDetalleView):
    permission_required = 'voluntariado_app.view_direccion'
    model = Direccion
    queryset = Direccion.objects.select_related('comuna__provincia__region')
    titulo_singular = 'Dirección'
    url_lista = 'voluntariado_app:direccion_list'
    url_editar = 'voluntariado_app:direccion_update'
    url_eliminar = 'voluntariado_app:direccion_delete'

    def get_campos(self, obj):
        return [
            ('ID', obj.pk),
            ('Calle', obj.calle or '—'),
            ('Número', obj.numero or '—'),
            ('Depto / Oficina', obj.departamento or '—'),
            ('Comuna', obj.comuna.comuna),
            ('Provincia', obj.comuna.provincia.provincia),
            ('Región', obj.comuna.provincia.region.region),
            ('Habilitado', _fmt_bool(obj.habilitado)),
            ('Fecha creación', _fmt_fecha(obj.created_at)),
            ('Última actualización', _fmt_fecha(obj.updated_at)),
        ]


class DireccionCreateView(BaseCrearView):
    permission_required = 'voluntariado_app.add_direccion'
    model = Direccion
    form_class = DireccionForm
    titulo_singular = 'Dirección'
    url_lista = 'voluntariado_app:direccion_list'


class DireccionUpdateView(BaseEditarView):
    permission_required = 'voluntariado_app.change_direccion'
    model = Direccion
    form_class = DireccionForm
    titulo_singular = 'Dirección'
    url_lista = 'voluntariado_app:direccion_list'


class DireccionDeleteView(BaseEliminarView):
    permission_required = 'voluntariado_app.delete_direccion'
    model = Direccion
    titulo_singular = 'Dirección'
    url_lista = 'voluntariado_app:direccion_list'


# ---------------------------------------------------------------------------
# 7. CRUD CBV: CategoriaActividad
# ---------------------------------------------------------------------------
class CategoriaActividadListView(BaseListaView):
    permission_required = 'voluntariado_app.view_categoriaactividad'
    model = CategoriaActividad
    queryset = CategoriaActividad.objects.order_by('categoria')
    titulo = 'Categorías de Actividad'
    titulo_singular = 'Categoría de Actividad'
    columnas = ['ID', 'Categoría', 'Descripción', 'Habilitado']
    url_crear = 'voluntariado_app:categoria_create'
    url_detalle = 'voluntariado_app:categoria_detail'
    url_editar = 'voluntariado_app:categoria_update'
    url_eliminar = 'voluntariado_app:categoria_delete'

    def get_filas(self, objetos):
        return [
            {
                'pk': o.pk,
                'valores': [o.pk, o.categoria, o.descripcion or '—', _fmt_bool(o.habilitado)],
            }
            for o in objetos
        ]


class CategoriaActividadDetailView(BaseDetalleView):
    permission_required = 'voluntariado_app.view_categoriaactividad'
    model = CategoriaActividad
    titulo_singular = 'Categoría de Actividad'
    url_lista = 'voluntariado_app:categoria_list'
    url_editar = 'voluntariado_app:categoria_update'
    url_eliminar = 'voluntariado_app:categoria_delete'

    def get_campos(self, obj):
        return [
            ('ID', obj.pk),
            ('Categoría', obj.categoria),
            ('Descripción', obj.descripcion or '—'),
            ('Habilitado', _fmt_bool(obj.habilitado)),
            ('Fecha creación', _fmt_fecha(obj.created_at)),
            ('Última actualización', _fmt_fecha(obj.updated_at)),
        ]


class CategoriaActividadCreateView(BaseCrearView):
    permission_required = 'voluntariado_app.add_categoriaactividad'
    model = CategoriaActividad
    form_class = CategoriaActividadForm
    titulo_singular = 'Categoría de Actividad'
    url_lista = 'voluntariado_app:categoria_list'


class CategoriaActividadUpdateView(BaseEditarView):
    permission_required = 'voluntariado_app.change_categoriaactividad'
    model = CategoriaActividad
    form_class = CategoriaActividadForm
    titulo_singular = 'Categoría de Actividad'
    url_lista = 'voluntariado_app:categoria_list'


class CategoriaActividadDeleteView(BaseEliminarView):
    permission_required = 'voluntariado_app.delete_categoriaactividad'
    model = CategoriaActividad
    titulo_singular = 'Categoría de Actividad'
    url_lista = 'voluntariado_app:categoria_list'


# ---------------------------------------------------------------------------
# 8. CRUD CBV: EstadoActividad
# ---------------------------------------------------------------------------
class EstadoActividadListView(BaseListaView):
    permission_required = 'voluntariado_app.view_estadoactividad'
    model = EstadoActividad
    queryset = EstadoActividad.objects.order_by('estado')
    titulo = 'Estados de Actividad'
    titulo_singular = 'Estado de Actividad'
    columnas = ['ID', 'Estado', 'Descripción', 'Habilitado']
    url_crear = 'voluntariado_app:estado_create'
    url_detalle = 'voluntariado_app:estado_detail'
    url_editar = 'voluntariado_app:estado_update'
    url_eliminar = 'voluntariado_app:estado_delete'

    def get_filas(self, objetos):
        return [
            {
                'pk': o.pk,
                'valores': [o.pk, o.estado, o.descripcion or '—', _fmt_bool(o.habilitado)],
            }
            for o in objetos
        ]


class EstadoActividadDetailView(BaseDetalleView):
    permission_required = 'voluntariado_app.view_estadoactividad'
    model = EstadoActividad
    titulo_singular = 'Estado de Actividad'
    url_lista = 'voluntariado_app:estado_list'
    url_editar = 'voluntariado_app:estado_update'
    url_eliminar = 'voluntariado_app:estado_delete'

    def get_campos(self, obj):
        return [
            ('ID', obj.pk),
            ('Estado', obj.estado),
            ('Descripción', obj.descripcion or '—'),
            ('Habilitado', _fmt_bool(obj.habilitado)),
            ('Fecha creación', _fmt_fecha(obj.created_at)),
            ('Última actualización', _fmt_fecha(obj.updated_at)),
        ]


class EstadoActividadCreateView(BaseCrearView):
    permission_required = 'voluntariado_app.add_estadoactividad'
    model = EstadoActividad
    form_class = EstadoActividadForm
    titulo_singular = 'Estado de Actividad'
    url_lista = 'voluntariado_app:estado_list'


class EstadoActividadUpdateView(BaseEditarView):
    permission_required = 'voluntariado_app.change_estadoactividad'
    model = EstadoActividad
    form_class = EstadoActividadForm
    titulo_singular = 'Estado de Actividad'
    url_lista = 'voluntariado_app:estado_list'


class EstadoActividadDeleteView(BaseEliminarView):
    permission_required = 'voluntariado_app.delete_estadoactividad'
    model = EstadoActividad
    titulo_singular = 'Estado de Actividad'
    url_lista = 'voluntariado_app:estado_list'


# ---------------------------------------------------------------------------
# 9. Administración de grupos, sus permisos y usuarios
# ---------------------------------------------------------------------------
class GrupoListView(BaseListaView):
    permission_required = 'auth.view_group'
    model = Group
    queryset = Group.objects.prefetch_related('permissions', 'user_set').order_by('name')
    titulo = 'Grupos y permisos'
    titulo_singular = 'Grupo'
    columnas = ['ID', 'Nombre', 'N.º de permisos', 'Usuarios']
    url_crear = 'voluntariado_app:grupo_create'
    url_detalle = 'voluntariado_app:grupo_detail'
    url_editar = 'voluntariado_app:grupo_update'
    url_eliminar = 'voluntariado_app:grupo_delete'

    def get_filas(self, objetos):
        return [
            {
                'pk': g.pk,
                'valores': [
                    g.pk, g.name, len(g.permissions.all()),
                    ', '.join(u.username for u in g.user_set.all()) or '—',
                ],
            }
            for g in objetos
        ]


class GrupoDetailView(BaseDetalleView):
    permission_required = 'auth.view_group'
    model = Group
    titulo_singular = 'Grupo'
    url_lista = 'voluntariado_app:grupo_list'
    url_editar = 'voluntariado_app:grupo_update'
    url_eliminar = 'voluntariado_app:grupo_delete'

    def get_campos(self, obj):
        permisos = obj.permissions.select_related('content_type').order_by('content_type__model', 'codename')
        return [
            ('ID', obj.pk),
            ('Nombre', obj.name),
            ('Usuarios', ', '.join(u.username for u in obj.user_set.all()) or '—'),
            ('Permisos', ', '.join(f'{p.content_type.app_label}.{p.codename}' for p in permisos) or '—'),
        ]


class GrupoCreateView(BaseCrearView):
    permission_required = 'auth.add_group'
    model = Group
    form_class = GrupoForm
    titulo_singular = 'Grupo'
    url_lista = 'voluntariado_app:grupo_list'


class GrupoUpdateView(BaseEditarView):
    permission_required = 'auth.change_group'
    model = Group
    form_class = GrupoForm
    titulo_singular = 'Grupo'
    url_lista = 'voluntariado_app:grupo_list'


class GrupoDeleteView(BaseEliminarView):
    permission_required = 'auth.delete_group'
    model = Group
    titulo_singular = 'Grupo'
    url_lista = 'voluntariado_app:grupo_list'


# ---------------------------------------------------------------------------
# API REST (acumulativo Eva 2): ModelViewSet
# ---------------------------------------------------------------------------
class PaisViewSet(viewsets.ModelViewSet):
    """Gestión de países. Requiere sesión iniciada y permisos sobre el modelo."""
    queryset = Pais.objects.all()
    serializer_class = PaisSerializer


class RegionViewSet(viewsets.ModelViewSet):
    """Gestión de regiones. Requiere sesión iniciada y permisos sobre el modelo."""
    queryset = Region.objects.all()
    serializer_class = RegionSerializer


class ProvinciaViewSet(viewsets.ModelViewSet):
    """Gestión de provincias. Requiere sesión iniciada y permisos sobre el modelo."""
    queryset = Provincia.objects.all()
    serializer_class = ProvinciaSerializer


class ComunaViewSet(viewsets.ModelViewSet):
    """Gestión de comunas. Requiere sesión iniciada y permisos sobre el modelo."""
    queryset = Comuna.objects.all()
    serializer_class = ComunaSerializer


class DireccionViewSet(viewsets.ModelViewSet):
    """Gestión de direcciones. Requiere sesión iniciada y permisos sobre el modelo."""
    queryset = Direccion.objects.all()
    serializer_class = DireccionSerializer


class CategoriaActividadViewSet(viewsets.ModelViewSet):
    """Gestión de categorías de actividad. Requiere sesión iniciada y permisos sobre el modelo."""
    queryset = CategoriaActividad.objects.all()
    serializer_class = CategoriaActividadSerializer


class EstadoActividadViewSet(viewsets.ModelViewSet):
    """Gestión de estados de actividad. Requiere sesión iniciada y permisos sobre el modelo."""
    queryset = EstadoActividad.objects.all()
    serializer_class = EstadoActividadSerializer


class OrganizacionViewSet(viewsets.ModelViewSet):
    """Gestión de organizaciones. Requiere sesión iniciada y permisos sobre el modelo."""
    queryset = Organizacion.objects.all()
    serializer_class = OrganizacionSerializer


class CoordinadorViewSet(viewsets.ModelViewSet):
    """Gestión de coordinadores. Requiere sesión iniciada y permisos sobre el modelo."""
    queryset = Coordinador.objects.all()
    serializer_class = CoordinadorSerializer


class VoluntarioViewSet(viewsets.ModelViewSet):
    """Gestión de voluntarios. Requiere sesión iniciada y permisos sobre el modelo."""
    queryset = Voluntario.objects.all()
    serializer_class = VoluntarioSerializer


class ActividadViewSet(viewsets.ModelViewSet):
    """Gestión de actividades. Requiere sesión iniciada y permisos sobre el modelo."""
    queryset = Actividad.objects.all()
    serializer_class = ActividadSerializer


class InscripcionViewSet(viewsets.ModelViewSet):
    """Gestión de inscripciones. Requiere sesión iniciada y permisos sobre el modelo."""
    queryset = Inscripcion.objects.all()
    serializer_class = InscripcionSerializer