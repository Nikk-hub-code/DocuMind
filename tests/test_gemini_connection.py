
import time

from google import genai
from google.genai import types, errors

from config.settings import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    validate_settings
)


def test_gemini_connection():

    client = None

    try:
        # Validate application settings
        validate_settings()

        # Configure retry behavior
        retry_options = types.HttpRetryOptions(
            attempts=5,
            initial_delay=2.0,
            max_delay=16.0,
            exp_base=2.0,
            jitter=0.2,
            http_status_codes=[408, 429, 500, 502, 503, 504]
        )

        # Initialize Gemini client
        client = genai.Client(
            api_key=GEMINI_API_KEY,
            http_options=types.HttpOptions(
                retry_options=retry_options
            )
        )

        print(f"\nUsing Gemini model: {GEMINI_MODEL}")
        print("Sending test request...\n")

        # Generate response
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=(
                "Explain Retrieval Augmented Generation "
                "in exactly 3 simple sentences."
            )
        )

        print("Gemini API Response:")
        print(response.text)

        print("\nGemini API connection successful!")

    except errors.APIError as error:

        print("\nGemini API returned an error.")
        print("Status code:", error.code)
        print("Message:", error.message)

    except Exception as error:

        print("\nUnexpected error occurred:")
        print(error)

    finally:
        if client is not None:
            client.close()


if __name__ == "__main__":
    test_gemini_connection()
