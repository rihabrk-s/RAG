FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci

ARG VITE_BACKEND_URL=http://localhost:4000/api
ARG VITE_RAG_URL=http://localhost:8000
ENV VITE_BACKEND_URL=$VITE_BACKEND_URL
ENV VITE_RAG_URL=$VITE_RAG_URL

COPY . .
RUN npm run build

FROM nginx:alpine AS runner
RUN apk add --no-cache wget
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 3000
CMD ["nginx", "-g", "daemon off;"]
