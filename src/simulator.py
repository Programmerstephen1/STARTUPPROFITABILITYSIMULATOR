import math
from typing import Dict, List

"""Core simulation utilities for startup profitability and break-even analysis."""


def project_months(
    fixed_costs: float,
    price: float,
    variable_cost: float,
    initial_sales: int,
    monthly_growth: float,
    months: int,
) -> List[Dict[str, float]]:
    """Project monthly revenue, costs, and profits."""
    results: List[Dict[str, float]] = []
    current_units = float(initial_sales)
    cumulative_profit = 0.0

    for month in range(1, months + 1):
        revenue = current_units * price
        variable_costs = current_units * variable_cost
        profit = revenue - variable_costs - fixed_costs
        cumulative_profit += profit

        results.append({
            'month': month,
            'units': int(round(current_units)),
            'revenue': revenue,
            'variable_costs': variable_costs,
            'fixed_costs': fixed_costs,
            'profit': profit,
            'cumulative_profit': cumulative_profit,
        })

        current_units *= 1 + monthly_growth

    return results


def detailed_cash_flow_projection(
    fixed_costs: float,
    price: float,
    variable_cost: float,
    initial_sales: int,
    monthly_growth: float,
    months: int,
    initial_investment: float = 0.0,
) -> List[Dict[str, float]]:
    """Generate a monthly cash flow schedule for advanced analysis."""
    cash_flows: List[Dict[str, float]] = []
    current_units = float(initial_sales)
    cumulative_profit = 0.0

    for month in range(1, months + 1):
        revenue = current_units * price
        variable_costs = current_units * variable_cost
        gross_profit = revenue - variable_costs
        net_income = gross_profit - fixed_costs
        cumulative_profit += net_income

        cash_flows.append({
            'month': month,
            'units': int(round(current_units)),
            'revenue': revenue,
            'variable_costs': variable_costs,
            'fixed_costs': fixed_costs,
            'gross_profit': gross_profit,
            'net_income': net_income,
            'net_cash_flow': net_income,
            'cumulative_profit': cumulative_profit,
        })

        current_units *= 1 + monthly_growth

    return cash_flows


def sensitivity_analysis(
    fixed_costs: float,
    price: float,
    variable_cost: float,
    initial_sales: int,
    monthly_growth: float,
    months: int,
    parameter: str = 'price',
    variation_range: float = 0.2,
) -> List[Dict[str, float]]:
    """Compute how the final result changes as one input varies."""
    if parameter not in {'fixed_costs', 'price', 'variable_cost'}:
        raise ValueError('Unsupported sensitivity parameter.')

    steps = 5
    step = (variation_range * 2) / (steps - 1)
    results: List[Dict[str, float]] = []

    for i in range(steps):
        change = -variation_range + step * i
        variant = {
            'fixed_costs': fixed_costs,
            'price': price,
            'variable_cost': variable_cost,
            'initial_sales': initial_sales,
            'monthly_growth': monthly_growth,
            'months': months,
        }
        variant[parameter] *= 1 + change

        projection = project_months(
            variant['fixed_costs'],
            variant['price'],
            variant['variable_cost'],
            variant['initial_sales'],
            variant['monthly_growth'],
            variant['months'],
        )

        final_value = projection[-1]['cumulative_profit'] if projection else 0.0
        results.append({
            'change_percent': round(change * 100, 1),
            'final_cumulative_profit': final_value,
            'break_even_month': break_even_month(projection),
        })

    return results


def cohort_projection(
    initial_users: int,
    arpu: float,
    churn_rate: float,
    months: int,
) -> List[Dict[str, float]]:
    """Project cohort behavior over time."""
    results: List[Dict[str, float]] = []
    active_users = float(initial_users)

    for month in range(1, months + 1):
        results.append({
            'month': month,
            'customers': int(round(active_users)),
            'revenue': active_users * arpu,
        })
        churned = active_users * churn_rate
        active_users = max(active_users - churned, 0.0)

    return results


def calculate_roi(initial_investment: float, total_returns: float) -> float:
    """Calculate simple return on investment."""
    if initial_investment == 0:
        return 0.0
    return (total_returns - initial_investment) / initial_investment * 100.0


def calculate_irr(cash_flows: List[float], guess: float = 0.1) -> float:
    """Estimate the internal rate of return using Newton-Raphson."""
    if not cash_flows:
        return 0.0

    rate = guess
    for _ in range(100):
        npv = sum(cf / ((1 + rate) ** idx) for idx, cf in enumerate(cash_flows))
        d_npv = sum(
            -idx * cf / ((1 + rate) ** (idx + 1))
            for idx, cf in enumerate(cash_flows) if idx > 0
        )
        if abs(npv) < 1e-6:
            break
        if d_npv == 0:
            break
        rate -= npv / d_npv
        if rate <= -0.9999:
            rate = -0.9999
            break
    return rate


def calculate_payback_period(
    initial_investment: float,
    monthly_cash_flows: List[float],
) -> float:
    """Compute the payback period in months."""
    cumulative = 0.0
    for month, cash_flow in enumerate(monthly_cash_flows, start=1):
        cumulative += cash_flow
        if cumulative >= initial_investment:
            if cash_flow == 0:
                return float(month)
            previous = cumulative - cash_flow
            fraction = (initial_investment - previous) / cash_flow
            return month if fraction <= 0 else month - 1 + fraction
    return float('inf')


def generate_sensitivity_heatmap(
    fixed_costs: float,
    price: float,
    variable_cost: float,
    initial_sales: int,
    monthly_growth: float,
    months: int,
    param1: str = 'price',
    param2: str = 'variable_cost',
    variation_range: float = 0.2,
) -> Dict[str, object]:
    """Generate a heatmap-style matrix of final returns."""
    valid_params = {'fixed_costs', 'price', 'variable_cost'}
    if param1 not in valid_params or param2 not in valid_params:
        raise ValueError('Heatmap parameters must be fixed_costs, price, or variable_cost.')

    steps = 5
    step = (variation_range * 2) / (steps - 1)
    param1_values = [round(-variation_range + i * step, 3) for i in range(steps)]
    param2_values = [round(-variation_range + i * step, 3) for i in range(steps)]

    data = []
    for change1 in param1_values:
        row = []
        for change2 in param2_values:
            variant = {
                'fixed_costs': fixed_costs,
                'price': price,
                'variable_cost': variable_cost,
                'initial_sales': initial_sales,
                'monthly_growth': monthly_growth,
                'months': months,
            }
            variant[param1] *= 1 + change1
            variant[param2] *= 1 + change2

            projection = project_months(
                variant['fixed_costs'],
                variant['price'],
                variant['variable_cost'],
                variant['initial_sales'],
                variant['monthly_growth'],
                variant['months'],
            )
            final_value = projection[-1]['cumulative_profit'] if projection else 0.0
            row.append({'npv': round(final_value, 2)})
        data.append(row)

    return {
        'param1': param1,
        'param2': param2,
        'param1_values': [int(round(value * 100)) for value in param1_values],
        'param2_values': [int(round(value * 100)) for value in param2_values],
        'data': data,
    }


def break_even_month(projection: List[Dict[str, float]]) -> int:
    """Return the first month when cumulative profit becomes non-negative."""
    for entry in projection:
        if entry['cumulative_profit'] >= 0:
            return entry['month']
    return 0
