import argparse
import json
from simulator import project_months, break_even_month


def main():
    parser = argparse.ArgumentParser(
        description="Startup Profitability Simulator CLI"
    )
    parser.add_argument(
        "--fixed", type=float, default=10000, help="Fixed monthly costs"
    )
    parser.add_argument(
        "--price", type=float, default=50, help="Price per unit"
    )
    parser.add_argument(
        "--cost", type=float, default=20, help="Variable cost per unit"
    )
    parser.add_argument(
        "--sales", type=int, default=200, help="Initial sales units"
    )
    parser.add_argument(
        "--growth", type=float, default=0.05, help="Monthly growth (0.05 = 5%)"
    )
    parser.add_argument(
        "--months", type=int, default=12, help="Months to project"
    )
    parser.add_argument(
        "--json", action="store_true", help="Output raw JSON"
    )

    args = parser.parse_args()

    results = project_months(
        args.fixed, args.price, args.cost, args.sales, args.growth, args.months
    )
    be_month = break_even_month(results)

    if args.json:
        print(json.dumps({"break_even": be_month, "data": results}, indent=2))
    else:
        print(f"\n--- Simulation Results ({args.months} months) ---")
        print(
            f"Break-Even Month: {be_month if be_month > 0 else 'Not reached'}"
        )
        print(f"Final Cumulative Profit: {results[-1]['cumulative_profit']}")
        print("---------------------------------------------")


if __name__ == "__main__":
    main()
