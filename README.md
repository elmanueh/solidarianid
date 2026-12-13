<p align="center">
  <img src="solidarian-id/apps/admin/public/icons/solidarian-128x128.png" alt="SolidarianID Logo" width="128" height="128"/>
</p>

<h1 align="center">SolidarianID</h1>

<p align="center">
  <strong>Plataforma de gestión de voluntariado y causas solidarias del grupo 3</strong>
</p>

<p align="center">
  <a href="https://github.com/fsoladur/SolidarianID">
    <img src="https://img.shields.io/badge/contributors-5-blue?style=for-the-badge" alt="Contributors"/>
  </a>
  <a href="https://github.com/fsoladur/SolidarianID">
    <img src="https://img.shields.io/badge/license-MIT-green?style=for-the-badge" alt="License"/>
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/NestJS-11.0-E0234E?style=for-the-badge&logo=nestjs&logoColor=white" alt="NestJS"/>
  <img src="https://img.shields.io/badge/TypeScript-5.9-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript"/>
  <img src="https://img.shields.io/badge/MongoDB-9.0-47A248?style=for-the-badge&logo=mongodb&logoColor=white" alt="MongoDB"/>
  <img src="https://img.shields.io/badge/PostgreSQL-16-336791?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL"/>
  <img src="https://img.shields.io/badge/Kafka-Latest-231F20?style=for-the-badge&logo=apachekafka&logoColor=white" alt="Kafka"/>
  <img src="https://img.shields.io/badge/Docker-Latest-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker"/>
</p>

---

> [!NOTE]
> En la carpeta `./memorias` se pueden encontrar todas las documentaciones de este proyecto.

## Autores

<table>
  <tr>
    <td align="center">
      <a href="https://github.com/fsoladur">
        <img src="https://github.com/fsoladur.png" width="80px;" alt="Fabián Sola"/><br />
        <sub><b>Fabián Sola</b></sub>
      </a>
    </td>
    <td align="center">
      <a href="https://github.com/pabloperissolano">
        <img src="https://github.com/pabloperissolano.png" width="80px;" alt="Pablo Peris Solano"/><br />
        <sub><b>Pablo Peris</b></sub>
      </a>
    </td>
    <td align="center">
      <a href="https://github.com/Sergiorosliarte">
        <img src="https://github.com/Sergiorosliarte.png" width="80px;" alt="Sergio Ros"/><br />
        <sub><b>Sergio Ros</b></sub>
      </a>
    </td>
    <td align="center">
      <a href="https://github.com/elmanueh">
        <img src="https://github.com/elmanueh.png" width="80px;" alt="Manuel Bernabé"/><br />
        <sub><b>Manuel Bernabé</b></sub>
      </a>
    </td>
    <td align="center">
      <a href="https://github.com/Zerep0">
        <img src="https://github.com/Zerep0.png" width="80px;" alt="Antonio Pérez"/><br />
        <sub><b>Antonio Pérez</b></sub>
      </a>
    </td>
  </tr>
</table>

---

## Tabla de Contenidos

- [Autores](#autores)
- [Tabla de Contenidos](#tabla-de-contenidos)
- [Descripción](#descripción)
- [Arquitectura](#arquitectura)
- [Despliegue en local](#despliegue-en-local)
  - [Requisitos previos](#requisitos-previos)
  - [Clona el repositorio](#clona-el-repositorio)
  - [Docker](#docker)
    - [1. Configurar variables de entorno](#1-configurar-variables-de-entorno)
    - [2. Iniciar el entorno](#2-iniciar-el-entorno)
    - [3. Generación de datos ficticios](#3-generación-de-datos-ficticios)
    - [4. Detener el entorno](#4-detener-el-entorno)
  - [Desarrollo nativo](#desarrollo-nativo)
  - [Reiniciar los datos](#reiniciar-los-datos)
- [Variables de Entorno](#variables-de-entorno)
- [Uso](#uso)
  - [Credenciales de prueba](#credenciales-de-prueba)
  - [Endpoints principales](#endpoints-principales)
- [Testing](#testing)
- [Stack Tecnológico](#stack-tecnológico)
  - [Tecnologías Principales](#tecnologías-principales)
  - [Librerías destacadas](#librerías-destacadas)
- [Créditos y Licencia](#créditos-y-licencia)
  - [Licencia](#licencia)

---

## Descripción

**SolidarianID** es una plataforma integral para la gestión de voluntariado y causas solidarias, desarrollada para la organización "Voluntarios Sin Fronteras". El sistema permite:

- **Identidad Digital Única**: Cada voluntario cuenta con un ID único y un historial de participación.
- **Gestión de Comunidades**: Creación y administración de grupos con intereses comunes.
- **Causas Solidarias**: Vinculadas a los Objetivos de Desarrollo Sostenible (ODS) de la ONU.
- **Acciones Benéficas**: Proyectos concretos con objetivos cuantificables.
- **Eventos**: Actividades presenciales para dar visibilidad a las causas.
- **Panel de Administración**: Interfaz web para la gestión y validación de solicitudes.

El proyecto sigue los principios de **Clean Architecture**, **Hexagonal Architecture** y **Domain-Driven Design (DDD)** y comunicación por eventos mediante **Apache Kafka**.

---

## Arquitectura

El sistema cumple la siguiente arquitectura:

![Diagrama de Arquitectura](./out/docs/architecture/diagrams/C2-Container-SolidarianID.png)

---

## Despliegue en local

### Requisitos previos

- **Node.js** 24 LTS (versión de referencia en `.node-version`)
- **npm** 11.21.3 (incluido en Node.js 24.24.0; backend)
- **Docker** y **Docker Compose**
- **Git**
- **pnpm** 11.0.8 (frontend; mediante Corepack)

> [!IMPORTANT]
> El proyecto admite dos modos de ejecución: desarrollo nativo y Docker. Ambos reutilizan la misma infraestructura. No ejecutes los dos a la vez. KurrentDB utiliza por ahora una imagen AMD64 fijada por digest.

### Clona el repositorio

```bash
git clone https://github.com/fsoladur/SolidarianID.git
cd SolidarianID
```

---

### Docker

Ejecuta todas las aplicaciones compiladas con `NODE_ENV=production` y migraciones automáticas.

#### 1. Configurar variables de entorno

Configura `solidarian-id/.env` con las credenciales de infraestructura, JWT, sesiones, Google OAuth, VAPID y Pexels. Las principales variables de conexión son:

```env
FRONTEND_PORT=4000
FRONTEND_URL=http://localhost:4000
NEXT_INTERNAL_GATEWAY_URL=http://nginx:8080
USERS_UPSTREAM=http://users-app:3001
COMMUNITIES_UPSTREAM=http://communities-app:3002
ADMIN_UPSTREAM=http://admin-app:3000
ADMIN_PORT=3005
```

Autoriza `http://localhost:4000/api/auth/google/callback` en Google OAuth. Si cambias el puerto público, actualiza también las URLs y la URI autorizada.

#### 2. Iniciar el entorno

```bash
cd solidarian-id
npm run docker
```

Vuelve a ejecutar el comando para reconstruir las imágenes tras modificar el código.

#### 3. Generación de datos ficticios

```bash
npm run db:seed
```

Consulta las [credenciales de prueba](#credenciales-de-prueba) para acceder al panel de administración. Las solicitudes de comunidades, causas y acciones deben ser validadas por un administrador.

#### 4. Detener el entorno

```bash
npm run docker:down
```

### Desarrollo nativo

Las aplicaciones se ejecutan con `NODE_ENV=development`, hot reload y TypeORM synchronize, sin migraciones automáticas. Docker ejecuta únicamente la infraestructura.

Configura `solidarian-id/.env.development` con las credenciales necesarias y las conexiones desde el host:

```env
NODE_ENV=development
FRONTEND_URL=http://localhost:4000
POSTGRES_HOST=localhost
MONGO_HOST=localhost
KAFKA_BROKERS=localhost:9092
EVENT_STORE_URL=kurrentdb://localhost:2113?tls=false
API_BASE_COMMUNITIES_INTERNAL_URL=http://localhost:3002/
USERS_UPSTREAM=http://host.docker.internal:3001
COMMUNITIES_UPSTREAM=http://host.docker.internal:3002
ADMIN_UPSTREAM=http://host.docker.internal:3005
ADMIN_PORT=3005
USERS_PORT=3001
COMMUNITIES_PORT=3002
```

Desde `solidarian-id`, instala las dependencias e inicia la infraestructura:

```bash
npm ci
npm run docker:infra
```

Ejecuta cada microservicio en una terminal independiente:

```bash
npm run start:dev -- admin
npm run start:dev -- users
npm run start:dev -- communities
```

Configura `solidarian-frontend/.env.development`:

```env
NEXT_INTERNAL_GATEWAY_URL=http://localhost:8090
```

Desde `solidarian-frontend`:

```bash
corepack pnpm install --frozen-lockfile
corepack pnpm dev
```

Para detener las aplicaciones, pulsa Ctrl+C y ejecuta `npm run docker:infra:down` desde el backend. Las migraciones manuales están disponibles mediante `mig:gen:users`, `mig:gen:communities`, `mig:run:users` y `mig:run:communities`.

### Reiniciar los datos

Si cambias entre synchronize y migraciones, detén los procesos nativos y reinicializa los volúmenes desde `solidarian-id`:

```bash
docker compose -f docker-compose.yml -f docker-compose.apps.yml down -v
```

**Atención:** este comando elimina los datos de las bases de datos del proyecto.

---

## Variables de Entorno

| Variable           | Descripción                                                   |
| ------------------ | ------------------------------------------------------------- |
| `NODE_ENV`         | Modo de ejecución: desarrollo nativo, imagen compilada o test |
| `SESSION_SECRET`   | Clave secreta para las sesiones HTTP                          |
| `ADMIN_PORT`       | Puerto del servicio de administración                         |
| `USERS_PORT`       | Puerto del servicio de usuarios                               |
| `COMMUNITIES_PORT` | Puerto del servicio de comunidades                            |
| `POSTGRES_*`       | Configuración de PostgreSQL                                   |
| `MONGO_*`          | Configuración de MongoDB                                      |
| `KAFKA_*`          | Configuración de Apache Kafka                                 |

---

## Uso

### Credenciales de prueba

Una vez inicializado el sistema, puedes acceder al panel de administración con estas cuentas de prueba:

| #   | Nombre                  | Email                               | Teléfono     | Contraseña       |
| --- | ----------------------- | ----------------------------------- | ------------ | ---------------- |
| 1   | Sergio García Martínez  | `sergio.garcia@solidarianid.org`    | +34612345001 | `Admin2024!Pass` |
| 2   | Fabián Rodríguez López  | `fabian.rodriguez@solidarianid.org` | +34612345002 | `Admin2024!Pass` |
| 3   | Pablo Fernández Sánchez | `pablo.fernandez@solidarianid.org`  | +34612345003 | `Admin2024!Pass` |
| 4   | Antonio Martín González | `antonio.martin@solidarianid.org`   | +34612345004 | `Admin2024!Pass` |
| 5   | Manuel Pérez Ruiz       | `manuel.perez@solidarianid.org`     | +34612345005 | `Admin2024!Pass` |

### Endpoints principales

- **Panel Admin**: `http://localhost:3005/login`
- **API Users**: `http://localhost:3001/api`
- **API Communities**: `http://localhost:3002/api`
- **Frontend**: `http://localhost:4000`
- **Kafka UI**: `http://localhost:8089`
- **Swagger Users**: `http://localhost:4000/api/users/docs`
- **Swagger Communities**: `http://localhost:4000/api/communities/docs`
- **GraphQL**: `http://localhost:4000/graphql`

HTTP es compatible con el entorno local; fuera de localhost, PWA y Web Push requieren HTTPS. No expongas los puertos de infraestructura a Internet.

---

## Testing

Para iniciar o detener la infraestructura de testing, utiliza `npm run docker:test` y `npm run docker:test:down` (configuración `.env.test`). Los documentos de las asignaturas se conservan como referencia histórica.

El proyecto incluye una estrategia de testing completa:

```bash
# Tests unitarios
npm run test

# Tests unitarios por servicio
npm run test:admin
npm run test:users
npm run test:communities

# Tests E2E
npm run test:e2e

# Tests de integración
npm run test:integration

# Tests de mutación (Stryker)
npm run test:mutation

# Cobertura completa
npm run test:all:coverage
```

---

## Stack Tecnológico

### Tecnologías Principales

| Tecnología       | Versión | Descripción                                            |
| ---------------- | ------- | ------------------------------------------------------ |
| **NestJS**       | 11.0    | Framework backend modular para Node.js                 |
| **TypeScript**   | 5.9     | Lenguaje de programación tipado                        |
| **MongoDB**      | 9.0     | Base de datos NoSQL para documentos flexibles          |
| **PostgreSQL**   | 16      | Base de datos relacional para datos transaccionales    |
| **Apache Kafka** | Latest  | Broker de mensajería para eventos entre microservicios |
| **Docker**       | Latest  | Contenedorización de servicios                         |
| **Handlebars**   | 8.0     | Motor de plantillas para el panel admin                |
| **TailwindCSS**  | 4.1     | Framework CSS utility-first                            |
| **Jest**         | 30.0    | Framework de testing                                   |
| **Cypress**      | 15.8    | Testing E2E                                            |

### Librerías destacadas

- **class-validator** / **class-transformer**: Validación de DTOs
- **Mongoose**: ODM para MongoDB
- **TypeORM**: ORM para PostgreSQL
- **KafkaJS**: Cliente de Kafka para Node.js
- **bcrypt**: Hashing de contraseñas
- **express-session**: Gestión de sesiones HTTP
- **Chart.js**: Visualización de métricas
- **PDFKit**: Generación de informes PDF

---

## Créditos y Licencia

**SolidarianID** ha sido desarrollado como parte de un Trabajo conjunto entre varias asignaturas en el contexto del Máster de Ingeniería del Software de la Universidad de Murcia.

### Licencia

Este proyecto está bajo la licencia especificada en el archivo [LICENSE](./LICENSE).

---

<p align="center">
  <strong>🌍 Voluntarios Sin Fronteras - SolidarianID Grupo 3© 2026</strong>
</p>
