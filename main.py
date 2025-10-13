import os
from typing import Optional

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse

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
    if image and image.filename:
        # Save the uploaded file temporarily
        file_path = f"uploads/{image.filename}"
        with open(file_path, "wb") as buffer:
            buffer.write(await image.read())

        try:
            response_text, input_tokens, output_tokens = get_response_img(file_path)
        finally:
            os.remove(file_path)
        
        return JSONResponse(content={"response_text": response_text, "input_tokens": input_tokens, "output_tokens": output_tokens})
    elif prompt:
        response_text, input_tokens, output_tokens = get_response_text(prompt)
        return JSONResponse(content={"response_text": response_text, "input_tokens": input_tokens, "output_tokens": output_tokens})
    else:
        return {"error": "No prompt or image provided"}