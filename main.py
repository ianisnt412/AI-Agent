import os, sys, argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function


def main():   
   
    load_dotenv()
   
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("API key not found")

    client = genai.Client(api_key=api_key)
    
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    
    generate_content(client, messages, args)


def generate_content(client, messages, args):
    
    for _ in range(20):
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions], system_instruction=system_prompt, temperature=0),
        )

        if response.usage_metadata is None:
            raise RuntimeError("There was a problem with your API call, please investigate and try again")
        
        if response.candidates is not None:
            for candidate in response.candidates:
                if candidate.content is not None:
                    messages.append(candidate.content)


        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        
        if response.function_calls:
            function_results = []
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, args.verbose)
                if not function_call_result.parts:
                    raise Exception("Error: Parts list is empty")
                if function_call_result.parts[0].function_response is None:
                    raise Exception("Error: The function response property is None")
                if function_call_result.parts[0].function_response.response is None:
                    raise Exception("Error: The function result is None")
                function_results.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=function_results))

        else:
            print(f"Response:\n {response.text}")
            return

    else:
        print("The limit of 20 iterations has been reached and no solution has been found, exiting program")
        sys.exit(1)

if __name__ == "__main__":
    main()
