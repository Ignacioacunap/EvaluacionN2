"""
Formularios centralizados de voluntariado_app.

Cada entidad con CRUD web cuenta con su propio ModelForm, campos
explícitos, widgets Bootstrap 5 y validaciones de negocio.
"""
from django import forms
from django.contrib.auth.models import Group, Permission, User
from django.core.exceptions import ValidationError

from .models import (
    Actividad,
    CategoriaActividad,
    Coordinador,
    Direccion,
    EstadoActividad,
    Inscripcion,
    Organizacion,
    Voluntario,
)


class DireccionForm(forms.ModelForm):
    class Meta:
        model = Direccion
        fields = ['comuna', 'calle', 'numero', 'departamento', 'habilitado']
        labels = {
            'comuna': 'Comuna',
            'calle': 'Calle',
            'numero': 'Número',
            'departamento': 'Departamento / Oficina',
            'habilitado': 'Registro habilitado',
        }
        widgets = {
            'comuna': forms.Select(attrs={'class': 'form-select'}),
            'calle': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Av. Alemania',
            }),
            'numero': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 0450',
            }),
            'departamento': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Opcional (Ej: Depto 302)',
            }),
            'habilitado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class CategoriaActividadForm(forms.ModelForm):
    class Meta:
        model = CategoriaActividad
        fields = ['categoria', 'descripcion', 'habilitado']
        labels = {
            'categoria': 'Categoría',
            'descripcion': 'Descripción',
            'habilitado': 'Registro habilitado',
        }
        widgets = {
            'categoria': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Medioambiente, Educación, Salud',
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Descripción breve de la categoría...',
            }),
            'habilitado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class EstadoActividadForm(forms.ModelForm):
    class Meta:
        model = EstadoActividad
        fields = ['estado', 'descripcion', 'habilitado']
        labels = {
            'estado': 'Estado',
            'descripcion': 'Descripción',
            'habilitado': 'Registro habilitado',
        }
        widgets = {
            'estado': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Planificada, En curso, Finalizada',
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Indica qué representa este estado...',
            }),
            'habilitado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class OrganizacionForm(forms.ModelForm):
    class Meta:
        model = Organizacion
        fields = ['nombre', 'descripcion', 'web', 'correo', 'telefono', 'direccion', 'habilitado']
        labels = {
            'nombre': 'Nombre de la organización',
            'descripcion': 'Descripción',
            'web': 'Sitio web',
            'correo': 'Correo electrónico',
            'telefono': 'Teléfono',
            'direccion': 'Dirección',
            'habilitado': 'Registro habilitado',
        }
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Fundación Manos Solidarias',
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Misión u objetivo de la organización...',
            }),
            'web': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://www.organizacion.cl',
            }),
            'correo': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'contacto@organizacion.cl',
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+56 9 1234 5678',
            }),
            'direccion': forms.Select(attrs={'class': 'form-select'}),
            'habilitado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class CoordinadorForm(forms.ModelForm):
    class Meta:
        model = Coordinador
        fields = ['nombre', 'rut', 'correo', 'telefono', 'organizacion', 'habilitado']
        labels = {
            'nombre': 'Nombre completo',
            'rut': 'RUT',
            'correo': 'Correo electrónico',
            'telefono': 'Teléfono',
            'organizacion': 'Organización',
            'habilitado': 'Registro habilitado',
        }
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Ana Pérez González',
            }),
            'rut': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 12345678-9',
            }),
            'correo': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'ana.perez@organizacion.cl',
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+56 9 8765 4321',
            }),
            'organizacion': forms.Select(attrs={'class': 'form-select'}),
            'habilitado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class VoluntarioForm(forms.ModelForm):
    class Meta:
        model = Voluntario
        fields = [
            'nombre', 'rut', 'correo', 'telefono', 'fecha_nacimiento',
            'nacionalidad', 'direccion', 'organizacion', 'habilitado',
        ]
        labels = {
            'nombre': 'Nombre completo',
            'rut': 'RUT',
            'correo': 'Correo electrónico',
            'telefono': 'Teléfono',
            'fecha_nacimiento': 'Fecha de nacimiento',
            'nacionalidad': 'Nacionalidad',
            'direccion': 'Dirección',
            'organizacion': 'Organización',
            'habilitado': 'Registro habilitado',
        }
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Luis Rojas Morales',
            }),
            'rut': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 20123456-7',
            }),
            'correo': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'luis.rojas@correo.cl',
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+56 9 5555 1234',
            }),
            'fecha_nacimiento': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date', 'class': 'form-control'},
            ),
            'nacionalidad': forms.Select(attrs={'class': 'form-select'}),
            'direccion': forms.Select(attrs={'class': 'form-select'}),
            'organizacion': forms.Select(attrs={'class': 'form-select'}),
            'habilitado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['fecha_nacimiento'].input_formats = ['%Y-%m-%d']


class ActividadForm(forms.ModelForm):
    class Meta:
        model = Actividad
        fields = [
            'nombre', 'descripcion', 'fecha_inicio', 'fecha_termino', 'cupos',
            'categoria', 'estado', 'organizacion', 'coordinador', 'direccion', 'habilitado',
        ]
        labels = {
            'nombre': 'Nombre de la actividad',
            'descripcion': 'Descripción',
            'fecha_inicio': 'Fecha y hora de inicio',
            'fecha_termino': 'Fecha y hora de término',
            'cupos': 'Cupos de voluntarios',
            'categoria': 'Categoría',
            'estado': 'Estado',
            'organizacion': 'Organización',
            'coordinador': 'Coordinador responsable',
            'direccion': 'Dirección',
            'habilitado': 'Registro habilitado',
        }
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Jornada de limpieza comunitaria',
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Detalles, punto de encuentro y materiales...',
            }),
            'fecha_inicio': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={'type': 'datetime-local', 'class': 'form-control'},
            ),
            'fecha_termino': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={'type': 'datetime-local', 'class': 'form-control'},
            ),
            'cupos': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'placeholder': 'Ej: 20',
            }),
            'categoria': forms.Select(attrs={'class': 'form-select'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'organizacion': forms.Select(attrs={'class': 'form-select'}),
            'coordinador': forms.Select(attrs={'class': 'form-select'}),
            'direccion': forms.Select(attrs={'class': 'form-select'}),
            'habilitado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['fecha_inicio'].input_formats = ['%Y-%m-%dT%H:%M']
        self.fields['fecha_termino'].input_formats = ['%Y-%m-%dT%H:%M']

    def clean(self):
        cleaned_data = super().clean()
        inicio = cleaned_data.get('fecha_inicio')
        termino = cleaned_data.get('fecha_termino')
        if inicio and termino and termino < inicio:
            self.add_error(
                'fecha_termino',
                'La fecha de término no puede ser anterior a la fecha de inicio.',
            )
        return cleaned_data


class InscripcionForm(forms.ModelForm):
    class Meta:
        model = Inscripcion
        fields = [
            'voluntario', 'actividad', 'asistio',
            'horas_aportadas', 'observacion', 'habilitado',
        ]
        labels = {
            'voluntario': 'Voluntario',
            'actividad': 'Actividad',
            'asistio': 'Confirmar asistencia',
            'horas_aportadas': 'Horas aportadas',
            'observacion': 'Observación',
            'habilitado': 'Registro habilitado',
        }
        widgets = {
            'voluntario': forms.Select(attrs={'class': 'form-select'}),
            'actividad': forms.Select(attrs={'class': 'form-select'}),
            'asistio': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'horas_aportadas': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'placeholder': '0',
            }),
            'observacion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Notas de asistencia o desempeño (opcional)...',
            }),
            'habilitado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        actividad = cleaned_data.get('actividad')
        if actividad:
            inscritos_actuales = Inscripcion.objects.filter(
                actividad=actividad,
                habilitado=True,
            ).exclude(pk=self.instance.pk).count()
            if inscritos_actuales >= actividad.cupos:
                raise ValidationError(
                    f'La actividad "{actividad.nombre}" ya alcanzó su límite de {actividad.cupos} cupos.'
                )
        return cleaned_data


class GrupoForm(forms.ModelForm):
    """Permite definir los permisos de un grupo y qué usuarios pertenecen a él."""
    permissions = forms.ModelMultipleChoiceField(
        label='Permisos',
        queryset=Permission.objects.filter(
            content_type__app_label__in=['voluntariado_app', 'auth'],
        ).select_related('content_type'),
        required=False,
        widget=forms.SelectMultiple(attrs={'class': 'form-select', 'size': 12}),
        help_text='Ctrl + clic para seleccionar varios.',
    )
    usuarios = forms.ModelMultipleChoiceField(
        label='Usuarios del grupo',
        queryset=User.objects.order_by('username'),
        required=False,
        widget=forms.SelectMultiple(attrs={'class': 'form-select', 'size': 6}),
    )

    class Meta:
        model = Group
        fields = ['name', 'permissions']
        labels = {'name': 'Nombre del grupo'}
        widgets = {'name': forms.TextInput(attrs={'class': 'form-control'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['usuarios'].initial = self.instance.user_set.all()

    def _save_m2m(self):
        super()._save_m2m()
        self.instance.user_set.set(self.cleaned_data['usuarios'])
