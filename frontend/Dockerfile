# syntax=docker/dockerfile:1
FROM node:22-alpine AS builder

WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm i
COPY frontend .
RUN npm run build

FROM nginx:alpine-slim
COPY --from=builder /app/frontend/dist /usr/share/nginx/html

COPY frontend/scripts/entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh
EXPOSE 5173

CMD ["/usr/local/bin/entrypoint.sh"]
