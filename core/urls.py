"""
Configuración de URLs del proyecto core.

Aquí solo se define la ruta al panel de administración y se delega
(mediante include) todo el resto de rutas del sitio a voluntariado_app,
que es la aplicación particular de este proyecto. Entre esas rutas está
la API REST, disponible bajo /api/.
"""
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path, include
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework.permissions import AllowAny

vista_esquema = get_schema_view(
    openapi.Info(
        title='API Voluntariado Comunitario',
        default_version='v1',
        description=(
            'API REST de la Plataforma de Voluntariados y Actividades Comunitarias.\n\n'
            '**Autenticación:** sesión de Django. Inicie sesión en `/login/`.\n\n'
            '**Autorización:** permisos por modelo (`view`, `add`, `change`, `delete`). '
            'Sin sesión o sin el permiso, la API responde `403 Forbidden`.'
        ),
        contact=openapi.Contact(name='Ignacio Acuña', url='https://github.com/Ignacioacunap'),
    ),
    public=True,                    # documenta todos los endpoints
    permission_classes=[AllowAny],  # la documentación es pública; los datos no
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(redirect_authenticated_user=True), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('swagger/', vista_esquema.with_ui('swagger', cache_timeout=0), name='swagger'),
    path('redoc/', vista_esquema.with_ui('redoc', cache_timeout=0), name='redoc'),
    path('', include('voluntariado_app.urls')),
]

# Handler del error 404: le indicamos a Django que use nuestra propia
# vista en vez de la página de error genérica.
handler404 = 'voluntariado_app.views.error_404'
