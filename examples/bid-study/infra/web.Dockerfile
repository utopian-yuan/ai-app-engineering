FROM node:24-alpine AS build
WORKDIR /src
COPY web/package.json web/package-lock.json ./
RUN npm ci
COPY web/ ./
RUN ./node_modules/.bin/vite build

FROM nginx:stable-alpine
COPY --from=build /src/dist/ /usr/share/nginx/html/
COPY infra/default.conf /etc/nginx/conf.d/default.conf
