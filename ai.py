import base64
from pydantic import BaseModel, Field

from dotenv import load_dotenv
from openai import OpenAI

class ModelResponse(BaseModel):
    eng_text: str = Field(description='Текст із запиту користувача')
    ukr_text: str = Field(description='Переклад тексту українською.')
    explanation: str = Field(description='Якщо переклади дійсно вимагає додаткового пояснення чи важливих альтернативних варіантів')

load_dotenv()

client = OpenAI()


def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def get_response_text(text):
    response = client.responses.parse(
        model="gpt-5-mini",
        reasoning={"effort": "minimal"},
        instructions="Ти - перекладач з англійської мови на українську. Якщо переклади вимагає пояснень, додай",
        text={"verbosity": "low"},
        input=[
            {
                "role": "user",
                "content": text,
            }
        ],
        stream=False,
        text_format=ModelResponse
    )

    event = response.output_parsed
    return event.eng_text, event.ukr_text, event.explanation, response.usage.input_tokens, response.usage.output_tokens


def get_response_img(img_path):
    base64_img = encode_image(img_path)

    response = client.responses.parse(
        model="gpt-5-mini",
        reasoning={"effort": "low"},
        text={"verbosity": "low"},
        input=[
            {
                "role": "user",
                "content": [
                    {"type": "input_text", "text": "Ти - перекладач з англійської мови на українську. Якщо переклади вимагає пояснень, додай"},
                    {
                        "type": "input_image",
                        "image_url": f"data:image/jpeg;base64,{base64_img}",
                        "detail": "low"
                    },
                ],
            }
        ],
        stream=False,
        text_format=ModelResponse
    )

    event = response.output_parsed
    return event.eng_text, event.ukr_text, event.explanation, response.usage.input_tokens, response.usage.output_tokens
