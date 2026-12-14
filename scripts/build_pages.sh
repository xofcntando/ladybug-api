#!/usr/bin/env bash
# Builds the Cloudflare Pages output: the static site at / and again under /ui (the console links /ui/...).
set -euo pipefail
rm -rf dist && mkdir -p dist
cp -r static/. dist/
mkdir -p dist/ui && cp -r static/. dist/ui/
cp cloudflare/_routes.json cloudflare/_redirects dist/
echo "dist ready: $(find dist -type f | wc -l) files"
