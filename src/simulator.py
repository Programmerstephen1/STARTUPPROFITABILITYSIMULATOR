"""Core simulation utilities for startup profitability and break-even analysis."""
from typing import List, Dict
import math

def break_even_units(fixed_costs: float, price: float, variable_cost: float) -> float:
    """Return units required to break even."""
    margin = price - variable_cost
    if margin <= 0:
        return float('inf')
    return fixed_costs / margin

def project_months(fixed_costs: float, price: float, variable_cost: float, initial_sales: int,
                   monthly_growth: float, months: int) -> List[Dict]:
    """Simulate monthly revenue/costs/profit and cumulative profit."""
    results = []
    cumulative_profit = 0
    current_units = initial_sales
    
    for m in range(1, months + 1):
        revenue = current_units * price
        variable = current_units * variable_cost
        profit = revenue - variable - fixed_costs
        cumulative_profit += profit
        
        results.append({
            "month": m,
            "units": int(current_units),
            "revenue": round(revenue, 2),
            "variable_costs": round(variable, 2),
            "profit": round(profit, 2),
            "cumulative_profit": round(cumulative_profit, 2),
        })
        current_units = current_units * (1 + monthly_growth)
        
    return results

def break_even_month(results: List[Dict]) -> int:
    """Return the month number when cumulative_profit >= 0."""
    for r in results:
        if r["cumulative_profit"] >= 0:
            return r["month"]
    return 0

def cohort_projection(initial_customers: int, monthly_margin_per_customer: float, monthly_churn_rate: float, months: int):
    """Return monthly cohort projection for a single acquisition cohort."""
    results = []
    customers = float(initial_customers)
    cumulative = 0.0
    
    for m in range(1, months + 1):
        monthly_margin = customers * monthly_margin_per_customer
        cumulative += monthly_margin
        
        results.append({
            "month": m,
            "customers": int(customers),
            "monthly_margin": round(monthly_margin, 2),
            "cumulative_margin": round(cumulative, 2),
        })
        customers = customers * (1.0 - monthly_churn_rate)
        
    return results

def sensitivity_analysis(fixed_costs: float, price: float, variable_cost: float, initial_sales: int,
                        monthly_growth: float, months: int, parameter: str, variation_range: float = 0.2) -> List[Dict]:
    """Analyze sensitivity: vary one parameter ±variation_range."""
    changes = [-variation_range, -variation_range/2, 0, variation_range/2, variation_range]
    results = []

    for change in changes:
        p = {
            'fixed_costs': fixed_costs, 'price': price, 'variable_cost': variable_cost,
            'initial_sales': initial_sales, 'monthly_growth': monthly_growth, 'months': months,
        }
        
        factor = (1 + change)
        if parameter in p:
            if parameter == 'initial_sales':
                p[parameter] = int(p[parameter] * factor)
            else:
                p[parameter] = p[parameter] * factor

        projection = project_months(**p)
        bem = break_even_month(projection)
        final = projection[-1]['cumulative_profit'] if projection else 0

        results.append({
            'change_percent': int(change * 100),
            'break_even_month': bem,
            'final_cumulative_profit': final,
        })

    return results