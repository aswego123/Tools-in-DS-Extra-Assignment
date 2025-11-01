from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
import re

app = FastAPI()

# Allow any origin (optional for testing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/file")
async def detect_mime_type(request: Request):
    """
    Detect MIME type from a data URI provided in JSON.
    Expected input:
    {
        "attachments": {
            "url": "data:image/png;base64,iVBORw..."
        }
    }
    """
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    # Validate structure
    attachments = data.get("attachments")
    if not attachments or "url" not in attachments:
        raise HTTPException(status_code=400, detail="Missing 'attachments.url' in request")

    data_uri = attachments["url"]
    if not isinstance(data_uri, str) or not data_uri:
        return {"type": "unknown"}

    # Extract MIME type pattern
    match = re.match(r"data:([^;]+);base64,", data_uri.strip())
    if not match:
        return {"type": "unknown"}

    mime_type = match.group(1)

    # Map MIME type prefix to our categories
    if mime_type.startswith("image/"):
        file_type = "image"
    elif mime_type.startswith("text/"):
        file_type = "text"
    elif mime_type.startswith("application/"):
        file_type = "application"
    else:
        file_type = "unknown"

    return {"type": file_type}


@app.get("/")
def root():
    return {"message": "MIME Type Detector API is running. POST to /file"}