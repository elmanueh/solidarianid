FROM node:24.24.0-alpine AS builder
WORKDIR /app

# Copiar dependencias
COPY package*.json .npmrc ./
RUN npm ci && npm cache clean --force

# Copiar código fuente
COPY . ./
# Construir todas las apps
RUN npm run build -- communities
RUN npx tsc -p apps/communities/tsconfig.migrations.json

# Dependencias de producción
FROM node:24.24.0-alpine AS production-deps
WORKDIR /app
COPY package*.json .npmrc ./
RUN npm ci --omit=dev

# Etapa de producción: misma familia Alpine, solo el runtime necesario
FROM alpine:3.25.0@sha256:69447917796609cfd4bc55d0e4989e311549510ca3c5ee4eb768e25dce5f78bc AS production
WORKDIR /app

ENV NODE_ENV=production

# Instalar dumb-init
RUN apk add --no-cache dumb-init libstdc++ libatomic ca-certificates \
  && addgroup -g 1001 -S nodejs \
  && adduser -S nestjs -u 1001

# Copiar Node.js y las dependencias de producción desde las etapas anteriores
COPY --from=production-deps /usr/local/bin/node /usr/local/bin/node
COPY --from=production-deps /app/package*.json ./
COPY --from=production-deps /app/node_modules ./node_modules

# Copiar solo la app communities construida
COPY --from=builder --chown=nestjs:nodejs /app/dist/apps/communities ./dist/apps/communities
COPY --from=builder --chown=nestjs:nodejs /app/libs/grpc-common/spec ./libs/grpc-common/spec

EXPOSE 3002

HEALTHCHECK --interval=30s --timeout=3s --start-period=20s --retries=3 \
  CMD node -e "const s=require('node:net').connect(3002,'127.0.0.1');s.once('connect',()=>{s.end();process.exit(0)});s.once('error',()=>process.exit(1))"

USER nestjs
ENTRYPOINT ["dumb-init", "--"]
CMD ["node", "dist/apps/communities/main.js"]
