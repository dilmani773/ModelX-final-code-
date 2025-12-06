import feedparser
import pandas as pd
from datetime import datetime

# CONFIG: Pretend to be a browser to avoid being blocked
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'

def fetch_live_news():
    """
    Fetches real-time news from Ada Derana and Daily Mirror RSS feeds.
    Returns a DataFrame of headlines.
    """
    print("Connecting to News Satellites (RSS Feeds)...")
    
    # Official RSS Feed URLs
    sources = [
        {"name": "Ada Derana", "url": "http://www.adaderana.lk/rss.php"},
        {"name": "Daily Mirror", "url": "https://www.dailymirror.lk/RSS_Feeds/1"} 
    ]
    
    all_headlines = []

    for source in sources:
        print(f"   - Polling {source['name']}...")
        try:
            # Parse the feed with a User-Agent to bypass blocks
            feed = feedparser.parse(source['url'], agent=USER_AGENT)
            
            # Check if successful
            if len(feed.entries) == 0:
                print(f"     ! No entries found for {source['name']} (Server might be blocking or down)")
                continue
                
            # Extract first 5 articles
            for entry in feed.entries[:5]:
                # Clean up the title (sometimes they have newlines)
                clean_title = entry.title.replace('\n', ' ').strip()
                
                all_headlines.append({
                    "source": source['name'],
                    "headline": clean_title,
                    "link": entry.link,
                    "timestamp": datetime.now().strftime("%H:%M:%S")
                })
                
        except Exception as e:
            print(f"     x Failed to connect to {source['name']}: {e}")

    # Convert to DataFrame
    df = pd.DataFrame(all_headlines)
    
    print(f"\nSuccessfully fetched {len(df)} live articles.")
    return df

# --- TEST BLOCK (Runs only if you click Run Module directly) ---
if __name__ == "__main__":
    df = fetch_live_news()
    
    if not df.empty:
        print("\n" + "="*40)
        print("       LIVE NEWS STREAM ")
        print("="*40)
        # We use print() here because display() only works in Jupyter Notebooks
        # iterating to print nicely
        for index, row in df.iterrows():
            print(f"[{row['source']}] {row['timestamp']}")
            print(f"NEWS: {row['headline']}")
            print("-" * 40)
    else:
        print("No news found. Please check your internet connection.")