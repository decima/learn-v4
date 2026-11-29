# syntax=docker/dockerfile:1
# Multi-stage build: Quarto + Typst + Python generators -> lightweight nginx static site

FROM python:3.12-slim-bookworm AS builder

ARG QUARTO_VERSION=1.6.42

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    ca-certificates \
    && pip install --no-cache-dir pyyaml \
    && ARCH="$(dpkg --print-architecture)" \
    && curl -fsSL "https://github.com/quarto-dev/quarto-cli/releases/download/v${QUARTO_VERSION}/quarto-${QUARTO_VERSION}-linux-${ARCH}.deb" -o /tmp/quarto.deb \
    && dpkg -i /tmp/quarto.deb \
    && rm -f /tmp/quarto.deb \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /site
COPY . .

RUN python3 scripts/generate_syllabi.py \
    && python3 scripts/generate_polycopies.py \
    && quarto render

# Lightweight production image serving _site/
FROM nginx:alpine AS serve
COPY --from=builder /site/_site /usr/share/nginx/html
EXPOSE 80
