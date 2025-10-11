import os
import shutil
from typing import Optional

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import HTMLResponse

from ai import get_response_text, get_response_img

from fastapi.staticfiles import StaticFiles

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

# Create an uploads directory if it doesn't exist
if not os.path.exists("uploads"):
    os.makedirs("uploads")


@app.get("/")
async def read_root():
    with open("index.html") as f:
        return HTMLResponse(content=f.read(), status_code=200)


@app.post("/translate")
async def translate(prompt: Optional[str] = Form(None), image: Optional[UploadFile] = File(None)):
    if image:
        # Save the uploaded file temporarily
        file_path = f"uploads/{image.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)

        # Get the response from the AI model
        response = get_response_img(file_path)

        # Clean up the uploaded file
        os.remove(file_path)
    elif prompt:
        response = get_response_text(prompt)
    else:
        return {"error": "No prompt or image provided"}

    print(response)
    return response