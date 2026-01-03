import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import system_prompt
from functions.call_function import available_functions, call_function

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("no api key")

    client = genai.Client(api_key=api_key)

    model = "gemini-2.5-flash"
    args = parse()
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    config=types.GenerateContentConfig(
        tools=[available_functions], system_instruction=system_prompt
    )

    for _ in range(20):
        generated_content = client.models.generate_content(model = model, contents = messages, config=config)

        if "candidates" in generated_content:
            for candidate in generated_content.candidates:
                messages.append(candidate.content)


        if not generated_content.usage_metadata:
            raise RuntimeError("no generated_content.usage_metadata")

        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {generated_content.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {generated_content.usage_metadata.candidates_token_count}")
        
        function_results = []
        if generated_content.function_calls:
            for function_call in generated_content.function_calls:
                print(f"Calling function: {function_call.name}({function_call.args})")
                function_call_result = call_function(function_call)

                if not function_call_result.parts:
                    raise Exception("No parts")

                if not isinstance(function_call_result.parts[0].function_response, types.FunctionResponse):
                    raise Exception("Not types.FunctionResponse")

                if function_call_result.parts[0].function_response.response is None:
                    raise Exception("Is none")

                function_results.append(function_call_result.parts[0])

                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")

            messages.append(types.Content(role="user", parts=function_results))
                

        else:
            print(generated_content.text)
            return 
    
    # If we reach here, the loop finished without breaking
    print("Maximum iterations reached without a final response")
    exit(1)

def parse():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    return args

if __name__ == "__main__":
    main()
