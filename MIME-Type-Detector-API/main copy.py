from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import re
from fastapi.middleware.cors import CORSMiddleware # Import CORS middleware
from typing import Dict, Any # Import Dict and Any

app = FastAPI()

# --- CORS Configuration ---
# Add CORS middleware to allow cross-origin requests
# This is necessary for browser-based testing environments
# to communicate with your local server.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins (change in production)
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (GET, POST, etc.)
    allow_headers=["*"],  # Allows all headers
)
# --------------------------


# Revert to a less strict model, similar to the original.
# This model expects a JSON object with an "attachments" key,
# which holds any dictionary (Dict[str, Any]).
class AttachmentRequest(BaseModel):
    attachments: Dict[str, Any]


@app.post("/file")
async def detect_mime_type(data: AttachmentRequest):
    """
    Detects the main MIME type category from a data URI.
    """
    # Safely get the 'url' from the 'attachments' dictionary.
    # This is more robust if the 'attachments' dict doesn't have a 'url'
    # or if 'attachments' itself is missing.
    if not data.attachments or "url" not in data.attachments:
        raise HTTPException(status_code=400, detail="Missing 'attachments.url' in request")

    data_uri = data.attachments["url"]
    
    if not isinstance(data_uri, str):
         raise HTTPException(status_code=400, detail="'attachments.url' must be a string")

    # Regular expression to extract MIME type
    # This regex looks for 'data:' followed by the MIME type (non-greedy)
    # and then ';base64,'
    match = re.match(r"data:(.*?);base64,", data_uri)
    
    if not match:
        return {"type": "unknown"}

    # group(1) captures the (.*?) part
    mime_type = match.group(1) 

    # Map the MIME type to main category
    if mime_type.startswith("image/"):
        file_type = "image"
    elif mime_type.startswith("text/"):
        file_type = "text"
    elif mime_type.startswith("application/"):
        file_type = "application"
    else:
        file_type = "unknown"

    return {"type": file_type}

# A simple root endpoint to check if the server is running
@app.get("/")
def read_root():
    return {"message": "MIME Type Detector API is running. POST to /file"}

