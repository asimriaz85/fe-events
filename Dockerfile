# Build stage
FROM node:20-alpine AS builder

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci

# Copy source code
COPY . .

# Build the app
RUN npm run build

# Production stage
FROM nginx:alpine

# Copy built files from builder stage
COPY --from=builder /app/dist /usr/share/nginx/html

# Copy nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Expose port 80
EXPOSE 80

# Default API URL (can be overridden at runtime)
ENV API_URL=/api

# Substitute env var at container startup and start nginx
CMD ["/bin/sh", "-c", "sed -i \"s|__API_URL__|${API_URL}|g\" /usr/share/nginx/html/config.js && nginx -g 'daemon off;'"]

