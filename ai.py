import base64

from dotenv import load_dotenv
from openai import OpenAI
from openai.types.responses import ResponseTextDeltaEvent

load_dotenv()

client = OpenAI()

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")
    

def get_response_text(text):
    stream = client.responses.create(
        model="gpt-5-nano",
        reasoning={"effort": "minimal"},
        instructions="Переклади українськю",
        text={"verbosity": "low"},
        input=[
            {
                "role": "user",
                "content": text,
            }
        ],
        stream=True
    )

    for chunk in stream:
        if isinstance(chunk, ResponseTextDeltaEvent):
            if chunk.delta:
                yield chunk.delta


def get_response_img(img_path):
    base64_img = encode_image(img_path)

    stream = client.responses.create(
        model="gpt-5-nano",
        reasoning={"effort": "minimal"},
        text={"verbosity": "low"},
        input=[
        {
            "role": "user",
            "content": [
                { "type": "input_text", "text": "Переклади українською. Поверни оригінал, переклад і пояснення, якщо потрібно"},
                {
                    "type": "input_image",
                    "image_url": f"data:image/jpeg;base64,{base64_img}",
                    "detail": "low"
                },
            ],
        }
        ],
        stream=True
    )

    for chunk in stream:
        if isinstance(chunk, ResponseTextDeltaEvent):
            if chunk.delta:
                yield chunk.delta