import random 
import os, requests
from dotenv import load_dotenv
from pydantic import BaseModel
from openai import OpenAI

load_dotenv(override=True)

client = OpenAI()

class PriceCheckResult(BaseModel):
    price: float
    source: str
    reasoning: str

class ScannerAgent:
    def __init__(self, product_name):
        self.product_name = product_name
        self.client = client
        self.api_key = os.getenv("SERAPI_KEY")

    #def check_price(self):
        #price = round(random.uniform(950, 1300), 2)  # Simulate a price check with a random value between 95 and 1300
        #return {"product": self.product_name, "price": price}

    def check_price(self):
        params = {
            "engine": "google_shopping",
            "q": self.product_name,
            "api_key": self.api_key
        }

        response = requests.get("https://serpapi.com/search", params=params)
        data = response.json()
        results = data.get("shopping_results", [])
        #return results[1].get("second_hand_condition")
        new_items= [item for item in results if not item.get("second_hand_condition")]

        if not new_items:
            return {"product": self.product_name, "price": None}

        simplified_items = [
            {
            "title": item.get("title"),
            "price": item.get("extracted_price"),
            "old_price": item.get("extracted_old_price"),
            "source": item.get("source")
            }
            for item in new_items
        ]

        prompt = f"""
            Here is a list of shopping search results for "{self.product_name}":

            {simplified_items}

            I am specifically looking for a genuine, current, new (not used/refurbished/open-box)
            {self.product_name}. Some of these listings may be for the wrong product, an older or
            different variant, or may not represent an actual outright purchase price - for example,
            a weekly rental payment or a financing installment.

            Step 1: Identify only the listings that are genuinely a new {self.product_name} - reject
            anything used, refurbished, or open-box, even if not explicitly marked as such in a
            separate field (check the title text too).
            Step 2: Among those, exclude any that are not a real one-time purchase price.
            Step 3: From what remains, pick the listing with the LOWEST price.

            Respond with that price, its source, and a short reason for your choice. If no listing
            qualifies, respond with a price of 0 and explain why in your reasoning.
        """

        response = self.client.chat.completions.parse(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format=PriceCheckResult
        )
        result = response.choices[0].message.parsed
        print(result)

        if result.price == 0.0:
            return {"product": self.product_name, "price": None}
        
        return {"product": self.product_name, "price": result.price}

        
        #cheapest = min(new_items, key=lambda x: x.get("extracted_price", float('inf')))
        #return {"product": self.product_name, "price": cheapest["extracted_price"]}



if __name__ == "__main__":
    scanner = ScannerAgent("MacBook Air 13-inch M4")
    results = scanner.check_price()
    print (results)