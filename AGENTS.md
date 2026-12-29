# Reglas de trabajo del proyecto

Estas instrucciones se aplican a todo el repositorio y a cualquier agente que trabaje en él.

## Trabajar en local por defecto

- Revisar, modificar y probar el proyecto en el equipo local.
- Las solicitudes de cambios, correcciones o nuevas funcionalidades autorizan el trabajo local; no autorizan su publicación.
- Al terminar, explicar qué cambió, qué se verificó y qué queda pendiente. Dejar los cambios locales para que Cristian pueda revisarlos.
- Conservar los cambios y archivos existentes del usuario. No incluir credenciales, archivos `.env`, respaldos ni datos privados en commits.

## GitHub requiere autorización explícita

- No subir cambios a GitHub sin autorización explícita de Cristian para los cambios concretos que se van a publicar.
- Esta regla incluye `git push`, crear o actualizar ramas remotas, escribir archivos o commits mediante la API o el conector de GitHub y abrir o actualizar pull requests con cambios.
- No utilizar otra herramienta o mecanismo para eludir esta autorización.
- Antes de solicitar autorización, dejar los cambios preparados y probados localmente y presentar un resumen que permita revisarlos.

## El merge requiere su propia autorización

- No hacer merge a `master` ni a ninguna otra rama remota sin autorización explícita de Cristian.
- Autorizar subir una rama o abrir un pull request no equivale a autorizar su merge.
- No activar auto-merge, programar una fusión ni escribir directamente en `master` para evitar la revisión.
- Cristian puede autorizar la subida y el merge juntos si lo indica expresamente.

## Producción y despliegues

- El repositorio tiene un despliegue automático a Hostinger al actualizar `master`, si las pruebas pasan y el despliegue está habilitado. Indicar este efecto al presentar un merge para autorización.
- No desplegar manualmente, ejecutar workflows de despliegue ni modificar el VPS, la base de producción, DNS o secretos remotos sin autorización explícita para esa operación.
- No desactivar ni modificar la automatización existente como parte de una tarea local, salvo que Cristian lo autorice.
- Las pruebas de desarrollo deben usar el entorno local o una base de pruebas, nunca modificar datos de producción.

## Alcance de las autorizaciones

- Una autorización corresponde a los cambios y operaciones indicados; no es un permiso permanente para futuras tareas.
- Los permisos técnicos de herramientas, acceso SSH o credenciales disponibles no sustituyen la autorización del usuario.
- Las subidas, merges y despliegues autorizados en conversaciones anteriores no autorizan nuevas publicaciones.
- Si la autorización de publicación o merge no es clara, continuar con el trabajo local y pedir aclaración antes de ejecutar esa operación remota.
