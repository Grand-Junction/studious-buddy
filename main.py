import os
import sys
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.call_function import available_functions, call_function


load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if api_key == None:
    raise RuntimeError("api key is missing")

client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()
# Now we can access `args.user_prompt`

messages: list[types.Content] = [
    types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
]


def main():

    for _ in range(20):

        function_results = []

        # call the model, handle responses, etc.
        response = client.models.generate_content(
            model='gemini-2.5-flash', contents=messages, config=types.GenerateContentConfig( 
            tools=[available_functions], system_instruction=system_prompt,
            temperature=0
        ))

        if response.usage_metadata is None:
            raise RuntimeError("metadata is missing")

        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        #ai agent checks for previous responses
        if response.candidates:
            for reply in response.candidates:
                messages.append(reply.content)

        if response.function_calls:
            for obj in response.function_calls:
                function_call_result = call_function(obj, args.verbose)

                if not function_call_result.parts:
                    raise Exception("list should not be empty")
                
                if function_call_result.parts[0].function_response is None:
                    raise Exception("should be FunctionResponse object")

                if function_call_result.parts[0].function_response.response is None:
                    raise Exception("should contain response")
                
                function_results.append(function_call_result.parts[0])

                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")

        else:
            print(response.text)
            return 

        if function_results:
            messages.append(types.Content(role="user", parts=function_results))

    print("Maximum iterations reached")
    sys.exit(1)

if __name__ == "__main__":
    main()
