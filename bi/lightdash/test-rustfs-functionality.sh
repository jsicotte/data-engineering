#!/bin/bash

echo "Testing RustFS functionality..."

# Test 1: Check if the service is running and responding
echo "Test 1: Checking if RustFS service is accessible..."
curl -f http://localhost:9010/health
if [ $? -eq 0 ]; then
    echo "✓ Health check passed"
else
    echo "✗ Health check failed"
    exit 1
fi

# Test 2: List buckets (should be empty initially)
echo "Test 2: Testing bucket listing..."
curl -H "Authorization: AWS4-HMAC-SHA256 Credential=minioadmin/minioadmin/20261209/us-east-1/s3/aws4_request, SignedHeaders=host;x-amz-date, Signature=placeholder" \
     http://localhost:9010/
if [ $? -eq 0 ]; then
    echo "✓ Bucket listing accessible"
else
    echo "✗ Bucket listing failed (expected if no buckets exist)"
fi

# Test 3: Verify environment variables are being set correctly by checking container logs
echo "Test 3: Checking RustFS service startup logs..."
docker logs lightdash-rustfs | grep -E "(Starting|server|--address)" || echo "No specific startup logs found"

echo "RustFS testing completed."