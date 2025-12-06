import pandas as pd
import numpy as np
from textblob import TextBlob 

# CONFIG: We only care about data after this date
START_DATE = '2020-01-01'

def filter_date(df, date_col, start_date=START_DATE):
    """Helper function to filter dataframes by date."""
    mask = (df[date_col] >= start_date)
    return df.loc[mask].copy()

def process_exchange_rate(filepath):
    """Cleans the USD/LKR exchange rate file."""
    df = pd.read_csv(filepath)
    df['Date'] = pd.to_datetime(df['Date'])
    df = df.sort_values('Date')
    
    # Filter for recent data
    df = filter_date(df, 'Date')
    return df[['Date', 'Buy Rate', 'Sell Rate']]

def process_food_prices(filepath):
    """Cleans the long-term food prices file."""
    df = pd.read_csv(filepath)
    df = df.drop(index=0) # Drop garbage metadata row
    
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df['price'] = pd.to_numeric(df['price'], errors='coerce')
    
    # Group and Filter
    df_grouped = df.groupby('date')['price'].mean().reset_index()
    df_grouped.rename(columns={'price': 'avg_market_price'}, inplace=True)
    df_grouped = filter_date(df_grouped, 'date')
    return df_grouped

def process_retail_prices(filepath):
    """Cleans the Colombo Weekly Retail Prices."""
    df = pd.read_csv(filepath)
    
    # Parse dates: Handle '2020-01-W1' or standard dates
    try:
        df['Date'] = pd.to_datetime(df['Week'].str[:7] + '-01', format='%Y-%m-%d')
    except:
        df['Date'] = pd.to_datetime(df['Week'], errors='coerce')

    df['Avg Price (Rs.)'] = pd.to_numeric(df['Avg Price (Rs.)'], errors='coerce')
    
    # Group and Filter
    df_grouped = df.groupby('Date')['Avg Price (Rs.)'].mean().reset_index()
    df_grouped = filter_date(df_grouped, 'Date')
    return df_grouped

def process_disasters(filepath):
    """Cleans the disaster report."""
    df = pd.read_csv(filepath)
    df['Date (YMD)'] = pd.to_datetime(df['Date (YMD)'], errors='coerce')
    
    # Fill missing values
    cols_to_fix = ['Deaths', 'Injured', 'Houses Destroyed']
    for col in cols_to_fix:
        df[col] = df[col].fillna(0)
        
    # Group
    df_grouped = df.groupby('Date (YMD)')[cols_to_fix].sum().reset_index()
    df_grouped.rename(columns={'Date (YMD)': 'Date'}, inplace=True)
    
    # Filter for recent data only!
    df_grouped = filter_date(df_grouped, 'Date')
    return df_grouped

def process_reddit_sentiment(filepath):
    """Calculates sentiment from Reddit titles."""
    df = pd.read_csv(filepath)
    df['date'] = pd.to_datetime(df['date'])
    
    def get_sentiment(text):
        if not isinstance(text, str): return 0
        return TextBlob(text).sentiment.polarity

    df['sentiment_score'] = df['title'].apply(get_sentiment)
    
    df_daily = df.groupby(df['date'].dt.date)['sentiment_score'].mean().reset_index()
    df_daily['date'] = pd.to_datetime(df_daily['date'])
    
    # Filter
    df_daily = filter_date(df_daily, 'date')
    
    # ADDED FEATURE: Rolling Average (Smoothing)
    # This creates a "Trend Line" so the graph isn't so messy
    df_daily['smooth_sentiment'] = df_daily['sentiment_score'].rolling(window=7, min_periods=1).mean()
    
    return df_daily