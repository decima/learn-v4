# syntax=docker/dockerfile:1
# Multi-stage build: Hugo Extended + Node 22 + Python generators -> lightweight nginx static site

FROM node:22-bookworm-slim AS builder

ARG HUGO_VERSION=0.147.3

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    ca-certificates \
    python3 \
    python3-yaml \
    && ARCH="$(dpkg --print-architecture)" \
    && curl -fsSL "https://github.com/gohugoio/hugo/releases/download/v${HUGO_VERSION}/hugo_extended_${HUGO_VERSION}_linux-${ARCH}.tar.gz" \
       | tar -xz -C /usr/local/bin hugo \
    && chmod +x /usr/local/bin/hugo \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /site

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

RUN python3 scripts/generate_syllabi.py \
    && hugo --gc --minify --cleanDestinationDir

# Lightweight production image serving public/
FROM nginx:alpine AS serve
COPY --from=builder /site/public /usr/share/nginx/html
EXPOSE 80
