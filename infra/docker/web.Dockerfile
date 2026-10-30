FROM node:26.12-alpine AS workspace

RUN corepack enable && corepack prepare pnpm@11.22.0 --activate
WORKDIR /workspace

COPY package.json pnpm-workspace.yaml tsconfig.base.json ./
COPY apps/web/package.json apps/web/package.json
COPY apps/mobile/package.json apps/mobile/package.json
COPY packages/api-client/package.json packages/api-client/package.json
COPY packages/ehrfire-client/package.json packages/ehrfire-client/package.json
COPY packages/contracts/package.json packages/contracts/package.json
COPY packages/design-tokens/package.json packages/design-tokens/package.json
COPY packages/test-fixtures/package.json packages/test-fixtures/package.json
RUN pnpm install --no-frozen-lockfile

COPY apps/web apps/web
COPY packages/api-client packages/api-client
COPY packages/ehrfire-client packages/ehrfire-client
COPY packages/contracts packages/contracts
COPY packages/design-tokens packages/design-tokens

FROM workspace AS development
EXPOSE 3000
CMD ["pnpm", "--filter", "@hipercare/web", "dev"]

FROM workspace AS build
RUN pnpm --filter @hipercare/web... build

FROM caddy:2.10-alpine AS production
COPY infra/docker/web.Caddyfile /etc/caddy/Caddyfile
COPY --from=build /workspace/apps/web/dist /srv
EXPOSE 3000
HEALTHCHECK --interval=10s --timeout=3s --retries=10 CMD wget -qO- http://localhost:3000/
