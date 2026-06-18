FROM node:22-slim

WORKDIR /app

COPY package.json package-lock.json ./
COPY apps/frontend ./apps/frontend

RUN npm ci

EXPOSE 3000

CMD ["npm", "run", "frontend:dev", "--", "--hostname", "0.0.0.0", "--port", "3000"]
