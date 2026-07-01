# Contributing

Guía de colaboración y mantenimiento del proyecto Minutario CJE.

---

## Flujo de ramas

El proyecto utiliza el siguiente flujo:

main
¦
develop
¦
feature/nombre-funcionalidad

---

## Reglas de trabajo

- No trabajar directamente sobre main.
- No trabajar directamente sobre develop para nuevas funcionalidades.
- Cada cambio debe desarrollarse en una rama feature.
- Cada rama feature debe salir desde develop.
- Al terminar una funcionalidad, se integra primero a develop.
- Después de validar, se integra a main.
- Cada versión estable debe tener tag y release.

---

## Convención de commits

Este proyecto utiliza Conventional Commits.

Ejemplos:

- feat: add edit button for minutes
- fix: correct excel export filters
- docs: update roadmap
- chore: clean repository ignored files
- build: update waitress service configuration
- refactor: simplify minute filtering

---

## Versionado

Este proyecto utiliza Semantic Versioning.

Formato:

MAJOR.MINOR.PATCH

Ejemplos:

- 1.0.0
- 1.1.0
- 1.1.1
- 2.0.0

---

## Criterios de versión

PATCH:
Correcciones pequeñas sin agregar funcionalidad.

MINOR:
Nueva funcionalidad compatible con la versión actual.

MAJOR:
Cambios grandes o incompatibles.

