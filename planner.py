import json, os
from dotenv import load_dotenv
from openai import OpenAI

from agents.evaluator_agent import EvaluatorAgent
from agents.notifier_agent import NotifierAgent
from agents.scanner_agent import ScannerAgent
from pydantic import BaseModel

load_dotenv(override=True)
client =OpenAI()

class PlannerAgent:
    def __init__(self, product_name, target_price):
        self.client = client
        self.scanner_agent = ScannerAgent(product_name)
        self.evaluator_agent = EvaluatorAgent(target_price)
        self.notifier_agent = NotifierAgent()   

    def check_price(self):
        return self.scanner_agent.check_price()

    def evaluate_deal(self, product, price):
        return self.evaluator_agent.evaluate_deal(product, price)

    def notify(self, message):
        self.notifier_agent.notify(message)
        return {"status": "sent"}


    def _tool_schemas(self):
        return [
        {
            "type": "function",
            "function": {
                "name": "check_price",
                "description": "Checks the current price of the product being watched.",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "evaluate_deal",
                "description": "Evaluates whether the current price represents a good deal.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "product": {"type": "string"},
                        "price": {"type": "number"}
                    },
                    "required": ["product", "price"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "notify",
                "description": "Sends a notification about the product price.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "message": {"type": "string"}
                    },
                    "required": ["message"]
                }
            }
        }
    ]

    
    # with whileloop, we can keep checking until the deal is good or not
    def run(self):
        messages = [
                    {
                        "role": "system",
                        "content": (
                            "You watch the price of one product for the user. "
                            "Check its current price, decide if it's a good deal, "
                            "and if so, notify the user with the product, price, and reason. "
                            "If it is not a good deal, do not notify - just say so. "
                            "If the price could not be found (missing or null), do not evaluate "
                            "or notify - just report that no valid listing was found. "
                            "Stop once you've completed this."
                        )
                    },
                    {"role": "user", "content": "Please check on my product and act accordingly."}
                ]

        while True:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                tools=self._tool_schemas()
            )
            message = response.choices[0].message
            messages.append(message)  # the LLM's own tool-call request

            if message.tool_calls:
                 # for each tool call: run it, append the request + result to messages
                for tool_call in message.tool_calls:
                    name = tool_call.function.name
                    arguments = json.loads(tool_call.function.arguments)
                    result = self._run_tool(name, arguments)                
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result.model_dump_json() if isinstance(result, BaseModel) else json.dumps(result)
                    })

            else:
                # no more tool calls - the LLM is done, print its final answer and stop
                print(message.content)
                break
           
        
    def _run_tool(self, name, arguments):
        tool = getattr(self, name)
        return tool(**arguments)


if __name__ == "__main__":
    planner = PlannerAgent("MacBook Air 13-inch M4", target_price=1500) #target price -> the most you're willing to pay - set this yourself
    planner.run()