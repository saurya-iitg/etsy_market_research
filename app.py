import streamlit as st
import pandas as pd
import plotly.express as px
import os
from dotenv import load_dotenv
from etsy_client import EtsyClient
from analyzer import process_listings, analyze_keywords, get_top_performers

# Load environment variables
load_dotenv()

# Page Config
st.set_page_config(page_title="Etsy Rank Analyzer", layout="wide")

# Title and Description
st.title("🛍️ Etsy Rank Analyzer")
st.markdown("""
This tool allows you to analyze Etsy search results to find top-performing listings and trending keywords.
**Note:** You need your own Etsy API Key (Keystring) to use this tool.
""")

# Sidebar - Configuration
st.sidebar.header("Configuration")
default_api_key = os.getenv("ETSY_API_KEY", "")
api_key = st.sidebar.text_input("Enter Etsy API Key (Keystring)", value=default_api_key, type="password")

# Main Input
query = st.text_input("Enter Search Keyword (e.g., 'handmade jewelry')", "")

if st.button("Analyze"):
    if not api_key:
        st.error("Please enter your Etsy API Key in the sidebar.")
    elif not query:
        st.warning("Please enter a search keyword.")
    else:
        with st.spinner(f"Searching for '{query}'..."):
            client = EtsyClient(api_key)
            data = client.search_listings(query, limit=100)
            
            if "error" in data:
                st.error(f"API Error: {data['error']}")
            elif "results" not in data or not data["results"]:
                st.warning("No results found.")
            else:
                # Process Data
                df = process_listings(data)
                
                # --- Metrics Overview ---
                st.header("📊 Overview")
                col1, col2, col3 = st.columns(3)
                col1.metric("Total Listings Analyzed", len(df))
                col2.metric("Avg Price", df["Price"].apply(lambda x: float(x.split()[0]) if x else 0).mean().round(2))
                col3.metric("Top Shop", df["Shop"].mode()[0] if not df.empty else "N/A")

                # --- Top Keywords Analysis ---
                st.header("🔥 Top Trending Keywords")
                keywords_df = analyze_keywords(df)
                if not keywords_df.empty:
                    fig = px.bar(keywords_df.head(20), x="Count", y="Keyword", orientation='h', 
                                 title="Top 20 Keywords in Search Results", color="Count")
                    fig.update_layout(yaxis={'categoryorder':'total ascending'})
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No keyword data available.")

                # --- Top Performers ---
                st.header("🏆 Top Ranked Listings")
                
                # Display as a grid of cards (using columns)
                for i, row in df.head(10).iterrows():
                    with st.container():
                        c1, c2 = st.columns([1, 4])
                        with c1:
                            if row["Image URL"]:
                                st.image(row["Image URL"], width=150)
                            else:
                                st.text("No Image")
                        with c2:
                            st.subheader(f"#{row['Rank']} - {row['Title']}")
                            st.write(f"**Price:** {row['Price']} | **Shop:** {row['Shop']}")
                            st.write(f"**Favorites:** {row['Favorites']} | **Views:** {row['Views']}")
                            st.markdown(f"[View on Etsy]({row['Url']})")
                        st.divider()

                # --- Raw Data ---
                with st.expander("View Raw Data"):
                    st.dataframe(df)

