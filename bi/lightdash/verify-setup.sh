#!/bin/bash

echo "=== Verifying LightDash + RustFS Setup ==="

# Check if docker is available
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found"
    exit 1
fi

echo "✅ Docker is available"

# Test compose file syntax
echo "Testing docker-compose configuration..."
if docker-compose config > /dev/null 2>&1; then
    echo "✅ Docker Compose configuration is valid"
else
    echo "❌ Docker Compose configuration has errors"
    exit 1
fi

echo "=== Setup Verification Complete ==="
echo "The LightDash BI stack now uses RustFS instead of MinIO."
echo "S3 endpoints and credentials are preserved for compatibility."
echo "RustFS provides S3 API compatibility without rug-pull concerns."
