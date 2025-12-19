import os
import sys
from google import genai
from google.genai import types
from dotenv import load_dotenv
import argparse
from prompts import system_prompt
from call_function import available_functions, call_function
from config import MAX_ITERS

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        raise Exception("Gemini API Key not found")
    
    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="AI Coding Assistant")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    if args.verbose:
        print(f"User prompt: {messages[0].parts[0].text}")

    iter = 0
    while True:
        iter += 1
        if iter > MAX_ITERS:
            print(f"Maximum iterations ({MAX_ITERS}) reached.")
            sys.exit(1)
        try:
            agent_response = generate_content(client, messages, args.verbose)
            if agent_response:
                print("Final Response")
                print(agent_response)
                break            
        except Exception as e:
            print(f"Error during execution: {e}")


def generate_content(client, messages, verbose):
    response = client.models.generate_content(model='gemini-2.5-flash', contents=messages, config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt))
    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)

    if response.usage_metadata:
        prompt_token = response.usage_metadata.prompt_token_count
        response_token = response.usage_metadata.candidates_token_count

        if verbose:
            print(f"Prompt tokens: {prompt_token}")
            print(f"Response tokens: {response_token}")    
    else:
        raise RuntimeError("Null API Response")

    if not response.function_calls:
        return response.text

    function_response_list = []
    for function_call_part in response.function_calls:
        function_call_result = call_function(function_call_part, verbose)
        if not function_call_result.parts or not function_call_result.parts[0].function_response:
            raise Exception("Exception: Function call result empty")
        
        function_response_list.append(function_call_result.parts[0])
        
        if verbose:
            print(f"-> {function_call_result.parts[0].function_response.response}")

    if not function_response_list:
        raise Exception("no function response generated. Exiting")
    
    function_message = types.Content(role='user', parts=function_response_list)
    messages.append(function_message)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(e)
