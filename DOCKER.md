# Docker Setup for Jazz Store

## Quick Start

```bash
# Start the application
docker-compose up -d

# View logs
docker-compose logs -f

# Stop the application
docker-compose down

# Rebuild and restart
docker-compose up -d --build
```

## Access the Application

Once running, the Jazz Store will be available at:
- **URL**: http://localhost:3000
- **Health Check**: http://localhost:3000/health

## Docker Commands Reference

### Build and Run
```bash
# Build and start in detached mode
docker-compose up -d

# Build and start with logs
docker-compose up

# Force rebuild
docker-compose up --build
```

### Managing Containers
```bash
# Stop containers
docker-compose stop

# Start stopped containers
docker-compose start

# Restart containers
docker-compose restart

# Remove containers
docker-compose down

# Remove containers and volumes
docker-compose down -v
```

### Logs and Debugging
```bash
# View logs
docker-compose logs

# Follow logs (real-time)
docker-compose logs -f

# View logs for specific service
docker-compose logs jazz-store

# Execute command in running container
docker-compose exec jazz-store sh
```

### Container Information
```bash
# List running containers
docker-compose ps

# View container resource usage
docker stats jazz-store-app
```

## Architecture

The Docker setup uses:
- **Multi-stage build**:
  - Stage 1: Node.js 20 Alpine for building the React app
  - Stage 2: Nginx Alpine for serving the production build
- **Nginx**: Serves static files and handles SPA routing
- **Port mapping**: Container port 80 → Host port 3000
- **Networks**: Isolated bridge network for the application

## Configuration Files

- `Dockerfile`: Multi-stage build configuration
- `docker-compose.yml`: Service orchestration
- `nginx.conf`: Nginx server configuration
- `.dockerignore`: Files excluded from Docker build

## Troubleshooting

### Port already in use
If port 3000 is already in use, edit `docker-compose.yml` and change:
```yaml
ports:
  - "3000:80"  # Change 3000 to another port
```

### Container won't start
```bash
# Check container logs
docker-compose logs jazz-store

# Rebuild from scratch
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Clear everything and restart
```bash
# Remove containers, networks, and images
docker-compose down --rmi all
docker-compose up -d --build
```

## Production Considerations

- The image is optimized for production with:
  - Gzip compression enabled
  - Static asset caching (1 year)
  - Security headers configured
  - Health check endpoint at `/health`
  - Small image size (~50MB) using Alpine Linux

## Environment Variables

To add environment variables, edit `docker-compose.yml`:
```yaml
environment:
  - NODE_ENV=production
  - API_URL=https://api.example.com
```
