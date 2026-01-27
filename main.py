import os
from dotenv import load_dotenv
from google import genai 


def main():
    load_dotenv() 
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in environment variables.")

    clients = genai.Client(api_key=api_key)
    response = clients.models.generate_content(
        model="gemini-2.5-flash",
        contents="Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."
        )

    print("Response from Gemini API:")
    print(response.text)

if __name__ == "__main__":
    main()
