from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse


class SeguridadTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('crear_grupos', verbosity=0)
        cls.consulta = User.objects.create_user('consulta', password='Clave-segura-123')
        cls.consulta.groups.add(Group.objects.get(name='Consulta'))
        cls.sin_grupo = User.objects.create_user('nadie', password='Clave-segura-123')

    def test_anonimo_es_redirigido_al_login(self):
        url = reverse('voluntariado_app:organizacion_list')
        self.assertRedirects(self.client.get(url), f'/login/?next={url}')

    def test_anonimo_no_accede_a_la_api(self):
        self.assertEqual(self.client.get('/api/organizaciones/').status_code, 403)

    def test_login_y_logout(self):
        self.client.post('/login/', {'username': 'consulta', 'password': 'Clave-segura-123'})
        self.assertIn('_auth_user_id', self.client.session)
        self.client.post('/logout/')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_consulta_lee_pero_no_crea(self):
        self.client.force_login(self.consulta)
        self.assertEqual(self.client.get('/organizaciones/').status_code, 200)
        self.assertEqual(self.client.get('/organizaciones/nueva/').status_code, 403)
        self.assertEqual(self.client.get('/api/organizaciones/').status_code, 200)
        self.assertEqual(self.client.post('/api/organizaciones/', {'nombre': 'X'}).status_code, 403)

    def test_usuario_sin_grupo_no_lee(self):
        self.client.force_login(self.sin_grupo)
        self.assertEqual(self.client.get('/organizaciones/').status_code, 403)
        self.assertEqual(self.client.get('/api/organizaciones/').status_code, 403)

    def test_documentacion_disponible(self):
        for url in ('/swagger/', '/redoc/', '/swagger/?format=openapi'):
            self.assertEqual(self.client.get(url).status_code, 200, url)
