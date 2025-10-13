import os
from typing import Optional

from fastapi import FastAPI, File, Form, UploadFile, Depends
from fastapi.responses import HTMLResponse, JSONResponse
from sqlalchemy.orm import Session
from datetime import date

from ai import get_response_text, get_response_img
import database

from fastapi.staticfiles import StaticFiles

app = FastAPI()

database.create_db_and_tables()

app.mount("/static", StaticFiles(directory="static"), name="static")

# Create an uploads directory if it doesn't exist
if not os.path.exists("uploads"):
    os.makedirs("uploads")


@app.get("/")
async def read_root():
    with open("index.html") as f:
        return HTMLResponse(content=f.read(), status_code=200)


@app.post("/translate")
async def translate(prompt: Optional[str] = Form(None), image: Optional[UploadFile] = File(None), db: Session = Depends(database.get_db)):
    if image and image.filename:
        # Save the uploaded file temporarily
        file_path = f"uploads/{image.filename}"
        with open(file_path, "wb") as buffer:
            buffer.write(await image.read())

        try:
            eng_text, ukr_text, comment, input_tokens, output_tokens = get_response_img(file_path)
        finally:
            os.remove(file_path)
        
        # Save translation
        translation = database.Translation(eng_text=eng_text, ukr_text=ukr_text, comment=comment)
        db.add(translation)

        # Update token usage
        token_usage = db.query(database.TokenUsage).filter(database.TokenUsage.date == date.today()).first()
        if not token_usage:
            token_usage = database.TokenUsage(input_tokens=0, output_tokens=0)
            db.add(token_usage)
        token_usage.input_tokens += input_tokens
        token_usage.output_tokens += output_tokens
        db.commit()

        return JSONResponse(content={"eng_text": eng_text, "ukr_text": ukr_text, "comment": comment, "input_tokens": input_tokens, "output_tokens": output_tokens})
    elif prompt:
        eng_text, ukr_text, comment, input_tokens, output_tokens = get_response_text(prompt)

        # Save translation
        translation = database.Translation(eng_text=eng_text, ukr_text=ukr_text, comment=comment)
        db.add(translation)

        # Update token usage
        token_usage = db.query(database.TokenUsage).filter(database.TokenUsage.date == date.today()).first()
        if not token_usage:
            token_usage = database.TokenUsage(input_tokens=0, output_tokens=0)
            db.add(token_usage)
        token_usage.input_tokens += input_tokens
        token_usage.output_tokens += output_tokens
        db.commit()

        return JSONResponse(content={"eng_text": eng_text, "ukr_text": ukr_text, "comment": comment, "input_tokens": input_tokens, "output_tokens": output_tokens})
    else:
        return {"error": "No prompt or image provided"}

@app.get("/translations")
async def get_translations(db: Session = Depends(database.get_db)):
    translations = db.query(database.Translation).order_by(database.Translation.id.desc()).limit(50).all()
    return translations

@app.get("/token-usage/today")
async def get_today_token_usage(db: Session = Depends(database.get_db)):
    token_usage = db.query(database.TokenUsage).filter(database.TokenUsage.date == date.today()).first()
    if not token_usage:
        return {"input_tokens": 0, "output_tokens": 0}
    return token_usage