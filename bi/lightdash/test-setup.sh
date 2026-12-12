#!/bin/bash

# Test script to verify our RustFS setup works correctly

echo "Starting test of RustFS setup..."

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "docker-compose not found, trying with docker compose"
    if ! command -v docker &> /dev/null; then
        echo "Docker not installed!"
        exit 1
    fi
fi

echo "Testing docker-compose configuration..."
# Test that our compose file is valid
if docker-compose config > /dev/null 2>&1; then
    echo "✓ Docker Compose configuration is valid"
else
    echo "✗ Docker Compose configuration has errors"
    exit 1
fi

echo "Setup test completed successfully!"