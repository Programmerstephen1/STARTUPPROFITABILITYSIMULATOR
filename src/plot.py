import argparse
import sys
from simulator import project_months

def main():
    # Configure argument parser
    parser = argparse.ArgumentParser(description="Generate Profit Chart")
    parser.add_argument('--fixed-costs', type=float, required=True)
    parser.add_argument('--price', type=float, required=True)
    parser.add_argument('--variable-cost', type=float, required=True)
    parser.add_argument('--initial-sales', type=int, default=100)
    parser.add_argument('--monthly-growth', type=float, default=0.05)
    parser.add_argument('--months', type=int, default=12)
    parser.add_argument('--out', type=str, default='plot.png')

    args = parser.parse_args()

    # Run projection
    results = project_months(
        args.fixed_costs, args.price, args.variable_cost,
        args.initial_sales, args.monthly_growth, args.months
    )

    # Extract data
    months = [r['month'] for r in results]
    profits = [r['cumulative_profit'] for r in results]

    # Plot using Matplotlib
    try:
        import matplotlib.pyplot as plt
        
        plt.figure(figsize=(10, 6))
        plt.plot(months, profits, marker='o', linestyle='-', color='#2563eb', label='Cumulative Profit')
        
        # Add a zero line for break-even
        plt.axhline(0, color='red', linestyle='--', linewidth=1, label='Break-Even Line')
        
        plt.title(f"Financial Projection ({args.months} Months)")
        plt.xlabel("Month")
        plt.ylabel("Cumulative Profit")
        plt.grid(True, linestyle='--', alpha=0.7)
        plt.legend()
        
        plt.savefig(args.out)
        # Close to free memory
        plt.close()
        
    except ImportError:
        print("Matplotlib is not installed. Cannot generate chart image.")
        sys.exit(1)

if __name__ == "__main__":
    main()