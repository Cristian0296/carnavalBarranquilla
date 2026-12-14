# Carnaval de Barranquilla ATL

Aplicacion Django con eventos, productos, carrito, usuarios y boletas QR. Usa PostgreSQL.

## Publicar antes de activar pagos

En el archivo privado `boleteria/.env` del servidor:

```dotenv
PAYMENTS_ENABLED=0
```

Es el valor predeterminado. Permite consultar el sitio y guardar el carrito, pero bloquea
el inicio de pagos y evita crear ordenes desde el checkout. La pantalla indica que los
pagos estaran disponibles proximamente. No es necesario configurar Stripe para publicar.

Cuando la cuenta este lista, configurar `STRIPE_SECRET_KEY`, `STRIPE_PUBLISHABLE_KEY`,
`STRIPE_WEBHOOK_SECRET` y `STRIPE_CURRENCY`, probar la compra y la confirmacion mediante
webhook en un entorno de pruebas y despues establecer `PAYMENTS_ENABLED=1` en produccion.
Reiniciar Django despues de cambiar las variables. Los webhooks firmados siguen
procesandose aunque se desactive el inicio de nuevas compras, para poder completar pagos
que ya estaban en curso.

## Donde se guarda cada cosa

| Componente | Ubicacion prevista |
| --- | --- |
| Codigo y migraciones | Repositorio GitHub |
| Aplicacion Django | VPS de Hostinger |
| Usuarios, eventos, pedidos y boletas | PostgreSQL en el VPS, accesible solo desde el servidor |
| Fotos y archivos subidos | Directorio persistente `boleteria/media/` del VPS |
| Claves y contrasenas | Archivo privado `.env` del VPS |
| Copias de seguridad | Base y media, con una copia fuera del VPS |

GitHub no contiene la base de datos ni las imagenes subidas. Las actualizaciones del
codigo deben conservar ambos. Las migraciones pueden modificar o eliminar datos;
se deben revisar y respaldar antes de aplicarlas.

## Flujo de cambios

1. Crear una rama para cada cambio desde `master`.
2. Probar el cambio localmente y abrir un pull request hacia `master`.
3. Revisar el diff y las pruebas; hacer merge cuando este listo.
4. Desplegar el commit aprobado en el VPS: respaldar datos, actualizar codigo y
   dependencias, revisar/aplicar migraciones, recopilar estaticos y reiniciar el servicio.
5. Comprobar la portada, inicio de sesion y paginas modificadas.

Hacer merge no despliega por si solo. Se puede automatizar el paso 4 con GitHub Actions
cuando esten confirmados el VPS, el acceso SSH, las rutas y el servicio de produccion.
Las credenciales del despliegue van en los secretos del entorno de GitHub.

## Estado de preparacion del servidor

La instalacion anterior utilizaba `/srv/carnavalBarranquilla` y el servicio
`gunicorn-carnaval`. Estas referencias son historicas: comprobar el servidor actual
antes de usarlas. El dominio por si solo no aloja la aplicacion.

Antes de la primera publicacion hay que confirmar si existe una base anterior que se
deba recuperar, o si se importaran los datos locales. No importar una copia local sobre
una base existente sin revisar su contenido. Transferir tambien `media/` si se usan
los datos locales. Conservar las claves originales necesarias para validar los QR.

Configurar el dominio y HTTPS, `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS` y
`DJANGO_CSRF_TRUSTED_ORIGINS` para el dominio definitivo, y revisar
`python manage.py check --deploy` antes de publicar.

## Verificacion local del checkout

Desde `boleteria/`, con Python y las dependencias instaladas y PostgreSQL disponible:

```sh
python manage.py check
python manage.py test core.tests.CheckoutFlowTests
python manage.py runserver 127.0.0.1:8000
```

Las pruebas usan una base de pruebas separada. Usar credenciales locales al ejecutarlas.
En Windows, Gunicorn no se usa: es el servidor de produccion para Linux.
