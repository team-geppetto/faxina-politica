# Multi-stage build: compile the Vite/React app, then serve it statically with
# nginx. Build context is the repository root (see docker-compose.yml) so this
# Dockerfile can stay self-contained under frontend/.
FROM node:22-alpine AS build
WORKDIR /app/frontend

# Install dependencies first for better layer caching.
COPY frontend/package.json ./
RUN npm install

# Copy sources and build. database.json is provided at runtime via a mounted
# volume, so the prebuild copy step simply no-ops here.
COPY frontend/ ./
RUN npm run build

FROM nginx:1.27-alpine AS serve
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/frontend/dist /usr/share/nginx/html
# /usr/share/nginx/html/data is mounted read-only from the repo's data/ dir.
EXPOSE 80
