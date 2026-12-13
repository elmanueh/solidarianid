FROM nginx/nginx-unprivileged:1.30.7-alpine@sha256:0c53a1f2890c3526bfd201440f0fd3970e5b78f80630f58284aad0d34b5ec7bd

RUN rm /etc/nginx/conf.d/default.conf

COPY ./solidarian-http.conf.template /etc/nginx/templates/solidarian-http.conf.template

HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1:8080/healthz

USER 101:101
