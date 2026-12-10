# Arquivos de referência — Docker

## docker-compose.yml (raiz)
```yaml
services:
  db:
    image: postgres:17-alpine
    restart: unless-stopped
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: ${POSTGRES_DB}
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER} -d ${POSTGRES_DB}"]
      interval: 5s
      timeout: 5s
      retries: 10
    networks: [backend]

  api:
    build: ./backend
    restart: unless-stopped
    environment:
      DATABASE_URL: postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@db:5432/${POSTGRES_DB}?schema=public
      JWT_SECRET: ${JWT_SECRET}
      JWT_REFRESH_SECRET: ${JWT_REFRESH_SECRET}
      JWT_EXPIRES_IN: 15m
      JWT_REFRESH_EXPIRES_IN: 7d
      CORS_ORIGIN: http://localhost
      SEED_ADMIN_EMAIL: ${SEED_ADMIN_EMAIL}
      SEED_ADMIN_PASSWORD: ${SEED_ADMIN_PASSWORD}
      PORT: 3000
    depends_on:
      db:
        condition: service_healthy
    healthcheck:
      test: ["CMD-SHELL", "wget -qO- http://localhost:3000/api/v1/health || exit 1"]
      interval: 10s
      timeout: 5s
      retries: 10
    networks: [backend, frontend]

  web:
    build:
      context: ./frontend
      args:
        VITE_API_URL: /api/v1
    restart: unless-stopped
    ports:
      - "80:80"
    depends_on:
      api:
        condition: service_healthy
    networks: [frontend]

  adminer:
    image: adminer
    profiles: [tools]
    ports: ["8080:8080"]
    networks: [backend]

volumes:
  pgdata:

networks:
  backend:
  frontend:
```
> O healthcheck da api exige um endpoint `GET /api/v1/health` marcado com `@Public()` (ou `@nestjs/terminus`).

## .env.example (raiz)
```
POSTGRES_USER=app
POSTGRES_PASSWORD=trocar
POSTGRES_DB=app
JWT_SECRET=trocar-por-valor-aleatorio-longo
JWT_REFRESH_SECRET=trocar-por-outro-valor-aleatorio
SEED_ADMIN_EMAIL=admin@exemplo.com
SEED_ADMIN_PASSWORD=Admin@123
```

## backend/Dockerfile
```dockerfile
# ---- build ----
FROM node:22-alpine AS build
WORKDIR /app
COPY package*.json ./
COPY prisma ./prisma
RUN npm ci
COPY . .
RUN npx prisma generate && npm run build && npm prune --omit=dev

# ---- runtime ----
FROM node:22-alpine
WORKDIR /app
ENV NODE_ENV=production
RUN apk add --no-cache openssl
COPY --from=build --chown=node:node /app/node_modules ./node_modules
COPY --from=build --chown=node:node /app/dist ./dist
COPY --from=build --chown=node:node /app/prisma ./prisma
COPY --from=build --chown=node:node /app/package.json ./
USER node
EXPOSE 3000
CMD ["sh", "-c", "npx prisma migrate deploy && node dist/main.js"]
```
> `npm prune --omit=dev` remove o CLI `prisma`; mantenha `prisma` em `dependencies` (não em devDependencies) para que `migrate deploy` funcione no runtime. Para o seed em runtime, compile `seed.ts` no build ou mantenha `ts-node`/`tsx` em dependencies.

## backend/.dockerignore e frontend/.dockerignore
```
node_modules
dist
.env
.git
coverage
```

## frontend/Dockerfile
```dockerfile
FROM node:22-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
ARG VITE_API_URL=/api/v1
ENV VITE_API_URL=$VITE_API_URL
RUN npm run build

FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
```

## frontend/nginx.conf
```nginx
server {
  listen 80;
  root /usr/share/nginx/html;
  index index.html;

  location /api/ {
    proxy_pass http://api:3000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
  }

  location / {
    try_files $uri $uri/ /index.html;
  }

  location ~* \.(js|css|png|svg|woff2?)$ {
    expires 30d;
    add_header Cache-Control "public, immutable";
  }
}
```

## docker-compose.override.yml (desenvolvimento)
```yaml
services:
  db:
    ports: ["5432:5432"]
  api:
    build:
      target: build
    command: sh -c "npx prisma migrate dev && npm run start:dev"
    volumes:
      - ./backend:/app
      - /app/node_modules
    ports: ["3000:3000"]
```
