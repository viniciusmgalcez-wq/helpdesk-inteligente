# Build
FROM node:22-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY . .
RUN npm run build

# Serve — nginx unprivileged (UID 101), escuta 8080
FROM nginxinc/nginx-unprivileged:1.27-alpine
USER root
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
RUN chown -R nginx:nginx /usr/share/nginx/html \
    && chown nginx:nginx /etc/nginx/conf.d/default.conf \
    && chmod 644 /etc/nginx/conf.d/default.conf
USER nginx
EXPOSE 8080
