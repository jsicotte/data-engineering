#!/bin/bash

echo "Testing RustFS service setup..."

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "docker-compose not found, trying docker compose"
    if ! command -v docker &> /dev/null; then
        echo "Docker not installed"
        exit 1
    fi
    COMPOSE_CMD="docker compose"
else
    COMPOSE_CMD="docker-compose"
fi

echo "Attempting to start services..."
$COMPOSE_CMD up -d rustfs

# Wait a moment for container to start
sleep 5

# Check if RustFS container is running
echo "Checking RustFS container status:"
docker ps | grep lightdash-rustfs

# Show logs if it's not running properly
if [ $? -ne 0 ]; then
    echo "RustFS container failed to start. Showing logs:"
    docker logs lightdash-rustfs || true
fi

echo "Test complete."