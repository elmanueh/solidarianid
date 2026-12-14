FROM node:24.24.0-alpine AS builder
WORKDIR /app

# Copiar dependencias
COPY package*.json .npmrc ./
RUN npm ci && npm cache clean --force

# Copiar código fuente
COPY . ./
# Construir Tailwind CSS
RUN npm run build:tailwind

# Construir todas las apps (necesario por las dependencias compartidas)
RUN npm run build -- admin

# Dependencias de producción
FROM node:24.24.0-alpine AS production-deps
WORKDIR /app
COPY package*.json .npmrc ./
RUN npm ci --omit=dev

# Etapa de producción: misma familia Alpine, solo el runtime necesario
FROM alpine:3.25.0@sha256:69447917796609cfd4bc55d0e4989e311549510ca3c5ee4eb768e25dce5f78bc AS production
WORKDIR /app

ENV NODE_ENV=production

# Instalar dumb-init, crear usuario no-root y copiar dependencias de producción
RUN apk add --no-cache dumb-init libstdc++ libatomic ca-certificates \
  && addgroup -g 1001 -S nodejs \
  && adduser -S nestjs -u 1001

# Copiar Node.js y las dependencias de producción desde las etapas anteriores
COPY --from=production-deps /usr/local/bin/node /usr/local/bin/node
COPY --from=production-deps /app/package*.json ./
COPY --from=production-deps /app/node_modules ./node_modules

# Copiar solo la app admin construida
COPY --from=builder --chown=nestjs:nodejs /app/dist/apps/admin ./dist/apps/admin

# Copiar views de la aplicación admin
COPY --from=builder --chown=nestjs:nodejs /app/apps/admin/views ./apps/admin/views

# Copiar archivos estáticos
COPY --from=builder --chown=nestjs:nodejs /app/apps/admin/public ./apps/admin/public

# Copiar el logo solidarian-128x128.png
COPY --from=builder --chown=nestjs:nodejs /app/libs/design-tokens/src/icons/solidarian-128x128.png ./libs/design-tokens/src/icons/solidarian-128x128.png

# Copiar especificaciones gRPC necesarias en runtime
COPY --from=builder --chown=nestjs:nodejs /app/libs/grpc-common/spec ./libs/grpc-common/spec

EXPOSE 3000

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD node -e "require('http').get('http://127.0.0.1:3000/health', r=>process.exit(r.statusCode===200?0:1)).on('error',()=>process.exit(1))"

USER nestjs
ENTRYPOINT ["dumb-init", "--"]
CMD ["node", "dist/apps/admin/main.js"]
