import os
import argparse
from dotenv import load_dotenv
from google import genai 
from google.genai import types
from prompts import system_prompt
from call_functions import available_functions, call_function

# import time
# time.sleep(30)

def main():
    load_dotenv() 
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in environment variables.")

    client = genai.Client(api_key=api_key)
    
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="The prompt to send to the model")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
    
    for _ in range(20):
        response, messages = generate_response(client, messages, verbose=args.verbose)
        
        if not response.function_calls:
            print("Response:")
            print(response.text)
            return
    
    print("Reached maximum number of iterations without a final response.")
    exit(1)
    

def generate_response(client, messages, verbose=False):
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt, temperature=0),  
        )

    if not response.usage_metadata:
        raise RuntimeError("No usage metadata found in the response.")

    if verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
    
    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)

    function_responses = []
    for function_call in (response.function_calls or []):
        function_call_results = call_function(function_call, verbose=verbose)
        if not function_call_results.parts:
            raise Exception("No parts found in function call results.")
        if not isinstance(function_call_results.parts[0].function_response, types.FunctionResponse):
            raise Exception(f"Function response is not of type FunctionResponse: {type(function_call_results.parts[0].function_response)}")
        if function_call_results.parts[0].function_response.response is None:
            raise Exception("Function response is None.")
        
        function_responses.append(function_call_results.parts[0])
        if verbose:
            print(f"-> {function_call_results.parts[0].function_response.response}")

    if function_responses:
        messages.append(types.Content(
            role="user",
            parts=function_responses
        ))

    return response, messages
    


if __name__ == "__main__":
    main()
