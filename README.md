# FastAPI MinIO Document Server

A simple FastAPI server for uploading and retrieving documents using MinIO as S3-compatible storage.

## Prerequisites

- Python 3.9+
- uv (install with `curl -LsSf https://astral.sh/uv/install.sh | sh`)
- Docker and Docker Compose

## Setup Instructions

### 1. Start MinIO with Docker

```bash
docker-compose up -d
```

This will start MinIO on:
- API: `http://localhost:9000`
- Console: `http://localhost:9001` (login with minioadmin/minioadmin)

### 2. Configure Environment Variables

```bash
# Copy the example env file
cp .env.example .env

# Edit .env with your actual credentials
# For local development, the defaults work fine
```

**Important**: Never commit your `.env` file to git! It's already in `.gitignore`.

### 3. Initialize the project with uv

```bash
# Sync dependencies (installs python-dotenv too)
uv sync
```

### 4. Create the main.py file

Copy the FastAPI server code into `main.py`

### 5. Run the server

```bash
# Using uv
uv run python main.py

# Or with uvicorn directly
uv run uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Upload a document
```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@/path/to/your/document.pdf"
```

### Get a document
```bash
curl "http://localhost:8000/document/document.pdf" --output downloaded.pdf
```

### List all documents
```bash
curl "http://localhost:8000/documents"
```

### Delete a document
```bash
curl -X DELETE "http://localhost:8000/document/document.pdf"
```

## Interactive API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Configuration

Environment variables in `.env`:

| Variable | Description | Default |
|----------|-------------|---------|
| `MINIO_ENDPOINT` | MinIO server address | `localhost:9000` |
| `MINIO_ACCESS_KEY` | MinIO access key | `minioadmin` |
| `MINIO_SECRET_KEY` | MinIO secret key | `minioadmin` |
| `MINIO_SECURE` | Use HTTPS | `false` |
| `MINIO_BUCKET_NAME` | Bucket name for documents | `documents` |

**Security Note**: Change the default credentials in production!

## Testing

You can test the API using the Swagger UI at `http://localhost:8000/docs` or use curl commands as shown above.

## Stopping the Services

```bash
# Stop MinIO
docker-compose down

# Stop FastAPI (Ctrl+C in the terminal)
```