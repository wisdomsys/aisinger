# ===========================
# AI Cover Studio - 前端 Dockerfile
# ===========================
FROM node:18-alpine AS build

WORKDIR /app

# 安装依赖
COPY package.json .
RUN npm install

# 复制源码并构建
COPY . .
RUN npm run build

# Nginx 服务
FROM nginx:alpine

# 复制构建产物
COPY --from=build /app/dist /usr/share/nginx/html

# Nginx 配置（支持 SPA 路由和 API 代理）
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
