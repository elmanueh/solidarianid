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
| 008     | 559b8d3d  | TypeORM 0.3.31, pg 8.23.1 y adaptador 11.0.3                   |       312 |
| 009     | 038c1f36  | Apollo Server 5.5.4, Apollo Client 4.3.11 y GraphQL 16.15.0    |       303 |
| 010     | 4fc8b86c  | Axios 1.22.0, Undici 7.30.5 y SRI en Admin                     |       238 |
| 011     | 0ba6e903  | express-session 1.19.0 y limpieza de autenticación             |       238 |
| 012     | 2bffa930  | Cliente KurrentDB 1.3.3 y bridge 0.2.2                         |       237 |
| 013     | aa5f4147  | Modernización agrupada de frontend                             |       147 |
| 014     | Pendiente | Modernización agrupada de backend                              |       134 |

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
- Validación manual aprobada; pendientes suite E2E completa y comprobación específica de migraciones en base nueva. No se modificó configuración de producción para aprovechar APIs nuevas.

## Validación de 009

- Backend: Apollo Server 5.5.4, Nest GraphQL/Apollo 13.4.5, GraphQL 16.15.0 y graphql-subscriptions 3.1.0; frontend: Apollo Client 4.3.11, GraphQL 16.15.0 y graphql-ws 6.5.0. El backend resuelve graphql-ws 6.2.1.
- Sin cambios en resolvers, esquemas, configuración GraphQL ni tests permanentes. Apollo Server 6 requiere GraphQL 17 y aún no está admitido por el adaptador Nest Apollo; la rama 5 tiene fin de soporte anunciado para el 10/06/2027. Nest GraphQL 14 requiere Nest 12 y elimina Playground; la rama 13 conserva el conflicto previo del peer de Playground con Apollo 5, aunque se utiliza GraphiQL. No se fuerza la resolución.
- Formato, lint, typecheck del frontend y compilación correctos. Se conserva el warning previo de hooks/generics/retrieve-data-custom-hook.ts. Backend: 330 unitarios y 16 E2E existentes de Communities correctos.
- Cuatro imágenes reconstruidas y contenedores recreados; cero reinicios, Admin healthy. HTTP 502 transitorios durante el arranque de Kafka/servicios; comprobación posterior de rutas y Swagger correcta. Frontend standalone conserva las versiones en su manifiesto y empaqueta Apollo en los bundles; no requiere el paquete como módulo independiente en el runner.
- Consulta HTTP con Apollo Client real y consulta por WebSocket con graphql-ws 6.5.0 correctas contra el gateway local. Origen permitido aceptado y origen ajeno rechazado (4403). No se ha comprobado entrega de eventos de suscripción autenticados.
- Trivy: 303 hallazgos (4 críticos, 139 altos, 136 medios, 24 bajos), sin nuevos pares paquete/aviso frente a 008. Imagen Admin: 171 a 162; frontend: 30 sin cambios.
- Validación manual aprobada por el usuario; las comprobaciones automatizadas de notificaciones autenticadas siguen pendientes. Evaluar refetch por eventos de Apollo Client 4.2, tipado de caché de 4.3, limpieza de sesión y adopción de Apollo Server 6/GraphQL 17 cuando el adaptador los admita. Revisar healthchecks/readiness de backend antes de iniciar frontend.

## Validación de 010

- Axios 1.14.0 a 1.22.0 en frontend; dependencias relacionadas follow-redirects 1.16.3 y form-data 4.0.7. Undici 7.24.7 a 7.30.5 en el árbol de desarrollo de Testcontainers; no se fuerza Undici 8 ni se modifica el fetch integrado de Node.
- Admin: las dos plantillas de layout fijan Axios 1.22.0 en unpkg con SRI SHA-384 y crossorigin anonymous. Se verificó que el archivo CDN coincide byte a byte con el instalado por pnpm, que CORS permite la carga y que el HTML de login contiene los atributos. Se mantiene la dependencia del CDN; evaluar servir la biblioteca localmente en un futuro bloque.
- Frontend: corregido el interceptor de recuperación de sesión para rechazar la promesa cuando falla el refresh, en lugar de devolver un error como respuesta exitosa. Cuatro comprobaciones temporales con adaptador en memoria: recuperación correcta, refresh fallido, segundo 401 y login excluido. No se añadieron tests permanentes.
- Formato, lint, typecheck frontend y compilaciones correctos. 330 unitarios y 14 E2E existentes de autenticación Admin superados. Warning previo de hooks intacto.
- Cuatro imágenes reconstruidas, backend listo antes de recrear frontend; todas activas, cero reinicios y Admin healthy. Rutas, Swagger, GraphQL y consulta REST con Axios 1.22.0 correctas; 401 sin sesión rechazado correctamente.
- Trivy: 238 hallazgos (4 críticos, 116 altos, 100 medios, 18 bajos); 65 menos que en 009, sin nuevos pares paquete/aviso. Frontend 118 y backend 120. Imagen Admin 162 y frontend 30, sin cambios ni nuevos pares; el escaneo de imágenes no incluye necesariamente bibliotecas empaquetadas en bundles o servidas por CDN.
- Pendiente de validación manual: login/logout, sesión expirada, actualización de perfil, solicitudes y descarga de PDF del panel Admin. Evaluar coordinación de refresh concurrentes, cancelación, límites y errores de red; revisar versión de Undici integrado con las futuras actualizaciones de Node. Supertest queda para el bloque de testing.

## Validación de 011

- express-session 1.18.2 a 1.19.0, @types/express-session 1.18.2 a 1.19.0 y @types/passport-jwt 4.0.1 a 4.0.2. Eliminados passport-local y sus tipos: no se usan en la autenticación implementada.
- Se mantienen @nestjs/jwt 11.0.2 y @nestjs/passport 11.0.5: son las últimas versiones de sus ramas 11. Las ramas 12 admiten Nest 11 como peer, pero pasan a ESM nativo; se aplaza la transición para verificar conjuntamente Webpack y Jest. bcrypt 6.0.0, passport 0.7.0, passport-jwt 4.0.1, passport-google-oauth20 2.0.0 y cookie-parser 1.4.7 ya están en sus últimas versiones publicadas.
- AuthController importa JsonWebTokenError desde la API pública de @nestjs/jwt, evitando depender directamente de un paquete transitivo no declarado. Se comprobó la identidad de la clase en las imágenes.
- Formato, ESLint y compilación correctos; 330 unitarios, 13 E2E de autenticación Users y 14 E2E de autenticación Admin superados. No se añadieron tests permanentes.
- Tres imágenes backend reconstruidas y contenedores recreados; cero reinicios y Admin healthy. Frontend e infraestructura sin cambios. Rutas, Swagger y GraphQL correctos; acceso sin sesión y refresh ausente/inválido devuelven 401.
- Trivy: 238 hallazgos (4 críticos, 116 altos, 100 medios, 18 bajos), sin nuevos pares paquete/aviso frente a 010. Imagen Admin: 162, sin nuevos pares.
- Oportunidades prioritarias de seguridad de aplicación (no son hallazgos de Trivy ni vulnerabilidades explotadas): eliminar el secreto de sesión predeterminado en producción, revisar almacenamiento de sesiones Admin, vincular cuentas Google por identificador estable del proveedor y verificar estado OAuth y verificación de correo, evitar contraseñas de cuentas OAuth derivadas de datos del perfil, revisar límites de bcrypt por bytes, rotación/revocación de refresh y controles CSRF/rate limiting. Requieren una revisión de diseño y compatibilidad independiente; no se modificaron estos flujos.
- Pendiente: validación manual de login/logout en ambos clientes, renovación de sesión y flujo Google con cuenta real. No se ha realizado una auditoría de seguridad de aplicación completa.

## Validación de 012

- Cliente KurrentDB 1.1.1 a 1.3.3 y bridge 0.1.3 a 0.2.2, incluyendo binarios nativos por plataforma. Eliminada la copia interna de uuid 11.0.3. gRPC 1.14.7 compartido sin cambios. KafkaJS 2.2.4 y RxJS 7.8.2 ya son las últimas versiones estables según npm. Testcontainers se reserva para su bloque propio.
- Notas oficiales v1.1.2 a v1.3.3: reconexión ante cambio de líder, corrección de revisión bigint, correcciones de batchAppend y descubrimiento de capacidades, opción tlsVerifyCert, credenciales bearer y validación atómica entre streams. No se activaron APIs nuevas ni se modificaron repositorios, proyecciones o contratos de eventos.
- Formato, ESLint y compilación correctos. 330 unitarios, 71 E2E existentes de Users y 3 pruebas existentes de integración Kafka Users-Communities superados, con contenedores de prueba independientes (sin variables TEST\_\* externas). No se añadieron tests permanentes.
- Tres imágenes backend reconstruidas y contenedores recreados; cero reinicios y Admin healthy. Frontend, Kafka y KurrentDB mantienen sus contenedores anteriores. Verificadas versiones en ejecución, rutas HTTP, Swagger y GraphQL. Los consumidores Kafka se incorporaron a sus grupos y la proyección Users reanudó desde el checkpoint registrado; sin errores de proyección en los logs recientes revisados.
- Trivy: 237 hallazgos (4 críticos, 116 altos, 99 medios, 18 bajos), uno menos que 011, sin nuevos pares paquete/aviso. Imagen Admin: 161 frente a 162.
- Oportunidades: evaluar escritura atómica por lote y expectedRevision para evitar escrituras parciales y conflictos de concurrencia, idempotencia de eventos y consumidores, persistencia transaccional de proyección/checkpoint, reconexión automática y observabilidad de proyecciones detenidas, cierre ordenado de clientes, y posibles clientes Kafka alternativos solo tras validar integración NestJS. Mantener servidores y volúmenes intactos hasta el bloque de infraestructura.
- Pendiente de validación manual de cambios de perfil, alta de usuarios y propagación de eventos; no se ha inyectado una avería de red ni un cambio de líder en el entorno local.

## Plan agrupado restante

Aprobado por el usuario: 013 frontend completo; 014 backend restante; 015 herramientas, limpieza y transitivas; 016 Docker e infraestructura; 017 regresión y auditoría final. Una instalación y validación agrupadas por bloque, con aislamiento de incompatibilidades cuando sea necesario.

## Validación de 013

- Frontend: 20 dependencias directas actualizadas (Base UI, DiceBear, resolvers, Redux, Tabler, Dexie, React Hook Form, países, Shadcn, Sonner, tailwind-merge, Zod, Serwist, Tailwind, PostCSS y esbuild). Versiones exactas conservadas. Eliminados next-themes y web-push del frontend tras comprobar que no tienen referencias en su código; se mantiene web-push en backend.
- Zod 4.6.7 y resolvers 7.0.15: los tres esquemas existentes de login, registro y perfil compilan sin cambios. Comparación temporal con la API de compatibilidad zod/v3, cuatro entradas representativas por esquema: mismos resultados, mensajes y rutas de error, y resolver correcto. No se añadieron tests permanentes.
- Se mantienen Next/React ya actualizados, Framer Motion 12.38.0, Stepperize 6.1.0 y DiceBear 9.x compatible con collection. Migraciones mayores de Motion y Stepperize quedan pendientes de revisión específica; herramientas generales en 015. Shadcn permanece como dependencia porque globals.css importa shadcn/tailwind.css. No se sobreescriben los componentes locales; la nueva consulta del registro oficial de carousel/use-mobile no pudo confirmarse por timeout, por lo que conservamos las adaptaciones previamente aprobadas.
- Prettier, ESLint (warning previo), TypeScript y compilación correctos. Frontend reconstruido y recreado con respaldo de imagen anterior; versiones verificadas en manifiesto del contenedor, cero reinicios. HTTP 200 en login, registro, onboarding, home, perfil, información personal, notificaciones, service worker, Swagger y login Admin; consulta GraphQL correcta. Backend e infraestructura sin cambios.
- Trivy: 147 hallazgos (3 críticos, 89 altos, 45 medios, 10 bajos), frente a 237 en 012; frontend 118 a 28, backend 119 sin cambios. Sin nuevos pares paquete/aviso. Imagen frontend 30 a 28; advertencia preexistente de cobertura EOL Alpine 3.25.
- Pendiente de validación manual visual e interactiva: formularios, selectores, diálogos, carrusel, tema, notificaciones, preferencias, IndexedDB y PWA. No se ejecutó Cypress ni se comprobó la actualización del service worker en un navegador con caché previa. Evaluar utilidades nuevas de Tailwind 4.3 y actualizaciones de componentes Shadcn sin perder personalizaciones.

## Validación de 014

- Actualizados Nest Swagger 11.4.8, Config 4.0.4, class-validator 0.15.1, js-yaml 5.6.0, PDFKit 0.20.2 y sus tipos 0.17.7, Chart.js 4.6.3, Tailwind/CLI 4.3.5, DaisyUI 5.8.3, Iconify JSON 2.2.569 y Tailwind4 1.2.3.
- Eliminadas declaraciones directas de @nestjs/mapped-types (2.1.1 transitiva compatible con class-validator 0.15), @iconify/tailwind, @types/js-yaml y @types/uuid. Se conserva uuid por preferencia del usuario, actualizado de 8.3.2 a 11.1.1, con CommonJS y tipos propios; se descarta la sustitución por crypto y regex manual. UniqueEntityID usa validate/version/v4 de uuid y mantiene aceptación de versiones 1-5 y NIL. TypeORM comparte 11.1.1; quedan copias antiguas en herramientas de desarrollo para 015.
- Swagger: importaciones públicas; Chart.js CDN fijado con SRI SHA-384, contenido contrastado con el paquete local. PDFKit 0.21.0 falló en Jest por fontkit 3 ESM; 0.20.2 supera E2E. Web Push 4 ESM, Nest 12 y demás migraciones ESM quedan para revisión de tooling; no se fuerza compatibilidad.
- Formato, lint, compilación y 330 unitarios correctos tras restaurar uuid. Comprobación temporal de equivalencia de validación UUID correcta; no se añadieron tests. Antes de restaurar uuid, 24 E2E de Admin (incluidos reportes) y 13 E2E Users correctos, generación PDF en Linux y serialización YAML correctas. No se repitieron E2E tras ese ajuste.
- Tres imágenes backend reconstruidas y recreadas con uuid 11.1.1 verificado en ejecución; Swagger, login Admin y GraphQL correctos. Frontend e infraestructura intactos. Se conserva el respaldo anterior al bloque.
- Trivy final: 134 hallazgos (3 críticos, 81 altos, 40 medios, 10 bajos), sin nuevos pares frente a 013; imagen Admin 152 frente a 161. La versión directa uuid 11.1.1 no presenta hallazgos con la base usada. Se mantienen copias transitivas 8.3.2 y 10.0.0 en Cypress, Jest JUnit, nyc y Testcontainers.
- Pendiente de validación manual del dashboard, estilos, informes y flujos autenticados; revisión de ESM y herramientas en 015, regresión completa en 017. Mantener el contrato de identidad y revisar adopción de UUIDv7 como decisión de arquitectura independiente.
