import requests
import time
import csv
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime

# API endpoint
API_URL = "http://ece444-pra5-env.eba-3zm6znq2.us-east-2.elasticbeanstalk.com/predict"

# Test cases: 2 fake news and 2 real news
TEST_CASES = {
    "fake_news_1": {
        "message": "BREAKING: Scientists discover that vaccines contain microchips designed to control your mind! The government doesn't want you to know this shocking truth!",
        "expected": "1"  # Fake news
    },
    "fake_news_2": {
        "message": "Miracle cure found! This one simple trick will cure cancer, diabetes, and all diseases overnight! Doctors hate it!",
        "expected": "1"  # Fake news
    },
    "real_news_1": {
        "message": "The Federal Reserve announced today that it will maintain interest rates at their current levels following the latest economic data review.",
        "expected": "0"  # Real news
    },
    "real_news_2": {
        "message": "Research published in Nature journal shows promising results in clinical trials for a new treatment approach targeting specific cancer cells.",
        "expected": "0"  # Real news
    }
}

NUM_REQUESTS = 100


def benchmark_test_case(test_name, test_data):
    print(f"\nBenchmarking: {test_name}")
    print(f"Message: {test_data['message'][:80]}...")

    latencies = []
    successful_requests = 0

    for i in range(NUM_REQUESTS):
        try:
            start_time = time.time()
            response = requests.post(
                API_URL,
                json={"message": test_data["message"]},
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            end_time = time.time()

            # Calculate latency in milliseconds
            latency_ms = (end_time - start_time) * 1000
            latencies.append(latency_ms)

            if response.status_code == 200:
                successful_requests += 1
                result = response.json()
                if i == 0:  # Print first response
                    print(f"  First response: {result}")
            else:
                print(f"  Request {i+1} failed with status {response.status_code}")

        except Exception as e:
            print(f"  Request {i+1} error: {e}")
            # Still append a None to keep track of failed requests
            latencies.append(None)

        # Progress indicator every 20 requests
        if (i + 1) % 20 == 0:
            print(f"  Progress: {i+1}/{NUM_REQUESTS} requests completed")

    # Filter out None values (failed requests)
    valid_latencies = [lat for lat in latencies if lat is not None]

    print(f"  Completed: {successful_requests}/{NUM_REQUESTS} successful")
    if valid_latencies:
        print(f"  Average latency: {sum(valid_latencies)/len(valid_latencies):.2f} ms")
        print(f"  Min latency: {min(valid_latencies):.2f} ms")
        print(f"  Max latency: {max(valid_latencies):.2f} ms")

    return valid_latencies


def save_to_csv(test_name, latencies):
    filename = f"{test_name}_latencies.csv"

    with open(filename, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Request_Number', 'Latency_ms', 'Timestamp'])

        for i, latency in enumerate(latencies, 1):
            timestamp = datetime.now().isoformat()
            writer.writerow([i, f"{latency:.4f}", timestamp])

    print(f"  Saved to {filename}")


def create_boxplot(results):
    # Prepare data for plotting
    data = []
    labels = []

    for test_name, latencies in results.items():
        if latencies:  # Only include if we have data
            data.append(latencies)
            # Clean up label for display
            label = test_name.replace('_', ' ').title()
            labels.append(label)

    # Create the boxplot
    plt.figure(figsize=(12, 6))
    bp = plt.boxplot(data, labels=labels, patch_artist=True)

    # Customize colors
    colors = ['#ff9999', '#ff6666', '#99ccff', '#66b3ff']
    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)

    plt.ylabel('Latency (ms)', fontsize=12)
    plt.xlabel('Test Case', fontsize=12)
    plt.title('API Latency Performance - 100 Requests per Test Case', fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=15, ha='right')

    # Add average line for each box
    for i, latencies in enumerate(data, 1):
        avg = sum(latencies) / len(latencies)
        plt.plot(i, avg, marker='D', color='red', markersize=8, label='Average' if i == 1 else '')

    plt.legend()
    plt.tight_layout()

    # Save the plot
    filename = 'performance_boxplot.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"\nBoxplot saved to {filename}")
    plt.show()


def print_summary_statistics(results):

    print("\n" + "="*80)
    print("SUMMARY STATISTICS")
    print("="*80)

    df_data = []
    for test_name, latencies in results.items():
        if latencies:
            df_data.append({
                'Test Case': test_name.replace('_', ' ').title(),
                'Count': len(latencies),
                'Average (ms)': f"{sum(latencies)/len(latencies):.2f}",
                'Median (ms)': f"{sorted(latencies)[len(latencies)//2]:.2f}",
                'Min (ms)': f"{min(latencies):.2f}",
                'Max (ms)': f"{max(latencies):.2f}",
                'Std Dev (ms)': f"{pd.Series(latencies).std():.2f}"
            })

    df = pd.DataFrame(df_data)
    print(df.to_string(index=False))
    print("="*80)


def main():

    results = {}

    # Run benchmarks for each test case
    for test_name, test_data in TEST_CASES.items():
        latencies = benchmark_test_case(test_name, test_data)
        results[test_name] = latencies

        # Save to CSV
        if latencies:
            save_to_csv(test_name, latencies)

        # Small delay between test cases to avoid overwhelming the server
        time.sleep(1)

    # Print summary statistics
    print_summary_statistics(results)

    # Create boxplot
    create_boxplot(results)

if __name__ == "__main__":
    main()
