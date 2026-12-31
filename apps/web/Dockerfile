FROM node:20-alpine AS base

WORKDIR /app

FROM base AS builder

RUN apk add --no-cache python3

COPY package.json package-lock* ./

RUN npm install

COPY . .

RUN npm run build

FROM base AS runtime

WORKDIR /app

COPY --from=builder /app/.next ./.next
COPY --from=builder /app/public ./public

EXPOSE 3000

CMD ["npm", "start"]