import pandas as pd
from collections import Counter

def process_listings(listings_data):
    """
    Processes raw API response into a DataFrame.
    """
    if "results" not in listings_data:
        return pd.DataFrame()

    results = listings_data["results"]
    processed_data = []

    for rank, item in enumerate(results, start=1):
        # Extract image URL safely
        image_url = ""
        if item.get("images"):
            image_url = item["images"][0].get("url_170x135", "")
        
        # Extract shop name safely
        shop_name = ""
        if item.get("shop"):
            shop_name = item["shop"].get("shop_name", "Unknown")

        processed_data.append({
            "Rank": rank,
            "Listing ID": item.get("listing_id"),
            "Title": item.get("title"),
            "Price": f"{item.get('price', {}).get('amount', 0)} {item.get('price', {}).get('currency_code', '')}",
            "Views": item.get("views", 0), # Note: Views might be private/unavailable depending on API scope
            "Favorites": item.get("num_favorers", 0),
            "Tags": item.get("tags", []),
            "Shop": shop_name,
            "Image URL": image_url,
            "Url": item.get("url")
        })

    return pd.DataFrame(processed_data)

def analyze_keywords(df):
    """
    Extracts and counts tags from the listings DataFrame.
    """
    if df.empty or "Tags" not in df.columns:
        return pd.DataFrame()

    all_tags = [tag.lower() for tags in df["Tags"] for tag in tags]
    tag_counts = Counter(all_tags)
    
    tag_df = pd.DataFrame(tag_counts.items(), columns=["Keyword", "Count"])
    tag_df = tag_df.sort_values(by="Count", ascending=False).reset_index(drop=True)
    
    return tag_df

def get_top_performers(df, metric="Favorites"):
    """
    Returns top listings sorted by a specific metric.
    """
    if df.empty or metric not in df.columns:
        return pd.DataFrame()
    
    # Ensure the metric column is numeric for sorting
    df[metric] = pd.to_numeric(df[metric], errors='coerce').fillna(0)
    
    return df.sort_values(by=metric, ascending=False).head(10)
