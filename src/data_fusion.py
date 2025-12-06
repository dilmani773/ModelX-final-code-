import pandas as pd
import numpy as np
from src.processors import process_exchange_rate

def create_labeled_dataset():
    """
    Merges Economic Data with Reddit Text to create a "Labeled" dataset for training.
    """
    print("1. Loading Economic Data (The 'Teacher')...")
    # We use the Exchange Rate as the "Risk Indicator"
    df_econ = process_exchange_rate('data/exchange_rates_usd_lka.csv')
    
    # LOGIC: If USD Sell Rate > 320, we label it as 'HIGH RISK' era (1)
    # You can adjust this threshold (e.g., 350)
    df_econ['risk_label'] = np.where(df_econ['Sell Rate'] > 320, 1, 0)
    
    # Keep only Date and Label
    df_labels = df_econ[['Date', 'risk_label']].copy()
    df_labels['Date'] = df_labels['Date'].dt.date # Remove time, keep date
    
    print("2. Loading Text Data (The 'Student')...")
    df_reddit = pd.read_csv('data/reddit_srilanka_history_full.csv')
    df_reddit['date'] = pd.to_datetime(df_reddit['date']).dt.date
    
    print("3. Merging Datasets...")
    # Merge Reddit posts with the Economic Risk Label of that day
    # This attaches a label to every reddit post
    merged_df = pd.merge(df_reddit, df_labels, left_on='date', right_on='Date', how='inner')
    
    # Clean up
    final_dataset = merged_df[['title', 'risk_label', 'date']].dropna()
    
    print(f"   Success! Created a training set with {len(final_dataset)} labeled news items.")
    print(f"   - High Risk Examples: {len(final_dataset[final_dataset['risk_label']==1])}")
    print(f"   - Normal Examples: {len(final_dataset[final_dataset['risk_label']==0])}")
    
    return final_dataset