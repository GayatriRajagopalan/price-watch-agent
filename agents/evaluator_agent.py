from ast import arguments
import json
from json import tool
from dotenv import load_dotenv
from openai import OpenAI
import os
from pydantic import BaseModel

load_dotenv(override=True)
client = OpenAI()

class DealEvaluation(BaseModel):
    good_deal: bool
    reason: str

class EvaluatorAgent:
    def __init__(self, target_price):
        self.target_price = target_price
        self.client = client


    def evaluate_deal(self, product, price):
        prompt = f"""
            Product: {product}
            Current price: ${price}
            My target price (the most I'm willing to pay): ${self.target_price}

            Is now a good time to buy this product? Respond with strict JSON only, no other text, in this exact format:
            {{"good_deal": true or false, "reason": "one short sentence explaining why"}}
        """
        response = self.client.chat.completions.parse(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": prompt}
            ],
            response_format=DealEvaluation
        )
        return response.choices[0].message.parsed

    
    
if __name__ == "__main__":
    evaluator = EvaluatorAgent(1000)  # Set a target price of $1000
    result = evaluator.evaluate_deal("MacBook Air 13-inch M4", 1500.00)  # Example evaluation
    print(result)
    print(type(result))  # Should print <class 'dict'>

