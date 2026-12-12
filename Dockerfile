# Static frontend served by unprivileged nginx
FROM nginxinc/nginx-unprivileged:1.27-alpine

LABEL org.opencontainers.image.title="ai-based-oral-cancer-detection" \
      org.opencontainers.image.description="Oral cancer awareness and preliminary AI screening frontend" \
      org.opencontainers.image.source="https://github.com/swamiom10/ai-based-oral-cancer-detection"

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html script.js style.css /usr/share/nginx/html/

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget -q --spider http://127.0.0.1:8080/healthz || exit 1
