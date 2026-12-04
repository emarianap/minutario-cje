# Administración de usuarios y accesos

Desde el menú de perfil, las cuentas `mpazos` y `admin` pueden abrir **Usuarios**.

- Crear una cuenta con usuario, contraseña y uno o varios minutarios permitidos.
- Elegir el minutario que se abrirá al iniciar sesión. Debe ser uno de los marcados.
- Editar accesos y el inicio de una cuenta existente. Dejar vacía la contraseña la conserva.
- Deshabilitar una cuenta para impedir su acceso sin eliminarla.
- Eliminar una cuenta confirmando la operación. Sus oficios, autores históricos y contadores se conservan.

El nombre de una cuenta existente se mantiene para preservar la identificación histórica. Las cuentas de administración no se pueden eliminar ni deshabilitar desde este formulario. La cuenta `admin` conserva el acceso global de compatibilidad; se puede elegir su minutario de inicio.

Los permisos se comprueban desde la base de datos en cada petición autenticada. Quitar un acceso se aplica a la siguiente petición, incluso con una sesión abierta. Una cuenta eliminada o deshabilitada pierde su sesión en la siguiente petición. Esto cubre listados, exportaciones, creación, detalle y acciones administrativas, incluido el General.

## Actualización del servidor

1. Guardar una referencia Git del código actual y actualizar mediante `git pull --ff-only` en la rama de despliegue.
2. Ejecutar `python manage.py check`.
3. Ejecutar `python manage.py respaldar_accesos`. Crea y verifica una copia local de usuarios (incluidos sus hashes) y de `AREA_ACL`, con SHA-256. Si falla, detener la actualización y compartir el error. No compartir el JSON: contiene datos de autenticación.
4. Ejecutar `python manage.py migrate usuarios --noinput`. Se aplica `usuarios.0002_accesos_minutarios`; no se deben ejecutar migraciones de otras áreas para esta actualización.
5. Ejecutar `python manage.py check` y `python manage.py collectstatic --noinput`.
6. Reiniciar únicamente el servicio `Minutero` y comprobar su respuesta HTTP. Recargar el navegador para obtener los nuevos recursos.

La migración conserva las cuentas, hashes, estados y accesos anteriores: General era común y las áreas adicionales proceden del `AREA_ACL` local del servidor. `mpazos` conserva General como inicio inicial. Las demás cuentas mantienen la prioridad anterior DA, UT, LAB, CESDTyS, General. La cuenta `admin` empieza en General y tiene Usuarios disponible en su menú.

Después, los cambios realizados en Usuarios son la fuente de verdad. No es necesario editar `settings.py` para crear cuentas o cambiar sus accesos. Las filas antiguas con `minutarios=NULL` conservan compatibilidad con `AREA_ACL`; un listado vacío explícito no recupera permisos antiguos.

Si falla la migración, no reiniciar el servicio: compartir la salida antes de continuar. No usar `--fake`, restablecer contadores ni eliminar migraciones. Una reversión de datos requiere revisar primero el respaldo local y los cambios posteriores.

## Validación

`python manage.py test usuarios.tests_accesos`

Cubre autenticación, autorización, accesos a los cinco minutarios, cambios con sesiones abiertas, contraseñas, creación y eliminación, protección de cuentas de administración, CSRF y migración desde el esquema anterior. Debe ejecutarse con una cuenta de base de datos de pruebas que permita crear la base temporal.
