# Switching from MinIO to RustFS

## Why Replace MinIO?

MinIO has been rug-pulled, meaning the project is no longer actively maintained or supported. This presents a risk for production use and requires us to find an alternative solution.

RustFS is an open-source, Apache 2.0-licensed distributed object storage system built in Rust that offers S3 API compatibility. It can be used as a drop-in replacement for MinIO while providing the same functionality with better long-term maintainability.

## What Changed

The LightDash BI stack previously relied on MinIO for S3-compatible object storage. This setup is being replaced with RustFS, which maintains full S3 API compatibility and provides similar features to MinIO without the maintenance concerns.

## Migration Steps

1. Replace the `minio` service in docker-compose.yml with a `rustfs` service
2. Update environment variables for S3 configuration 
3. Adjust port mappings if needed

## Benefits of RustFS

- Fully S3 API compatible (maintains backward compatibility)
- Built with Rust for performance and safety
- Apache 2.0 licensed open source project
- No risk of rug-pull or abandonment like MinIO
- Active community maintenance and development

## Configuration Details

The service configuration is updated to use RustFS while maintaining the same S3 endpoints and credentials that LightDash expects.
