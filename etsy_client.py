import requests
import os

class EtsyClient:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://openapi.etsy.com/v3"

    def search_listings(self, query, limit=100):
        """
        Searches for active listings on Etsy.
        """
        url = f"{self.base_url}/application/listings/active"
        headers = {
            "x-api-key": self.api_key
        }
        params = {
            "keywords": query,
            "limit": limit,
            "sort_on": "score", # Sort by relevance/rank
            "includes": "Images,Shop" # Include image and shop data
        }
        
        try:
            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

    def get_listing_details(self, listing_id):
        """
        Fetches details for a specific listing.
        """
        url = f"{self.base_url}/application/listings/{listing_id}"
        headers = {
            "x-api-key": self.api_key
        }
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}
