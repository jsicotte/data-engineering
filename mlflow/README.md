# Starting the MLFlow Example
Docker Compose can be used to start the MLFlow UI with MinIO and MySQL: `docker compose up -d`.

The UI image pins MLflow 3.18 on Python 3.12. If you reuse an existing MySQL database
from an older MLflow, back it up and run `mlflow db upgrade <backend-store-uri>` before
starting the server.

# Run the Training
To create the model run: `mlflow run --build-image -A network=mlflow_default .`. It is important to note that this requires that
the MLFLow tracking UI has already been started with Docker Compose. `--build-image` is needed so the
project code is baked into the container image; without it MLflow runs the image unchanged and
cannot find `Example.py`.


# Serve Models
To serve a model with the builtin server first export:
```
export MLFLOW_TRACKING_URI=http://localhost:9000/
export MLFLOW_S3_ENDPOINT_URL=http://localhost:9000/
export AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
export AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
```
Then run the command: `mlflow models serve --no-conda -m s3://my-mlflow-bucket`.

