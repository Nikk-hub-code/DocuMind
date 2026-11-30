
from google import genai

from config.settings import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

try:
    print("Available Gemini models:\n")

    for model in client.models.list():
        if "generateContent" in (model.supported_actions or []):
            print(model.name)

finally:
    client.close()
