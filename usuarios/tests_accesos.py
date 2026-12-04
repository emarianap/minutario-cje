"""Regresiones de administración, permisos, sesiones y conservación de datos."""
import importlib
import json
from datetime import date
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from django.core.management import call_command
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import Client, TestCase, TransactionTestCase, override_settings
from django.urls import reverse
from .models import Usuario
from .forms.UsuarioForm import UsuarioForm
from .accesos import areas_usuario, inicio_usuario, MINUTARIOS


class AccesosTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = cls.make_user('admin', [key for key, label in MINUTARIOS], 'general')
        cls.mariana = cls.make_user('mpazos', ['general', 'da'], 'general')
        cls.normal = cls.make_user('prueba', ['da'], 'da')

    @classmethod
    def make_user(cls, name, areas, first):
        user = Usuario(username=name, minutarios=areas, minutario_inicio=first)
        user.set_password('ClaveDePrueba1!'); user.save(); return user

    def auth(self, usuario=None, client=None):
        client = client or self.client
        session = client.session
        user = usuario or self.mariana
        session.update({'uid':user.pk, 'uname':user.username, 'areas':['general','da','ut','lab','cesdtys']})
        session.save(); return client

    def data(self, **extra):
        value = {'username':'nuevo','password':'ClaveNueva1!','is_active':'on','minutarios':['da','ut'],'minutario_inicio':'ut'}
        value.update(extra); return value

    def test_mpazos_y_admin_abren_administracion(self):
        for admin in [self.mariana, self.admin]:
            with self.subTest(user=admin.username):
                self.auth(admin)
                for route in ['listar','crear']:
                    self.assertEqual(self.client.get(reverse('usuarios:'+route)).status_code,200)

    def test_menu_muestra_usuarios_solo_administradores(self):
        for user,expected in [(self.mariana,True),(self.admin,True),(self.normal,False)]:
            self.auth(user)
            html=self.client.get(reverse('minutarioDA')).content.decode()
            self.assertEqual('href="/usuarios/"' in html, expected)

    def test_sin_sesion_redirige_acceso(self):
        self.assertRedirects(self.client.get(reverse('usuarios:listar')),reverse('login:login'))

    def test_usuario_normal_no_puede_administrar_por_url(self):
        self.auth(self.normal)
        for method,route in [('get','listar'),('get','crear'),('post','crear'),('get','editar'),('post','editar'),('get','eliminar'),('post','eliminar')]:
            with self.subTest(method=method,route=route):
                url=reverse('usuarios:'+route,kwargs={'pk':self.mariana.pk} if route in ['editar','eliminar'] else None)
                self.assertEqual(getattr(self.client,method)(url,self.data()).status_code,403)

    def test_nombre_falso_en_sesion_no_otorga_administracion(self):
        self.auth(self.normal); s=self.client.session;s['uname']='mpazos';s.save()
        self.assertEqual(self.client.get(reverse('usuarios:listar')).status_code,403)
        self.assertEqual(self.client.session['uname'],'prueba')

    def test_crear_usuario_guarda_accesos_contrasena_e_inicio(self):
        self.auth();response=self.client.post(reverse('usuarios:crear'),self.data())
        self.assertRedirects(response,reverse('usuarios:listar'))
        user=Usuario.objects.get(username='nuevo')
        self.assertEqual(set(user.minutarios),{'da','ut'});self.assertEqual(user.minutario_inicio,'ut')
        self.assertTrue(user.check_password('ClaveNueva1!'));self.assertNotEqual(user.password,'ClaveNueva1!')
        client=Client();self.assertRedirects(client.post(reverse('login:login'),{'username':'nuevo','password':'ClaveNueva1!'}),reverse('minutarioUT'))

    def test_inicio_debe_estar_permitido(self):
        form=UsuarioForm(self.data(minutario_inicio='general'))
        self.assertFalse(form.is_valid());self.assertIn('minutario_inicio',form.errors)
        self.assertFalse(Usuario.objects.filter(username='nuevo').exists())

    def test_requiere_al_menos_un_minutario(self):
        form=UsuarioForm(self.data(minutarios=[]));self.assertFalse(form.is_valid());self.assertIn('minutarios',form.errors)

    def test_rechaza_clave_de_minutario_inventada(self):
        self.assertFalse(UsuarioForm(self.data(minutarios=['inventado'],minutario_inicio='inventado')).is_valid())

    def test_usuario_duplicado_sin_distinguir_mayusculas(self):
        form=UsuarioForm(self.data(username='PRUEBA'));self.assertFalse(form.is_valid());self.assertIn('username',form.errors)

    def test_nombres_admin_reservados(self):
        for name in ['MPAZOS','Admin']:
            form=UsuarioForm(self.data(username=name));self.assertFalse(form.is_valid());self.assertIn('username',form.errors)

    def test_nueva_cuenta_requiere_contrasena(self):
        form=UsuarioForm(self.data(password=''));self.assertFalse(form.is_valid());self.assertIn('password',form.errors)

    def test_validacion_contrasena_unicode(self):
        form=UsuarioForm(self.data(password='é'*40));self.assertFalse(form.is_valid());self.assertIn('password',form.errors)

    def test_editar_accesos_conserva_contrasena_y_nombre(self):
        self.auth();previous=self.normal.password
        data=self.data(username='cambiado',password='',minutarios=['general','ut'],minutario_inicio='general')
        response=self.client.post(reverse('usuarios:editar',args=[self.normal.pk]),data)
        self.assertRedirects(response,reverse('usuarios:listar'));self.normal.refresh_from_db()
        self.assertEqual(self.normal.username,'prueba');self.assertEqual(self.normal.password,previous)
        self.assertEqual(self.normal.minutarios,['general','ut']);self.assertEqual(self.normal.minutario_inicio,'general')

    def test_editar_puede_cambiar_contrasena(self):
        self.auth();self.client.post(reverse('usuarios:editar',args=[self.normal.pk]),self.data(password='OtraClave1!'))
        self.normal.refresh_from_db();self.assertTrue(self.normal.check_password('OtraClave1!'));self.assertFalse(self.normal.check_password('ClaveDePrueba1!'))

    def test_mpazos_empieza_general_y_puede_elegir_otro_inicio(self):
        response=self.client.post(reverse('login:login'),{'username':'mpazos','password':'ClaveDePrueba1!'})
        self.assertRedirects(response,reverse('minutario'))
        self.mariana.minutario_inicio='da';self.mariana.save(update_fields=['minutario_inicio'])
        response=self.client.post(reverse('login:login'),{'username':'mpazos','password':'ClaveDePrueba1!'})
        self.assertRedirects(response,reverse('minutarioDA'))

    def test_inicio_para_los_cinco_minutarios(self):
        routes={'general':'minutario','da':'minutarioDA','lab':'minutarioLAB','ut':'minutarioUT','cesdtys':'minutarioCESDTyS'}
        for key,route in routes.items():
            with self.subTest(area=key):
                user=self.make_user('solo_'+key,[key],key)
                client=Client();response=client.post(reverse('login:login'),{'username':user.username,'password':'ClaveDePrueba1!'})
                self.assertRedirects(response,reverse(route))
                html=client.get(reverse(route)).content.decode()
                self.assertNotIn('href="/usuarios/"',html)
                for other_key,other in routes.items():
                    if other_key!=key:self.assertRedirects(client.get(reverse(other)),reverse(route))

    def test_general_restringe_listar_crear_detalle_y_mutaciones(self):
        self.auth(self.normal)
        for route in ['minutario','nuevaminuta','detalle_minuta','editar_minuta','cancelar_minuta','reactivar_minuta','eliminar_ultima_minuta']:
            with self.subTest(route=route):
                kwargs=None if route in ['minutario','nuevaminuta'] else {'id':99999}
                url=reverse(route,kwargs=kwargs)
                self.assertRedirects(self.client.post(url),reverse('minutarioDA'))

    def test_area_revocada_se_aplica_a_sesion_abierta(self):
        self.auth(self.normal);self.assertEqual(self.client.get(reverse('minutarioDA')).status_code,200)
        Usuario.objects.filter(pk=self.normal.pk).update(minutarios=['ut'],minutario_inicio='ut')
        self.assertRedirects(self.client.get(reverse('minutarioDA')),reverse('minutarioUT'))
        self.assertEqual(self.client.session['areas'],['ut']);self.assertEqual(self.client.session['area'],'ut')

    def test_cuenta_deshabilitada_cierra_sesion(self):
        self.auth(self.normal);Usuario.objects.filter(pk=self.normal.pk).update(is_active=False)
        self.assertRedirects(self.client.get(reverse('minutarioDA')),reverse('login:login'))
        self.assertNotIn('uid',self.client.session)

    def test_deshabilitado_no_inicia_sesion(self):
        Usuario.objects.filter(pk=self.normal.pk).update(is_active=False)
        response=self.client.post(reverse('login:login'),{'username':'prueba','password':'ClaveDePrueba1!'})
        self.assertContains(response,'Usuario o contraseña incorrectos.');self.assertNotIn('uid',self.client.session)

    def test_eliminar_cuenta_no_elimina_sus_oficios_ni_contadores(self):
        from minutario.models import Minuta,MinutaSerie
        minuta=Minuta.objects.create(numero_oficio='CJE/001/2026',tipo_oficio='Oficio',fecha=date(2026,12,4),enviado_a='Destino',dependencia='Área',elaboro='prueba',asunto='Histórico')
        MinutaSerie.objects.create(year=2026,seq=1)
        external=self.auth(self.normal,Client());self.auth()
        response=self.client.post(reverse('usuarios:eliminar',args=[self.normal.pk]),{'confirmar_eliminacion':'si'})
        self.assertRedirects(response,reverse('usuarios:listar'));self.assertFalse(Usuario.objects.filter(pk=self.normal.pk).exists())
        self.assertEqual(Minuta.objects.get(pk=minuta.pk).elaboro,'prueba');self.assertEqual(MinutaSerie.objects.get(year=2026).seq,1)
        self.assertRedirects(external.get(reverse('minutarioDA')),reverse('login:login'))

    def test_eliminar_requiere_post_y_confirmacion(self):
        self.auth();url=reverse('usuarios:eliminar',args=[self.normal.pk])
        self.assertEqual(self.client.get(url).status_code,200);self.assertTrue(Usuario.objects.filter(pk=self.normal.pk).exists())
        self.assertContains(self.client.post(url), 'Confirma que deseas eliminar esta cuenta.')
        self.assertTrue(Usuario.objects.filter(pk=self.normal.pk).exists())

    def test_no_se_eliminan_cuentas_de_administracion(self):
        self.auth()
        for user in [self.admin,self.mariana]:
            response=self.client.post(reverse('usuarios:eliminar',args=[user.pk]),{'confirmar_eliminacion':'si'})
            self.assertRedirects(response,reverse('usuarios:listar'));self.assertTrue(Usuario.objects.filter(pk=user.pk).exists())

    def test_admin_permanece_habilitado(self):
        self.auth();data=self.data(username='mpazos',password='',minutarios=['general','da'],minutario_inicio='general');data.pop('is_active')
        self.client.post(reverse('usuarios:editar',args=[self.mariana.pk]),data)
        self.mariana.refresh_from_db();self.assertTrue(self.mariana.is_active)

    def test_admin_no_pierde_accesos_globales(self):
        form=UsuarioForm(self.data(username='admin',password='',minutarios=['general'],minutario_inicio='general'),instance=self.admin)
        self.assertFalse(form.is_valid());self.assertIn('minutarios',form.errors)

    def test_acl_anterior_no_reotorga_area_revocada(self):
        self.assertEqual(areas_usuario(self.normal),{'da'})
        self.normal.minutarios=['ut'];self.normal.save(update_fields=['minutarios'])
        with override_settings(AREA_ACL={'da':['prueba']}):self.assertEqual(areas_usuario(self.normal),{'ut'})

    def test_compatibilidad_cuentas_anteriores_sin_configuracion(self):
        user=self.make_user('legacy_da',None,'')
        with override_settings(AREA_ACL={'da':['legacy_da']}):
            self.assertEqual(areas_usuario(user),{'general','da'});self.assertEqual(inicio_usuario(user),'da')

    def test_configuracion_inconsistente_no_abre_area_no_permitida(self):
        self.normal.minutario_inicio='ut';self.assertEqual(inicio_usuario(self.normal),'da')
        self.normal.minutarios=[];self.assertIsNone(inicio_usuario(self.normal))

    def test_cuenta_sin_areas_no_causa_bucle(self):
        self.normal.minutarios=[];self.normal.save(update_fields=['minutarios']);self.auth(self.normal)
        self.assertEqual(self.client.get(reverse('minutarioDA')).status_code,403)

    def test_creacion_y_eliminacion_protegen_csrf(self):
        client=self.auth(client=Client(enforce_csrf_checks=True))
        self.assertEqual(client.post(reverse('usuarios:crear'),self.data()).status_code,403)
        self.assertEqual(client.post(reverse('usuarios:eliminar',args=[self.normal.pk]),{'confirmar_eliminacion':'si'}).status_code,403)

    def test_lista_muestra_accesos_e_inicio(self):
        self.auth();response=self.client.get(reverse('usuarios:listar'),{'q':'prueba'})
        self.assertContains(response,'Minutarios permitidos');self.assertContains(response,'DA');self.assertContains(response,'prueba')
        self.assertNotContains(response,self.normal.password)

    def test_formulario_muestra_accesos_y_valores_actuales(self):
        self.auth();response=self.client.get(reverse('usuarios:editar',args=[self.normal.pk]))
        self.assertContains(response,'Minutario de inicio');self.assertContains(response,'value="da" selected')
        self.assertRegex(response.content.decode(), r'<input[^>]*value="da"[^>]* checked');self.assertNotContains(response,self.normal.password)


class ConservacionMigracionTests(TransactionTestCase):
    def test_migrar_conserva_cuentas_hashes_y_acl_local(self):
        executor=MigrationExecutor(connection)
        executor.migrate([('usuarios','0001_initial')])
        old=executor.loader.project_state([('usuarios','0001_initial')]).apps.get_model('usuarios','Usuario')
        old.objects.create(username='mpazos',password='hash-original',is_active=True)
        old.objects.create(username='legacy_da',password='hash-da',is_active=True)
        old.objects.create(username='solo_general',password='hash-general',is_active=False)
        try:
            with TemporaryDirectory() as directory:
                output=StringIO();call_command('respaldar_accesos',destino=directory,stdout=output)
                saved=list(Path(directory).glob('*/usuarios_antes.json'));self.assertEqual(len(saved),1)
                contents=json.loads(saved[0].read_text());self.assertEqual(len(contents['usuarios']),3)
                self.assertEqual({r['password'] for r in contents['usuarios']},{'hash-original','hash-da','hash-general'})
            with override_settings(AREA_ACL={'da':['mpazos','legacy_da']}):
                executor=MigrationExecutor(connection);executor.migrate([('usuarios','0002_accesos_minutarios')])
            self.assertEqual(Usuario.objects.count(),3)
            mariana=Usuario.objects.get(username='mpazos');self.assertEqual(mariana.password,'hash-original');self.assertEqual(mariana.minutario_inicio,'general');self.assertEqual(set(mariana.minutarios),{'general','da'})
            legacy=Usuario.objects.get(username='legacy_da');self.assertEqual(legacy.password,'hash-da');self.assertEqual(legacy.minutario_inicio,'da')
            other=Usuario.objects.get(username='solo_general');self.assertFalse(other.is_active);self.assertEqual(other.minutarios,['general'])
        finally:
            MigrationExecutor(connection).migrate([('usuarios','0002_accesos_minutarios')])
