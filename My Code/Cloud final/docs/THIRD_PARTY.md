# Third-Party Software and Licenses

This project utilizes the following third-party tools, libraries, and container images. All are used in accordance with their respective open-source licenses.

1.  **Docker & Docker Compose** (Apache License 2.0) - Used for container orchestration and environment reproducibility.
2.  **Floci** (MIT License) - Used as the local AWS cloud emulator (providing SQS and DynamoDB services).
3.  **FastAPI** (MIT License) - Used for building the Python Ingestion API.
4.  **Uvicorn** (BSD License) - The ASGI web server used to run the FastAPI application.
5.  **Boto3** (Apache License 2.0) - The AWS SDK for Python used to interact with the Floci endpoints.
6.  **Redis** (BSD License) - Used for caching and the read-path dashboard (if applicable).
7.  **Python 3.9** (PSF License) - The base Docker image for the custom ingestion and processing services.
8.  **Nginx (alpine)** (BSD License) - Used to serve the static HTML dashboard.