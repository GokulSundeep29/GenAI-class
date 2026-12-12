"""Class 9 - Part A: one tool, every step printed. (Slides: tool-idea, tool-loop, loop-code)

Run:   python create_db.py      (once)
       python tool_loop.py
       python tool_loop.py "What did I order in ORD-77120?"

Step 1: send the question + the tool description
Step 2: the model answers with a function_call (name + arguments), not text
Step 3: OUR code runs the function
Step 4: send the result back (function_call_output, same call_id)
Step 5: the model writes the final answer using the result
"""
import json
import sys

from dotenv import load_dotenv
from openai import OpenAI

from tools import TOOLS, run_tool

load_dotenv()
client = OpenAI(timeout=60, max_retries=2)
MODEL = "gpt-5.4-mini"
GET_ORDER = [t for t in TOOLS if t["name"] == "get_order"]       # just one tool for now


def main():
    question = " ".join(sys.argv[1:]) or "Where is my order ORD-90111? It's been 9 days."
    print(f"Customer: {question}\n")
    input_items = [{"role": "user", "content": question}]

    # Step 1-2
    r = client.responses.create(model=MODEL, input=input_items, tools=GET_ORDER,
                                instructions="You are a support agent for an electronics store. "
                                             "Use tools to look up facts; never guess order details.")
    input_items += r.output                         # keep the model's function_call in the history

    for item in r.output:
        print(item)
        if item.type == "function_call":
            print(f"[model asks]  {item.name}({item.arguments})")
            # Step 3
            result = run_tool(item.name, item.arguments)
            print(f"[our code]    ran it, result: {result[:150]}...\n")
            # Step 4
            input_items.append({"type": "function_call_output", "call_id": item.call_id, "output": result})

    # Step 5
    r2 = client.responses.create(model=MODEL, input=input_items, tools=GET_ORDER)
    print(f"Assistant: {r2.output_text}")


if __name__ == "__main__":
    main()
