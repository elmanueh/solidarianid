# Modernización de dependencias

Rama: `chore/dependency-modernization`. Actualizado el 13/12/2026.

## Criterios

- Versiones directas exactas y lockfiles coherentes. Actualizar conjuntamente las dependencias de un mismo ecosistema.
- Revisar notas de versión, requisitos de Node.js, dependencias pares y uso real antes de migrar. No forzar versiones incompatibles.
- Validar formato, lint, compilación, tests existentes y contenedores afectados; ampliar E2E según el riesgo. No incorporar tests permanentes nuevos sin autorización.
- Priorizar el registro oficial de Shadcn. Documentar las adaptaciones necesarias y revisar su sustitución en actualizaciones futuras.
- Mantener copias de las imágenes anteriores; no modificar volúmenes ni actualizar servidores de datos en bloques de librerías.
- Solicitar validación manual antes de cada commit. No hacer push sin autorización.

## Registro de iteraciones

Los hallazgos de Trivy corresponden a los lockfiles completos (incluidas dependencias de desarrollo), comparados con la misma base de vulnerabilidades. No equivalen a vulnerabilidades únicas explotables.

| Bloque  | Commit    | Resultado                                                      | Hallazgos |
| ------- | --------- | -------------------------------------------------------------- | --------: |
| Inicial | —         | Auditoría de referencia                                        |       431 |
| 001     | 89d7049b  | Versiones exactas                                              |       431 |
| 002     | f81ac1b8  | Node.js 24.24.0, npm 11.21.3, pnpm 11.0.8                      |       431 |
| 003A    | 7a546db9  | Next.js 16.4.6 y React 19.3.1                                  |       386 |
| 003B    | 266f0dbf  | ESLint de Next y hooks                                         |       386 |
| 004     | d30a8f54  | NestJS 11.2.12                                                 |       371 |
| 005     | 84936c0b  | express-handlebars 9.0.6; eliminar hbs                         |       346 |
| 006     | 0c30248a  | Mongoose 9.13.4 y driver 7.9.1                                 |       333 |
| 007     | d5bc4b2a  | gRPC 1.14.7, proto-loader 0.8.1, ts-proto 2.24.3 y protoc 37.0 |       314 |
| 008     | Pendiente | TypeORM 0.3.31, pg 8.23.1 y adaptador 11.0.3                   |       312 |

## Oportunidades pendientes

| Área                     | Trabajo propuesto                                                                                                                                                                              |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Next.js                  | Evaluar prefetch, Cache Components, límites de error y tamaño de bundles, preservando la autorización por petición.                                                                            |
| React / Shadcn           | Revisar las implementaciones oficiales de Carousel y useIsMobile antes de sustituir las adaptaciones con useSyncExternalStore. Revisar manejo de errores de localStorage y paginación Dexie.   |
| NestJS                   | Evaluar migración a 12 y compatibilidad de adaptadores; cierre ordenado de servicios, configuración de Kafka/gRPC.                                                                             |
| Handlebars               | Auditar el origen del HTML de gráficos en metrics.hbs antes de modificar su renderizado sin escapado; versión 10 requiere Node 26.14 o superior.                                               |
| Mongoose                 | Revisar sanitizeFilter/sanitizeProjection, operaciones masivas y cascadas. Retirar runtimeAdapters de tests cuando se resuelva NODE-7832.                                                      |
| gRPC                     | Revisar representación oneof entre proto-loader y tipos generados, códigos de estado (actualmente error de límite devuelve UNKNOWN), deadlines y reintentos.                                   |
| TypeORM                  | Evaluar versión 1.x con adaptador compatible; revisar criterios nulos/undefined también en lecturas, operaciones masivas y uso de returning. Mantener migraciones y esquemas actuales.         |
| PostgreSQL               | Evaluar tiempos de espera y tamaño del pool; revisar SSL y configuración SCRAM en el entorno de despliegue. No activar pipelining sin verificar compatibilidad con TypeORM.                    |
| GraphQL / Swagger        | Resolver conflicto previo de Apollo Server 5 con GraphQL Playground; sustituir imports internos de Swagger por su API pública.                                                                 |
| Dependencias transitivas | Revisar uuid, glob, qs y consumidores que mantienen versiones vulnerables; evitar overrides incompatibles.                                                                                     |
| Infraestructura          | Actualizar servidores MongoDB/PostgreSQL y demás imágenes en un bloque independiente, con estrategia de migración y copias de seguridad. Revisar minimización de imágenes y configuración AWS. |

## Validación de 008

- Formato, ESLint, compilación de las tres aplicaciones: correctos.
- 330 tests unitarios y 44 E2E existentes de repositorios Communities y Users superados. No se añadieron tests.
- Tres imágenes backend reconstruidas y contenedores recreados; Admin healthy, sin reinicios.
- Consultas SELECT 1 correctas desde Users y Communities contra sus bases configuradas; RPC de resúmenes y ranking correctas, límite inválido rechazado. HTTP, Swagger y GraphQL correctos.
- PostgreSQL Server 16.16 permanece sin actualización ni recreación; no se introdujeron cambios en entidades ni archivos de migraciones.
- Trivy: 312 hallazgos (4 críticos, 142 altos, 142 medios, 24 bajos), sin nuevos pares paquete/aviso frente a 007. Imagen Admin: 171 hallazgos frente a 193 en 006 (007 no escaneada), sin nuevos pares.
- Pendiente de validación manual, suite E2E completa y comprobación específica de migraciones en base nueva. No se modificó configuración de producción para aprovechar APIs nuevas.
