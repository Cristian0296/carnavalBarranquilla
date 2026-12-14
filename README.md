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
| Fotos y archivos subidos | `/srv/carnaval-data/media/`, enlazado desde `boleteria/media/` |
| Claves y contrasenas | `/srv/carnaval-data/.env`, enlazado desde `boleteria/.env` |
| Copias de seguridad | `/srv/backups/carnaval/`; la copia fuera del VPS queda pendiente |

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

El workflow `.github/workflows/deploy.yml` comprueba el checkout y las migraciones en
pull requests. Al actualizar `master`, repite las comprobaciones y despliega si la
variable del repositorio `DEPLOY_ENABLED` es `true`. Requiere la variable `VPS_HOST` y
los secretos `HOSTINGER_SSH_KEY` y `HOSTINGER_KNOWN_HOSTS` del entorno `production`.
Las acciones estan fijadas a commits concretos. La clave permite ejecutar unicamente
el script de despliegue con el SHA del commit probado; el servidor exige que coincida
con el `master` actual. No se ejecutan pruebas contra la base de produccion.

Antes de cada actualizacion se respaldan la base, los archivos subidos y las variables
privadas. Si falla un paso, el despliegue se detiene y GitHub lo indica; no se restauran
bases automaticamente. Las migraciones deben ser compatibles con el codigo anterior
durante el breve intervalo antes de reiniciar el servicio.

## Estado de preparacion del servidor

El nuevo VPS Ubuntu 24.04 utiliza `/srv/carnavalBarranquilla` y el servicio
`gunicorn-carnaval`. La aplicacion corre como `deploy`; PostgreSQL y Gunicorn solo
escuchan localmente. Nginx sirve HTTPS, estaticos y archivos subidos.

Se inicializo una base nueva con un administrador, sin importar usuarios, eventos,
productos ni pedidos locales. `deploy/bootstrap.py` es para la primera instalacion
en un servidor vacio; no volver a ejecutarlo despues de configurar certificados.
Las actualizaciones usan `deploy/update.sh`, instalado como comando propiedad de root.
`deploy/install_automation.py` instala los comandos, la clave restringida y el respaldo
diario (aproximadamente a las 03:00 de Colombia).

Los respaldos se conservan en el mismo VPS y no se eliminan automaticamente. Hay que
vigilar el espacio disponible y configurar una copia externa antes de operar ventas.
Solo los directorios con el marcador `COMPLETE` contienen un respaldo terminado.

Configurar el dominio y HTTPS, `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS` y
`DJANGO_CSRF_TRUSTED_ORIGINS` para el dominio definitivo, y revisar
`python manage.py check --deploy` antes de publicar.

Con Nginx configurado para sobrescribir `X-Forwarded-Proto`, usar `DJANGO_TRUST_PROXY=1`.
En produccion Django activa por defecto redireccion HTTPS y cookies seguras. Configurar
`DJANGO_SECURE_HSTS_SECONDS=3600` inicialmente. No activar HSTS para todos los
subdominios ni preload sin comprobar antes los otros servicios del dominio.

## Verificacion local del checkout

Desde `boleteria/`, con Python y las dependencias instaladas y PostgreSQL disponible:

```sh
python manage.py check
python manage.py test core.tests.CheckoutFlowTests
python manage.py runserver 127.0.0.1:8000
```

Las pruebas usan una base de pruebas separada. Usar credenciales locales al ejecutarlas.
En Windows, Gunicorn no se usa: es el servidor de produccion para Linux.
