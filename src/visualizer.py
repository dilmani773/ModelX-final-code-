import matplotlib.pyplot as plt

def plot_dashboard(exchange_df, market_food_df, retail_food_df, sentiment_df, disaster_df=None):
    """Plots 4 or 5 signals aligned by time (2020+).

    If `disaster_df` is provided, produce a 5-panel dashboard where the 4th
    subplot shows disaster events and the 5th shows sentiment. If
    `disaster_df` is None, produce a 4-panel dashboard with sentiment as the 4th.
    """

    if disaster_df is None:
        # 4 panels: exchange, market, retail, sentiment
        fig, (ax1, ax2, ax3, ax4) = plt.subplots(4, 1, figsize=(12, 16), sharex=True)

        # 1. Exchange Rate
        ax1.plot(exchange_df['Date'], exchange_df['Sell Rate'], color='green', label='USD Sell Rate')
        ax1.set_title("1. Economic: USD Exchange Rate (LKR)")
        ax1.grid(True)
        ax1.legend(loc='upper left')

        # 2. Market Prices
        ax2.plot(market_food_df['date'], market_food_df['avg_market_price'], color='orange', label='National Food Price Index')
        ax2.set_title("2. Inflation: Long-Term Market Prices")
        ax2.grid(True)
        ax2.legend(loc='upper left')

        # 3. Retail Prices
        ax3.plot(retail_food_df['Date'], retail_food_df['Avg Price (Rs.)'], color='purple', label='Colombo Cost of Living')
        ax3.set_title("3. Cost of Living: Colombo Weekly Prices")
        ax3.grid(True)
        ax3.legend(loc='upper left')

        # 4. Sentiment
        ax4.plot(sentiment_df['date'], sentiment_df['sentiment_score'], color='lightblue', alpha=0.6, label='Daily Noise')
        ax4.plot(sentiment_df['date'], sentiment_df.get('smooth_sentiment', sentiment_df['sentiment_score']), color='blue', linewidth=2, label='7-Day Trend')
        ax4.axhline(0, color='black', linestyle='--', alpha=0.5)
        ax4.set_title("4. Social: Public Sentiment Trend")
        ax4.set_ylim(-0.5, 0.5)
        ax4.grid(True)
        ax4.legend(loc='upper left')

    else:
        # 5 panels: exchange, market, retail, disasters, sentiment
        fig, (ax1, ax2, ax3, ax4, ax5) = plt.subplots(5, 1, figsize=(12, 20), sharex=True)

        # 1. Exchange Rate
        ax1.plot(exchange_df['Date'], exchange_df['Sell Rate'], color='green', label='USD Sell Rate')
        ax1.set_title("1. Economic: USD Exchange Rate (LKR)")
        ax1.grid(True)
        ax1.legend(loc='upper left')

        # 2. Market Prices
        ax2.plot(market_food_df['date'], market_food_df['avg_market_price'], color='orange', label='National Food Price Index')
        ax2.set_title("2. Inflation: Long-Term Market Prices")
        ax2.grid(True)
        ax2.legend(loc='upper left')

        # 3. Retail Prices
        ax3.plot(retail_food_df['Date'], retail_food_df['Avg Price (Rs.)'], color='purple', label='Colombo Cost of Living')
        ax3.set_title("3. Cost of Living: Colombo Weekly Prices")
        ax3.grid(True)
        ax3.legend(loc='upper left')

        # 4. Disasters (bar plot)
        ax4.bar(disaster_df['Date'], disaster_df['Deaths'], color='red', width=5, label='Deaths')
        ax4.set_title("4. Risk: Disaster Casualties")
        ax4.set_ylabel("Count")
        ax4.grid(True)
        ax4.legend(loc='upper left')

        # 5. Sentiment
        ax5.plot(sentiment_df['date'], sentiment_df['sentiment_score'], color='lightblue', alpha=0.6, label='Daily Noise')
        ax5.plot(sentiment_df['date'], sentiment_df.get('smooth_sentiment', sentiment_df['sentiment_score']), color='blue', linewidth=2, label='7-Day Trend')
        ax5.axhline(0, color='black', linestyle='--', alpha=0.5)
        ax5.set_title("5. Social: Public Sentiment Trend")
        ax5.set_ylim(-0.5, 0.5)
        ax5.grid(True)
        ax5.legend(loc='upper left')

    plt.tight_layout()
    plt.show()