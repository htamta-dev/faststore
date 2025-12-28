from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from minio import Minio
from minio.error import S3Error
import os
import io

load_dotenv()

app = FastAPI(title="Fast Store API")

minio_client = Minio(
    os.getenv('MINIO_ENDPOINT', 'localhost:9000'),
    access_key=os.getenv('MINIO_ACCESS_KEY', 'minioadmin'),
    secret_key=os.getenv('MINIO_SECRET_KEY', 'minioadmin'),
    secure=os.getenv('MINIO_SECURE', 'false').lower() == 'true'
)

BUCKET_NAME = os.getenv('BUCKET_NAME', 'fast-store')

try:
    if not minio_client.bucket_exists(BUCKET_NAME):
        minio_client.make_bucket(BUCKET_NAME)
        print(f"Bucket '{BUCKET_NAME}' created successfully")
except S3Error as e:
    print(f"Error checking/creating bucket: {e}")

@app.get("/")
async def root():
    return {
        "message": "FAST STORE API",
        "endpoints": ["/upload", "/document/{filename}"],
    }

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """ Upload file document """
    try:
        content = await file.read()
        file_size = len(content)
        content_type=file.content_type or 'application/octet-stream'

        minio_client.put_object(
            BUCKET_NAME,
            file.filename,
            io.BytesIO(content),
            file_size,
            content_type
        )

        return {
            "message": "File uploaded successfully",
            "filename": file.filename,
            "size": file_size,
            "content_type": content_type
        }
    
    except S3Error as e:
        raise HTTPException(status_code=500, detail=f"MinIO error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload Error: {str(e)}")

@app.get('/documents')
async def list_documents():
    """ List all documents from the bucket"""
    try:
        objects = minio_client.list_objects(BUCKET_NAME)
        files = [
            {
                "filename": obj.object_name,
                "size": obj.size,
                "last_modified": obj.last_modified.isoformat()
            }
            for obj in objects
        ]
        return {
            "documents": files
        }
    except S3Error as e:
        raise HTTPException(status_code=500, detail=f"Minio error: {str(e)}")

@app.delete('/document/{filename}')
async def delete_document(filename: str):
    """ Delete a document from bucket """
    try:
        minio_client.remove_object(BUCKET_NAME, filename)
        return { "message": f"File '{filename}' delete successfully"}
    except S3Error as e:
        if e.code == "NoSuchKey":
            raise HTTPException(status_code=404, detail="File not Found")
        raise HTTPException(status_code=500, detail=f"MinIO error: {str(e)}")

@app.get('/document/{filename}')
async def get_document(filename: str):
    """ Get document from bucket """
    try:
        response = minio_client.get_object(BUCKET_NAME, filename)
        file_data = response.read()
        response.close()
        response.release_conn()
        stat = minio_client.stat_object(BUCKET_NAME, filename)
        content_type = stat.content_type or "application/octet-stream"

        return StreamingResponse(
            io.BytesIO(file_data),
            media_type=content_type,
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except S3Error as e:
        if e.code == "NoSuchKey":
            raise HTTPException(status_code=404, detail="File not found")
        raise HTTPException(status_code=500, detail=f"MinIO error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Download error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=8000)
