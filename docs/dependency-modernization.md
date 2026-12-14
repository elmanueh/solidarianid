# Modernización de dependencias

Rama: `chore/dependency-modernization`. Actualizado el 14/12/2026.

## Criterios

- Versiones directas exactas y lockfiles coherentes. Actualizar conjuntamente las dependencias de un mismo ecosistema.
- Revisar notas de versión, requisitos de Node.js, dependencias pares y uso real antes de migrar. No forzar versiones incompatibles.
- Validar formato, lint, compilación, tests existentes y contenedores afectados; ampliar E2E según el riesgo. No incorporar tests permanentes nuevos sin autorización.
- Priorizar el registro oficial de Shadcn. Documentar las adaptaciones necesarias y revisar su sustitución en actualizaciones futuras.
- Mantener copias de las imágenes anteriores; no modificar volúmenes ni actualizar servidores de datos en bloques de librerías.
- Solicitar validación manual antes de cada commit. No hacer push sin autorización.

## Registro de iteraciones

Los hallazgos de Trivy corresponden a los lockfiles completos (incluidas dependencias de desarrollo), comparados con la misma base de vulnerabilidades. No equivalen a vulnerabilidades únicas explotables.

| Bloque  | Commit   | Resultado                                                      | Hallazgos |
| ------- | -------- | -------------------------------------------------------------- | --------: |
| Inicial | —        | Auditoría de referencia                                        |       431 |
| 001     | 89d7049b | Versiones exactas                                              |       431 |
| 002     | f81ac1b8 | Node.js 24.24.0, npm 11.21.3, pnpm 11.0.8                      |       431 |
| 003A    | 7a546db9 | Next.js 16.4.6 y React 19.3.1                                  |       386 |
| 003B    | 266f0dbf | ESLint de Next y hooks                                         |       386 |
| 004     | d30a8f54 | NestJS 11.2.12                                                 |       371 |
| 005     | 84936c0b | express-handlebars 9.0.6; eliminar hbs                         |       346 |
| 006     | 0c30248a | Mongoose 9.13.4 y driver 7.9.1                                 |       333 |
| 007     | d5bc4b2a | gRPC 1.14.7, proto-loader 0.8.1, ts-proto 2.24.3 y protoc 37.0 |       314 |
| 008     | 559b8d3d | TypeORM 0.3.31, pg 8.23.1 y adaptador 11.0.3                   |       312 |
| 009     | 038c1f36 | Apollo Server 5.5.4, Apollo Client 4.3.11 y GraphQL 16.15.0    |       303 |
| 010     | 4fc8b86c | Axios 1.22.0, Undici 7.30.5 y SRI en Admin                     |       238 |
| 011     | 0ba6e903 | express-session 1.19.0 y limpieza de autenticación             |       238 |
| 012     | 2bffa930 | Cliente KurrentDB 1.3.3 y bridge 0.2.2                         |       237 |
| 013     | aa5f4147 | Modernización agrupada de frontend                             |       147 |
| 014     | 45029466 | Modernización agrupada de backend                              |       134 |
| 015     | 5d83837b | Herramientas, limpieza y transitivas sin overrides             |        24 |
| 016     | 934b24f7 | Docker e infraestructura                                       |        24 |
| 017     | Cierre   | Regresión final y auditoría                                    |        24 |

## Oportunidades pendientes

| Área                     | Trabajo propuesto                                                                                                                                                                             |
| ------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Next.js                  | Evaluar prefetch, Cache Components, límites de error y tamaño de bundles, preservando la autorización por petición.                                                                           |
| React / Shadcn           | Revisar las implementaciones oficiales de Carousel y useIsMobile antes de sustituir las adaptaciones con useSyncExternalStore. Revisar manejo de errores de localStorage y paginación Dexie.  |
| NestJS                   | Evaluar migración a 12 y compatibilidad de adaptadores; cierre ordenado de servicios, configuración de Kafka/gRPC.                                                                            |
| Handlebars               | Auditar el origen del HTML de gráficos en metrics.hbs antes de modificar su renderizado sin escapado; versión 10 requiere Node 26.14 o superior.                                              |
| Mongoose                 | Revisar sanitizeFilter/sanitizeProjection, operaciones masivas y cascadas. Retirar runtimeAdapters de tests cuando se resuelva NODE-7832.                                                     |
| gRPC                     | Revisar representación oneof entre proto-loader y tipos generados, códigos de estado (actualmente error de límite devuelve UNKNOWN), deadlines y reintentos.                                  |
| TypeORM                  | Evaluar versión 1.x con adaptador compatible; revisar criterios nulos/undefined también en lecturas, operaciones masivas y uso de returning. Mantener migraciones y esquemas actuales.        |
| PostgreSQL               | Evaluar tiempos de espera y tamaño del pool; revisar SSL y configuración SCRAM en el entorno de despliegue. No activar pipelining sin verificar compatibilidad con TypeORM.                   |
| GraphQL / Swagger        | Resolver conflicto previo de Apollo Server 5 con GraphQL Playground y avisos residuales de GraphQL Tools/ws. Los imports internos de Swagger ya fueron sustituidos por su API pública en 014. |
| Dependencias transitivas | Conservar uuid actualizado; revisar glob, minimatch, css-what, qs y consumidores que mantienen versiones vulnerables. No utilizar overrides.                                                  |
| Infraestructura          | Actualización de imágenes y minimización realizadas en 016. Revisar vulnerabilidades residuales, restauración de backups, alternativas mantenidas y configuración AWS.                        |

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

## Validación de 015

- Backend: ESLint 10.17.0, @eslint/js 10.0.1, typescript-eslint 8.75.0, eslint-plugin-cypress 7.2.1, jest 30.5.2, ts-jest 29.4.15, Testcontainers y sus tres módulos 12.2.2, Cypress 15.21.2, Stryker 9.6.1, Supertest 7.3.2 y sus tipos 7.2.1, Faker 10.6.0, jest-junit 17.0.0, nyc 18.0.0, Prettier 3.10.2, Sass 1.109.0, esbuild 0.28.2, Nest CLI 11.0.16, schematics 11.1.0, ts-loader 9.6.2 y webpack directo 5.113.0 (CLI usa 5.104.1). Otras actualizaciones de plugins y transitivas dentro de los rangos disponibles. Plugins ESLint de Cypress/Jest/Jest DOM pasan a devDependencies.
- Frontend: ESLint 9.39.5, Prettier 3.10.2, plugin Tailwind 0.8.1; se elimina la declaración directa sin uso de @eslint/eslintrc y se actualizan transitivas. ESLint 9 está fuera de soporte; se conserva temporalmente por los peers de eslint-plugin-react 7.37.5 e import 2.32.0 con Next. Mantener TypeScript 5.9.3 por compatibilidad y separar migraciones mayores (Nest 12, TS 6/7, ESM, Cypress 16, Stryker 10 y PDFKit/Web Push). No se regenera Protobuf en este bloque.
- ESLint 10 detectó que el correo validado de la entidad User de Communities no se asignaba; se corrige la asignación. Por decisión del usuario se restauran las aserciones de tipo originales y el tipado OAuth previo; se mantiene el import público del plugin Cypress. Por decisión del usuario se conserva la regla no-unnecessary-type-assertion sin cambios: 19 errores de lint aceptados temporalmente, pendientes de resolución manual. No se desactivaron reglas ni se añadieron tests permanentes.
- Excepciones de seguridad documentadas en overrides de npm: qs 6.17.2 para express 5.2.1 y typed-rest-client 2.3.1; picomatch 4.0.7 para Angular DevKit core 19.2.19; @graphql-tools/utils 12.0.0 a 12.0.2; ws 8.21.3 a 8.23.0. Mantienen sus ramas mayores, se conserva ws 7.5.15 donde es necesario. Retirar al actualizar consumidores. No usar overrides globales que mezclen ramas incompatibles. UUID directo 11.1.1 intacto; las copias vulnerables de herramientas se han eliminado.
- Prettier, lint backend, compilaciones backend y frontend, typecheck frontend y 330 unitarios correctos. Se conserva el warning previo de hooks. En distintas etapas de la actualización: 24 E2E Admin (autenticación/reportes), 13 E2E Users y 3 integración Kafka superados. Últimas resoluciones GraphQL/WS verificadas con compilación Docker, HTTP y consulta WebSocket real; no se repitió la regresión E2E después de las últimas resoluciones. Cypress 15.21.2 binario verificado, no se ejecutó suite Cypress; Stryker/nyc comprobados por versión y Faker/JUnit por carga, no se ejecutaron mutaciones, seed ni informe combinado.
- Cuatro imágenes reconstruidas y contenedores recreados; verificadas las imágenes activas, versiones efectivas qs, ws, GraphQL Tools y uuid, cero reinicios, Admin healthy. HTTP, Swagger, GraphQL, WebSocket y service worker correctos. Infraestructura y volúmenes intactos.
- Trivy final con la misma base: 16 hallazgos medios (2 frontend, 14 backend), 0 críticos, altos o bajos. Producción lockfiles: 4 medios, glob 10.5.0 y minimatch 9.0.9. Un nuevo aviso medio CVE-2026-137196 de glob 13.0.7 en herramientas Jest/nyc; no forzar salto de rama 14 sin compatibilidad. Residuales: glob, minimatch, css-what, ajv; requieren actualizar consumidores o migraciones mayores. Imágenes Admin 152 a 32 (22 altos, 10 medios), frontend 28 sin cambios (22 altos, 6 medios). Sin nuevos pares en imágenes; advertencia de cobertura Alpine 3.25.
- Pendiente de validación manual y regresión completa en 017. Bloque 016: infraestructura, imágenes base y dependencias de runtime incluidas en imágenes; hacer copias de seguridad y evitar cambios destructivos de volúmenes.

### Revisión del usuario de 015

- Restaurados los 12 archivos afectados únicamente por cambios de tipado; queda el arreglo del correo en Communities. Formato y compilación correctos tras la restauración; lint detecta 19 aserciones redundantes. El usuario acepta mantener los 19 errores visibles sin desactivar reglas; lint:ci devuelve código 1.
- Se estudió la eliminación de overrides sin tocar los manifiestos del proyecto: una copia temporal con Nest CLI 11.0.24 y sin overrides de express y Angular DevKit resolvió qs 6.17.2 y picomatch 4.0.4/4.0.7. Trivy: 14 medios en backend, igual que antes; se elimina el aviso de ajv y aparece una ocurrencia adicional de un aviso de glob ya existente en el conjunto. Alternativa aplicada tras aprobación del usuario.
- Stryker 9.6.1 y 10.1.1 requieren typed-rest-client ~2.3.0, cuyo 2.3.1 fija qs 6.15.1. GraphQL 13.4.5 fija utils 12.0.0 y ws 8.21.3; GraphQL 14.2.2 exige Nest 12. Apollo 5.5.4 admite utils 10/11 o >=12.0.0 <12.0.2; el override a 12.0.2 excede ese límite explícito. Apollo 6 requiere GraphQL 17.1 y no coincide con los peers actuales de Nest Apollo. En la revisión posterior el usuario solicita retirar también los tres overrides restantes.

### Cierre de la revisión de 015

- Eliminados los overrides de Express y Angular DevKit. Nest CLI 11.0.24 incorpora Angular DevKit 19.2.27 y picomatch 4.0.4; Express resuelve qs 6.17.2 dentro de su rango. Tres overrides restantes: qs para typed-rest-client 2.3.1, GraphQL Tools 12.0.2 y ws 8.23.0. No añadir nuevos overrides salvo necesidad justificada. La documentación oficial de Apollo (CHANGELOG, PR 8232) explica que el límite de GraphQL Tools protege la instalación en Node 20 por requisitos de Node de dependencias transitivas; el proyecto usa Node 24.24.0, pero el override sigue siendo una excepción temporal al rango declarado.
- Validación final de esta revisión: formato y compilación correctos (Webpack de Nest CLI 5.106.2), 330 unitarios correctos, 19 errores conocidos de lint sin cambiar la regla. Tres imágenes backend reconstruidas y recreadas; versiones comprobadas en ejecución, cero reinicios, Admin healthy, HTTP/Swagger/GraphQL correctos. Frontend e infraestructura no recreados. Trivy 16 medios (14 backend, 2 frontend), producción 4 medios, Admin imagen 32 (22 altos, 10 medios). Sin nuevos pares paquete/aviso frente al resultado anterior de 015; eliminado aviso de ajv y añadida una ocurrencia de glob ya detectado. Pendiente E2E completo. No commit ni push.

### Revisión definitiva sin overrides (015)

- A petición del usuario se elimina por completo la propiedad overrides de package.json. Se regeneró la resolución de npm y se actualizó qs dentro de sus rangos para eliminar una resolución antigua incompatible que persistía en el lockfile. Express conserva qs 6.17.2; typed-rest-client 2.3.1 vuelve a qs 6.15.1. Nest GraphQL 13.4.5 utiliza utils 12.0.0 y ws 8.21.3; Apollo 5.5.4 resuelve utils 12.0.1 dentro de su rango. Se conservan las versiones directas, uuid, el tipado original y el arreglo del email.
- Trivy con la misma base: 24 hallazgos (0 críticos, 4 altos, 20 medios), 22 backend y 2 frontend. Producción: 8 (4 altos, 4 medios). Reaparecen CVE-2026-104852 y CVE-2026-114604 en GraphQL Tools (3 hallazgos contando versiones), CVE-2026-140009 en ws (1 alto) y CVE-2026-110816, CVE-2026-82417, CVE-2026-82562 y CVE-2026-8723 en qs de Stryker (4 medios de desarrollo). Resolver mediante futuras versiones oficiales; priorizar los altos de producción antes de desplegar públicamente. No se suprimen avisos ni se fuerzan versiones.
- Formato y compilación correctos, 330 unitarios superados; permanecen 19 errores conocidos de lint por decisión del usuario, sin cambiar reglas. Tres imágenes backend reconstruidas y recreadas; versiones comprobadas, rutas HTTP, Swagger y GraphQL correctos, cero reinicios. Imagen Admin: 36 (26 altos, 10 medios). Frontend sin cambios. Pendiente regresión E2E completa. No commit ni push.

## Validación de 016 — Docker e infraestructura

- Node 24.24.0 LTS y PostgreSQL 16.16 ya estaban en el parche vigente de sus ramas; se mantiene Node y se fija PostgreSQL por versión y digest (misma imagen). MongoDB 8.0.16 a 8.0.40, KurrentDB LTS 26.0.2 a 26.0.4, Kafka 4.1.1 a 4.1.2. Se preservan las ramas para evitar migraciones mayores de formato/funcionalidades. Kafka UI v0.7.2 fijada por versión y digest, misma imagen; no se sustituye el producto sin aprobación.
- Nginx (pasarela y proxy) 1.29.7 Debian a la imagen oficial no privilegiada 1.30.7 Alpine, con digest fijado. Puerto interno 8080, siguiendo el valor predeterminado de la imagen no privilegiada, sin sysctls adicionales. Se conservan las URLs públicas, sin capabilities y con no-new-privileges. Healthcheck HTTP /healthz local en ambos. Usuarios, Communities y frontend incorporan comprobación TCP de escucha del proceso (liveness, no readiness de bases de datos); Admin conserva su healthcheck HTTP. No se modifican dependencias de Compose para asumir disponibilidad funcional a partir de una prueba TCP.
- Las cuatro imágenes finales parten de Alpine 3.25.0 fijada por digest y copian exclusivamente el ejecutable Node 24.24.0 desde las etapas oficiales de Node Alpine. Se instalan las bibliotecas necesarias y se copian las dependencias de producción instaladas mediante npm ci --omit=dev en una etapa independiente (backend), o el standalone de Next.js (frontend). npm, npx, Corepack y Yarn no se incorporan a las capas finales; no se eliminan mediante rm. Node 24.24.0 verificado en ejecución; cuatro aplicaciones y ambos Nginx no root. No se modifican package.json, lockfiles, tipados, overrides ni lógica de aplicación.
- Kafka guardaba realmente los logs en /tmp/kafka-logs, dentro de la capa escribible del contenedor, a pesar del volumen anónimo declarado por la imagen en /var/lib/kafka/data. Ahora KAFKA_LOG_DIRS apunta a /var/lib/kafka/data con volumen nombrado kafka_data. Se realizó una parada controlada de los productores/consumidores y de las bases de datos, respaldo físico en frío y copia al nuevo volumen antes de recrear Kafka. Se conservaron identificador de clúster/nodo, 55 particiones, offsets de los cinco topics de aplicación y offsets de los grupos de consumo. No se avanzó metadata.version (4.1-IV1). Kafka-init terminó con código 0.
- Copias locales fuera del repositorio en el directorio de usuario solidarianid-backups/modern016-20261213-215243: archivos postgres_data.tar.gz, mongo_data.tar.gz, kurrentdb_data.tar.gz, kurrentdb_logs.tar.gz y kafka-logs.tar; listado de archivos y SHA256 verificados antes del cambio. Las imágenes previas se conservaron con tags rollback-before-modern016; la pasarela anterior se reconstruyó desde el Dockerfile previo porque su imagen activa ya no estaba disponible por ID. No se eliminaron volúmenes existentes. PostgreSQL se reinició con la misma imagen. Se verificaron los recuentos de colecciones de Mongo y la lectura de un evento histórico de KurrentDB con idéntico ID/revisión. No se ensayó la restauración completa de PostgreSQL, Mongo o KurrentDB desde los archivos.
- Se reconstruyeron/recrearon las aplicaciones y pasarela, se actualizaron los tres servicios de datos y se recrearon proxy y Kafka UI. Los 11 servicios persistentes están activos; todos los servicios con healthcheck están healthy, Kafka UI responde HTTP 200. HTTP, Swagger, GraphQL, WebSocket, preflight de Pexels (204, sin llamada externa) y service worker correctos. No se ejecutó regresión E2E completa ni se probó una cuenta real Google durante 016.
- Trivy (misma base de datos de comparación; hallazgos por imagen, incluyendo paquetes de OS y componentes empaquetados):

| Imagen         |                               Antes | Después | Críticos después | Altos después |
| -------------- | ----------------------------------: | ------: | ---------------: | ------------: |
| Admin          |                                  36 |       8 |                0 |             4 |
| Users          | No escaneada individualmente en 015 |       8 |                0 |             4 |
| Communities    | No escaneada individualmente en 015 |       8 |                0 |             4 |
| Frontend       |                                  28 |       0 |                0 |             0 |
| Pasarela Nginx |                                1133 |      51 |                0 |            14 |
| Proxy Nginx    |  no escaneada individualmente antes |      51 |                0 |            14 |
| MongoDB        |                                1477 |     252 |                1 |            38 |
| KurrentDB      |                                 531 |     226 |                0 |            19 |
| Kafka          |                                 333 |     248 |                6 |            71 |
| PostgreSQL     |                  487 (misma imagen) |     487 |                2 |           102 |
| Kafka UI       |                  144 (misma imagen) |     144 |                5 |            57 |

Los lockfiles siguen en 24 hallazgos (4 altos, 20 medios; 8 de producción). Los 4 altos de producción reaparecieron por decisión de eliminar overrides en 015, no se ocultan. Trivy advierte que Alpine 3.25 no está en su lista EOL: cero hallazgos de frontend no garantiza ausencia de vulnerabilidades ni cobertura completa de bundles. Los críticos residuales de infraestructura incluyen dependencias de sistema, bibliotecas Java y stdlib de binarios Go. Evaluar nuevos builds oficiales y sustitución de Kafka UI por una alternativa mantenida; no forzar upgrades de OS en contenedores de bases de datos ni saltos mayores sin ensayo de restauración. Mantener servicios de administración y datos restringidos al entorno local; antes de despliegue público resolver/revisar los críticos/altos. CloudFormation permanece sin modificar: revisar las 15 configuraciones de AWS detectadas con parámetros reales, topología y autorización de despliegue; no se accedió a AWS.

Se conserva la migración ya realizada en el entorno local como registro de la intervención; por decisión del usuario no se ofrece soporte de migración de instalaciones anteriores. Las instalaciones nuevas usan directamente el volumen nombrado kafka_data.

Validación manual aprobada y commit 934b24f7. Regresión y auditoría final recogidas en 017. Se mantienen los 19 errores de lint aceptados en 015 sin alterar sus reglas.

Escaneo final de configuración: 15 hallazgos frente a 20 iniciales (1 crítico, 8 altos, 2 medios, 4 bajos). Los cinco hallazgos de Dockerfiles quedan resueltos; los 15 restantes pertenecen exclusivamente a las plantillas CloudFormation. Se repitió el escaneo de las imágenes con healthchecks nuevos y se confirmaron los mismos resultados de paquetes. No se suprimieron hallazgos.

### Revisión final de Dockerfiles y Nginx

- Se adopta el patrón multietapa de la guía oficial de Node Docker (https://github.com/nodejs/docker-node/blob/main/docs/BestPractices.md#smaller-images-without-npmyarn). Se mantiene Alpine/musl en todas las etapas para preservar compatibilidad de módulos nativos; se conserva dumb-init en backend, usuarios no root y healthchecks. Alternativa distroless Debian evaluada pero no adoptada por el cambio de libc y estrategia de diagnóstico que requeriría.
- Puerto interno 8080 en ambos Nginx, sin sysctls; cap_drop ALL y no-new-privileges conservados. NEXT_INTERNAL_GATEWAY_URL=http://nginx:8080 actualizado en README y en .env local (no versionado). Puertos públicos 4000 y 8090 intactos. CloudFormation y proxy de AWS no modificados.
- Reconstruidas cinco imágenes y recreados seis servicios; los cinco servicios de datos/administración de Kafka no se tocaron. Verificados Node 24.24.0, ausencia de gestores, bibliotecas enlazadas, bcrypt, carga de KurrentDB bridge y PDFKit en Linux. HTTP, gateway interno desde el frontend, GraphQL HTTP/WS, healthchecks y preflight de Pexels correctos. Los 11 servicios activos y los 10 healthchecks healthy.
- Tamaños de imágenes locales (MiB de docker image inspect, antes/después de esta revisión): Admin 600.1/554.7, Users 599.6/554.2, Communities 600.1/554.7, Frontend 302.3/260.3. Trivy conserva 8 hallazgos por backend, 0 frontend, 15 configuraciones exclusivamente AWS. No se repitió la regresión E2E completa ni se modificaron manifiestos npm. Sin soporte para migrar instalaciones antiguas, datos locales y backups conservados. No commit ni push.

## Validación de 017 — Cierre de la modernización

Fecha de auditoría: 14/12/2026. Código validado: `934b24f7` (17 commits locales desde `81ef48b3`). No se han introducido cambios de aplicación en este bloque.

### Regresión automatizada

| Pruebas                             | Suites | Tests superados | Resultado  |
| ----------------------------------- | -----: | --------------: | ---------- |
| Unitarias                           |     24 |             330 | Correcto   |
| E2E Admin                           |      6 |              45 | Correcto   |
| E2E Users                           |      3 |              72 | Correcto   |
| E2E Communities                     |      7 |             102 | Correcto   |
| Integración Users–Communities Kafka |      1 |               3 | Correcto   |
| Total                               |     41 |             552 | Sin fallos |

La ejecución global de Jest E2E con cobertura excedió el límite de tiempo de la herramienta y se interrumpió. Se repitieron todas las suites por aplicación (Communities en dos grupos) con Testcontainers aislados, sin reutilizar las bases de datos del entorno local. Todas finalizaron con código 0. No se añadieron tests permanentes. Las imágenes de Testcontainers no son idénticas a las de Compose (MongoDB 7.0, PostgreSQL 16 Alpine, Kafka Confluent 8.1.1 y KurrentDB 26.0); se comprobó adicionalmente el funcionamiento de los servicios actualizados en Compose.

- Backend: formato y compilación correctos. ESLint conserva los 19 errores de no-unnecessary-type-assertion por decisión expresa del usuario; lint:ci devuelve 1. No se desactiva la regla. La CI que exija lint limpio puede fallar hasta resolverlos.
- Frontend: formato, lint (un warning preexistente en retrieve-data-custom-hook.ts), typecheck y compilación correctos.
- Jest: cobertura unitaria global de líneas 26,42 %, sentencias 25,74 %, ramas 22,20 % y funciones 19,43 %. No se dispone de una cobertura combinada completa; superar todos los tests no implica cobertura exhaustiva.
- Cypress 15.21.2 verificado; Stryker 9.6.1 y NYC 18.0.0 comprobados por versión. No se ejecutó la suite Cypress (sus casos crean/modifican datos y requieren entorno aislado), las pruebas de mutación ni el informe de cobertura combinado.
- Avisos no bloqueantes: TimeoutNegativeWarning durante Testcontainers/E2E, deprecación de consultas concurrentes en una conexión pg (eliminación prevista en pg 9) y avisos del cookiejar de Supertest al interpretar HttpOnly. Investigar causas antes de alterar código o configuración.

### Auditoría de dependencias

Trivy 0.77.0. Se repitió la comparación con la base original del 12/12/2026 y después se descargó la base actualizada el 13/12/2026 a las 19:11:20 UTC. Ambas mediciones finales dieron 24 hallazgos.

| Severidad | Inicial | Final |
| --------- | ------: | ----: |
| Critical  |      18 |     0 |
| High      |     190 |     4 |
| Medium    |     191 |    20 |
| Low       |      32 |     0 |
| Total     |     431 |    24 |

Reducción comparable: 94,43 %. Backend: 232 a 22; frontend: 199 a 2. Pares únicos paquete/identificador de aviso: 320 a 15 (sin distinguir versiones). Dependencias de producción según lockfiles: 336 a 8 (4 altos, 4 medios; reducción del 97,62 %). No se utilizan overrides y se conserva uuid 11.1.1.

| Paquete residual     | Hallazgos | Acción                                                                                                  |
| -------------------- | --------: | ------------------------------------------------------------------------------------------------------- |
| @graphql-tools/utils |   3 altos | Actualizar consumidores; revisar compatibilidad Nest GraphQL/Apollo. CVE-2026-104852 y CVE-2026-114604. |
| ws                   |    1 alto | Actualizar Nest GraphQL a una versión que admita ws 8.23.0 o posterior. CVE-2026-140009.                |
| qs                   |  4 medios | Actualizar Stryker/typed-rest-client cuando su resolución oficial incorpore los parches.                |
| glob                 |  7 medios | Actualizar consumidores de las ramas afectadas, sin saltos incompatibles.                               |
| minimatch            |  6 medios | Actualizar consumidores compatibles con ramas corregidas.                                               |
| css-what             |  3 medios | Revisar consumidores y migración a rama corregida.                                                      |

Los cuatro hallazgos altos se encuentran en dependencias de producción y se reintrodujeron deliberadamente al retirar los overrides durante 015. No se han ocultado. Priorizar su resolución o evaluación explícita de exposición antes de un despliegue público.

### Auditoría de las imágenes en ejecución

Escaneo por ID de imagen de los 11 servicios persistentes y del contenedor de inicialización de Kafka, con la base de vulnerabilidades actualizada. Kafka-init utiliza la misma imagen que Kafka; sus hallazgos no deben sumarse como vulnerabilidades únicas.

| Imagen/servicio                     | Total | Critical | High | Medium | Low | Unknown |
| ----------------------------------- | ----: | -------: | ---: | -----: | --: | ------: |
| Admin                               |     8 |        0 |    4 |      4 |   0 |       0 |
| Users                               |     8 |        0 |    4 |      4 |   0 |       0 |
| Communities                         |     8 |        0 |    4 |      4 |   0 |       0 |
| Frontend                            |     0 |        0 |    0 |      0 |   0 |       0 |
| Pasarela                            |    51 |        0 |   14 |     24 |  13 |       0 |
| Proxy                               |    51 |        0 |   14 |     24 |  13 |       0 |
| MongoDB                             |   252 |        1 |   38 |    125 |  10 |      78 |
| KurrentDB                           |   226 |        0 |   19 |    200 |   7 |       0 |
| Kafka                               |   248 |        6 |   71 |    103 |  68 |       0 |
| PostgreSQL                          |   487 |        2 |  102 |    176 | 176 |      31 |
| Kafka UI                            |   144 |        5 |   57 |     72 |  10 |       0 |
| Kafka-init (misma imagen que Kafka) |   248 |        6 |   71 |    103 |  68 |       0 |

El resultado de las imágenes coincide con 016. Trivy tiene limitaciones de cobertura de bundles y advertencias sobre Alpine 3.25; cero detecciones no garantiza ausencia de vulnerabilidades. No sumar los hallazgos de imágenes como CVE únicos.

### Configuración y secretos

15 hallazgos de configuración (1 crítico, 8 altos, 2 medios y 4 bajos), frente a 20 iniciales. Los cinco de Dockerfiles están resueltos; los restantes pertenecen a CloudFormation:

| Plantilla    | Hallazgos | Revisión                                                                                                            |
| ------------ | --------: | ------------------------------------------------------------------------------------------------------------------- |
| apps.yaml    |         5 | Cifrado EBS, IMDSv2, acceso SSH/RDP, claves gestionadas.                                                            |
| network.yaml |         1 | VPC Flow Logs.                                                                                                      |
| proxy.yaml   |         3 | IMDSv2, acceso SSH/RDP, cifrado de disco.                                                                           |
| rds.yaml     |         6 | Egress (crítico), accesibilidad pública, IAM auth, Secrets Manager, descripciones de reglas y Performance Insights. |

Cero secretos detectados por Trivy en el escaneo del sistema de archivos (con exclusiones de .git, dependencias, binarios y artefactos generados). No se auditó el historial Git, no se realizó SAST completo, pentest ni comprobación de recursos desplegados en AWS. No se modificaron las plantillas ni se accedió a AWS.

### Verificación del entorno y revisión de Git

- Los 11 servicios persistentes siguen en ejecución, cero reinicios inesperados, 10/10 healthchecks configurados correctos. Kafka-init terminó con código 0.
- Comprobadas las imágenes activas de las cuatro aplicaciones y pasarela; GraphQL HTTP/WebSocket, Swagger, rutas del frontend, service worker y respuestas 401 de las dos rutas protegidas sin autenticación. Estas pruebas de humo no sustituyen una validación interactiva de todos los flujos.
- Revisado el diff acumulado desde 81ef48b3: 41 archivos modificados/añadidos, incluidos lockfiles, CI, código adaptado por compatibilidad y Docker. git diff --check correcto. No se incorporaron tests nuevos, ejecutables, backups ni el .env local. El ejecutable trivy.exe permanece sin seguimiento y no debe incluirse en commits.
- Se conserva el registro de los cambios y las decisiones de los bloques anteriores. Los 17 commits de implementación están en la rama local, sin push. Este bloque final solo incorpora documentación.

### Próximas actuaciones priorizadas

| Prioridad                         | Área                         | Trabajo pendiente                                                                                                                                                                                                                                            |
| --------------------------------- | ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Alta, antes de despliegue público | Seguridad de aplicación      | Resolver o evaluar los cuatro hallazgos altos de GraphQL Tools/ws con versiones compatibles, sin overrides. Revisar secretos/configuración efectiva, sesiones, CSRF, límites de peticiones y autorización.                                                   |
| Alta, antes de despliegue público | Infraestructura              | Evaluar los críticos/altos de imágenes oficiales, especialmente Kafka, PostgreSQL, MongoDB y Kafka UI; restringir acceso a servicios de datos/administración y revisar alternativas mantenidas.                                                              |
| Alta, antes de desplegar AWS      | CloudFormation               | Evaluar los 15 hallazgos según topología, parámetros efectivos, acceso necesario y costes; validar un plan de cambios antes de aplicar.                                                                                                                      |
| Alta, antes de CI/merge exigente  | Calidad                      | Resolver los 19 errores de lint cuando el usuario lo decida; preservar la regla y el criterio de tipado explícito.                                                                                                                                           |
| Media                             | Validación                   | Cypress en un entorno desechable con datos de prueba, Stryker, cobertura combinada, pruebas de PWA/cache anterior, OAuth real, notificaciones push y restauración de backups. Alinear imágenes de Testcontainers con producción cuando sus APIs lo permitan. |
| Media                             | Migraciones mayores          | Evaluar NestJS 12/GraphQL y ESM/Jest, TypeORM 1.x, ESLint 10 frontend y nuevas ramas de TypeScript de forma independiente, con matriz de peers y regresión.                                                                                                  |
| Media                             | Dependencias y mantenimiento | Actualizar consumidores de glob, minimatch, css-what y qs; considerar Web Push 4/PDFKit posteriores; mantener uuid y evitar overrides.                                                                                                                       |
| Media                             | Fiabilidad                   | Revisar consultas concurrentes de pg, reconexión y cierre ordenado de Kafka/KurrentDB, idempotencia, checkpoints, códigos de estado/deadlines gRPC.                                                                                                          |
| Baja                              | Limpieza                     | Analizar avisos de temporizadores/cookiejar y warning de hooks, servir librerías CDN localmente cuando proceda y revisar oportunidades específicas de los bloques previos.                                                                                   |

Criterio de cierre: la modernización y la regresión Jest se consideran completadas, no una certificación de seguridad ni una aprobación de despliegue público. Las limitaciones anteriores se mantienen visibles y se tratarán en tareas independientes. Cierre documental aprobado por el usuario.

## Seguimiento posterior a la modernización — Seguridad de instalación npm

Fecha: 14/12/2026. Base: develop, commit `3ffb165e` (correcciones de lint ya aprobadas). Cambios de este seguimiento pendientes de revisión, sin commit ni push.

### 001 — Transitivas compatibles

Se mantiene NestJS 11.2.12, Nest GraphQL/Apollo 13.4.5, Apollo Server 5.5.4 y GraphQL 16.15.0. No se modifican las dependencias directas, el frontend, el código de aplicación, los tests ni las reglas de ESLint. No se añaden overrides.

- Zod 4.3.5 → 4.6.7 mediante `npm update zod --package-lock-only`, dentro de `^4.1.12` de mutation-server-protocol 0.4.0 (Stryker, desarrollo). Elimina el aviso alto GHSA-mrhx-c7xc-m3w5 (corregido en 4.6.6). El único cambio de resolución del lockfile es Zod.
- Consultadas las versiones publicadas: Glob 10.5.0 y 13.0.7 son las últimas de sus ramas; CLI 11 fija 13.0.6. Minimatch 9.0.9 y 10.2.6 son las últimas de sus ramas. css-what 7.0.0 es la última de su rama, y el parche 8.1.0 queda fuera de los rangos actuales de SVGO/css-select. typed-rest-client 2.3.1 sigue fijando qs 6.15.1. No forzar cambios mayores ni degradaciones para reducir contadores.
- whatwg-encoding 3.1.1 procede de jsdom 26.1.0, utilizado por el test de login de Admin; se conserva. Los avisos de deprecación de Playground, subscriptions-transport-ws y Apollo 5 permanecen; la aplicación utiliza GraphiQL y graphql-ws. Apollo 5 tiene EOL anunciado para 10/06/2027. Nest GraphQL/Apollo 14 requieren Nest 12 y todavía declaran Apollo 5, no Apollo 6. Mantener el seguimiento sin migración mayor en esta fase.

### 002 — Política de ejecución de scripts

Se activa `strict-allow-scripts=true` en la .npmrc del backend y se configura `allowScripts` en package.json con ocho aprobaciones fijadas a versión y una denegación explícita. Revisados manifiestos y scripts principales (incluidos postinstall de Protobuf, compilación opcional de watcher/ssh2 y telemetría Scarf). No constituye una auditoría completa del código de terceros.

| Paquete                  | Decisión | Motivo                                                                 |
| ------------------------ | -------- | ---------------------------------------------------------------------- |
| @apollo/protobufjs@1.2.7 | Permitir | Postinstall de compatibilidad y preparación CLI.                       |
| @parcel/watcher@2.6.0    | Permitir | Compilación nativa cuando se solicita.                                 |
| bcrypt@6.0.0             | Permitir | Carga/instalación del módulo nativo.                                   |
| cpu-features@0.0.10      | Permitir | Detección CPU y compilación opcional, presente en lockfile y CI Linux. |
| cypress@15.21.2          | Permitir | Instalación de binario de testing.                                     |
| esbuild@0.28.2           | Permitir | Instalación y comprobación del binario.                                |
| protobufjs@7.6.6         | Permitir | Postinstall de compatibilidad.                                         |
| ssh2@1.17.0              | Permitir | Compilación de binding criptográfico opcional.                         |
| @scarf/scarf             | Denegar  | Telemetría de instalación, no necesaria para la aplicación.            |

Los tres Dockerfiles backend copian la .npmrc en builder y production-deps antes de npm ci. .dockerignore permite únicamente la .npmrc de raíz del proyecto (contiene solo configuración, no credenciales); el resto de ficheros .npmrc y los .env continúan excluidos. La imagen final no contiene .npmrc ni npm. No añadir credenciales de registro a esa .npmrc; gestionar autenticación de registros mediante secretos de build si fuera necesario.

### 003 — Instalación limpia

- Windows: npm 11.21.3, Node 24.24.0, npm ci completo con código 0, sin scripts pendientes de revisar. Zod instalado 4.6.7; bcrypt hash/compare, parcel watcher, esbuild, Kurrent y SSH2 comprobados.
- Linux amd64 Alpine: npm ci y npm ci --omit=dev en contenedores desechables independientes, con los tres archivos de dependencias/configuración montados en solo lectura y sin acceso a los secretos de la aplicación. Ambos correctos y sin scripts pendientes. Se comprobó el funcionamiento de módulos nativos y esbuild.
- Prueba negativa en un contenedor desechable: retirando únicamente la aprobación de bcrypt de una copia de package.json, npm ci --omit=dev rechazó la instalación con ESTRICTALLOWSCRIPTS. El manifiesto real no se modificó.
- Pendiente validar ARM64 real y GitHub Actions tras aprobación/publicación. No se ha actualizado npm a 12.

### 004 — Regresión

| Comprobación                                                                                     | Resultado                                                                                                          |
| ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------ |
| Backend Prettier, ESLint (0 errores/0 warnings), tsc sin emisión, build de las tres aplicaciones | Correcto                                                                                                           |
| Unitarias                                                                                        | 330/330, 24 suites                                                                                                 |
| E2E Admin                                                                                        | 45/45, 6 suites                                                                                                    |
| E2E Users                                                                                        | 72/72, 3 suites                                                                                                    |
| E2E Communities                                                                                  | 102/102, 7 suites (dos grupos)                                                                                     |
| Integración Kafka Users–Communities                                                              | No concluida: dos invocaciones superaron el límite de ejecución de la herramienta, sin resultado final verificable |
| Frontend formato, typecheck y build                                                              | Correcto                                                                                                           |
| Frontend lint                                                                                    | 0 errores, 1 warning preexistente de dependencias de hook                                                          |
| Cypress verify                                                                                   | Correcto                                                                                                           |
| Stryker                                                                                          | CLI 9.6.1 comprobada                                                                                               |

549 tests superados en 40 suites de esta ejecución. No confundir con los 552 de la auditoría 017. La primera ejecución Admin se interrumpió por límite de herramienta durante el arranque en frío de Testcontainers; la repetición terminó correctamente. Se conservan avisos de temporizadores, cookiejar y consultas concurrentes pg; también apareció un log de UsersProjectionService sobre falta de metadata de CheckpointProjectionEntity en la suite de tokens (la suite pasó). Los tests no utilizaron bases de datos del entorno de aplicación. No se ejecutó Cypress en navegador ni mutaciones Stryker ni cobertura combinada; la integración Kafka queda pendiente de confirmar sin atribuir el problema al cambio de dependencias sin evidencia.

### 005 — Docker local

El usuario confirmó la limpieza intencionada de imágenes, contenedores y volúmenes anteriores. Se construyeron las cinco imágenes de aplicación/pasarela (aprovechando caché BuildKit cuando estaba disponible) y se recreó el Compose local desde cero con nuevos volúmenes. No se restauraron datos anteriores ni se tocaron los backups. No es el despliegue de cloud-platform.

Comprobados bcrypt y cliente Kurrent en los tres contenedores backend, UID 1001, Node 24.24.0 y ausencia de npm y .npmrc en runtime. GraphQL HTTP/WebSocket, doce rutas HTTP (incluidos Swagger y service worker), acceso a Admin y Kafka UI, configuración Nginx y respuestas 401 sin autenticación correctas. Las comprobaciones de liveness no equivalen a validar todos los flujos autenticados. Las imágenes de instalación limpia y los servicios locales se ejecutaron en linux/amd64, no ARM64.

### 006 — Auditoría posterior

| Herramienta / alcance                                   |                   Antes |                 Después |
| ------------------------------------------------------- | ----------------------: | ----------------------: |
| npm audit backend completo                              | 42 (5 altos, 37 medios) | 41 (4 altos, 37 medios) |
| npm audit backend producción                            |   7 (4 altos, 3 medios) |   7 (4 altos, 3 medios) |
| Trivy lockfiles backend + frontend, desarrollo incluido |                      24 | 24 (4 altos, 20 medios) |
| Trivy lockfiles producción                              |                       8 |   8 (4 altos, 4 medios) |
| Trivy configuración                                     |                      15 |                      15 |
| Trivy secretos en alcance escaneado                     |                       0 |                       0 |

Trivy 0.77.0, DB 13/12/2026 19:11:20 UTC. Se solicitó actualización y se confirmó que seguía vigente la misma DB; no contiene una detección de Zod en la comparación anterior. npm contabiliza paquetes/metavulnerabilidades y no es una métrica equivalente a las detecciones Trivy. No se silenciaron auditorías. Los avisos de infraestructura y los cuatro altos de producción de GraphQL Tools/ws permanecen; ver production-readiness.md. Se escanearon los IDs de las imágenes activas y el init de Kafka, con mismos resultados que 017: cada backend 8, frontend 0, pasarela/proxy 51 cada uno, MongoDB 252, PostgreSQL 487, Kafka/init 248 cada uno, KurrentDB 226 y Kafka UI 144. Las limitaciones de cobertura de Alpine y las vulnerabilidades críticas de infraestructura continúan vigentes.

### 007 — Seguimiento

Revisar futuras versiones compatibles de los consumidores, no ejecutar npm audit fix --force, no degradar herramientas ni introducir overrides. Al cambiar una dependencia que tenga script de instalación, revisar su contenido y aprobar la nueva versión explícitamente; las aprobaciones antiguas no deben extenderse a nuevas versiones de manera automática. Mantener denegada la telemetría Scarf. Verificar los resultados de CI, integración Kafka y ARM64 antes de publicar imágenes definitivas. El entorno de infraestructura de producción y los hallazgos de seguridad de aplicación siguen siendo tareas independientes.

Informes locales: %TEMP%/solidarian-supply-_.log, solidarian-supply-audit-{all,prod}.json, solidarian-supply-trivy-{full,prod}.json y solidarian-supply-_-image.json. No se versionan estos informes temporales, datos ni trivy.exe.
