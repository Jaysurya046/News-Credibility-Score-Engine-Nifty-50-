import pandas as pd
import os
import glob

def generate_report():
    # Find the latest scores file
    files = glob.glob("data/processed/credibility_scores_*.csv")
    if not files:
        print("No score files found.")
        return
    
    latest_file = max(files, key=os.path.getctime)
    df = pd.read_csv(latest_file)
    
    print(f"Generating Analysis Report from {latest_file}")
    print("-" * 40)
    
    # Global Metrics
    avg_score = df['overall_score'].mean()
    print(f"Average System-wide Credibility Score: {avg_score:.4f}")
    
    # Publisher Comparison
    publisher_performance = df.groupby('publisher').overall_score.agg(['mean', 'count', 'std']).sort_values(by='mean', ascending=False)
    print("\nPublisher Performance Summary:")
    print(publisher_performance)
    
    # Biases
    print("\nPrediction Bias (Direction Distribution):")
    bias_dist = df['predicted_direction'].value_counts(normalize=True) * 100
    print(bias_dist)
    
    # Accuracy over time (if multiple days)
    if len(df['date'].unique()) > 1:
        print("\nTrend (Mean Score by Date):")
        print(df.groupby('date').overall_score.mean())

if __name__ == "__main__":
    generate_report()
