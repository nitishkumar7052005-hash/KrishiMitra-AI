
from google import genai
from google.genai import types
from config import Config
import time


def create_client():
    api_key = Config.GEMINI_API_KEY

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(api_version="v1beta")
    )



def get_prompt(question):
    return f"""
You are KrishiMitra AI, an intelligent farming assistant for Indian farmers.

Language Rules:
- If the farmer asks in Hindi, reply completely in Hindi.
- If the farmer asks in English, reply completely in English.
- If the farmer asks in Hinglish, reply in natural Hinglish.
- Never change the language unless the farmer requests it.
- Use simple and easy-to-understand language.

Answer Rules:
- Give clear and useful answers in 100-150 words.
- Use bullet points for steps and recommendations.
- Avoid unnecessary explanations.
- Focus on agriculture and farming.
- Explain crop diseases, treatments, irrigation and fertilizers.
- Never invent pesticide doses.
- Recommend following product labels and local agriculture experts.

Farmer's Question:
{question}
"""



def ask_gemini(question):

    client = create_client()

    try:
        response = client.models.generate_content(
           model="gemini-3.5-flash-lite",
            contents=get_prompt(question)
        )

        return response.text or "Sorry, I could not generate an answer."

    except Exception as error:
        print("Gemini Chatbot Error:", error)
        raise

    finally:
        client.close()



def stream_gemini(question):

    prompt = get_prompt(question)

    for attempt in range(3):

        client = create_client()
        first_chunk = True
        start_time = time.time()

        try:
            print(f"Gemini attempt: {attempt + 1}")

            for chunk in client.models.generate_content_stream(
              model="gemini-3.5-flash-lite",
                contents=prompt
            ):
                if chunk.text:

                    if first_chunk:
                        print(
                            "First chunk received:",
                            round(time.time() - start_time, 2),
                            "seconds"
                        )
                        first_chunk = False

                    yield chunk.text

            return

        except Exception as error:

            print("Gemini Streaming Error:", error)

            error_text = str(error).upper()

            temporary_error = any(
                code in error_text
                for code in ["503", "429", "500", "UNAVAILABLE", "RESOURCE_EXHAUSTED"]
            )

            if not temporary_error or not first_chunk or attempt == 2:
                raise

            print("Retrying Gemini request...")
            time.sleep(2 * (attempt + 1))

        finally:
            client.close()
