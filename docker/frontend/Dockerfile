FROM node:26-alpine AS builder

WORKDIR /app

COPY frontend/package*.json ./

RUN npm ci

COPY frontend/ ./

ARG VITE_API_URL=/api
ENV VITE_API_URL=$VITE_API_URL

RUN npm run build


FROM nginx:stable-alpine AS runtime

COPY docker/frontend/nginx.conf \
     /etc/nginx/conf.d/default.conf

COPY --from=builder /app/dist \
     /usr/share/nginx/html

EXPOSE 80

HEALTHCHECK --interval=30s \
    --timeout=5s \
    --retries=3 \
    CMD wget -qO- http://127.0.0.1/healthz || exit 1

CMD ["nginx", "-g", "daemon off;"]
