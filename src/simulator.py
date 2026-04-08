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

def calculate_roi(total_investment: float, total_returns: float) -> float:
    """Calculate Return on Investment (ROI) as percentage."""
    if total_investment <= 0:
        return 0.0
    return ((total_returns - total_investment) / total_investment) * 100

def calculate_irr(cash_flows: List[float], iterations: int = 1000, tolerance: float = 1e-6) -> float:
    """
    Calculate Internal Rate of Return using Newton-Raphson method.
    Returns IRR as decimal (e.g., 0.15 for 15%).
    """
    if not cash_flows or len(cash_flows) < 2:
        return 0.0
    
    # Initial guess
    rate = 0.1
    
    for _ in range(iterations):
        npv = 0.0
        dnpv = 0.0
        
        for t, cf in enumerate(cash_flows):
            npv += cf / (1 + rate) ** t
            dnpv -= t * cf / (1 + rate) ** (t + 1)
        
        if abs(npv) < tolerance:
            return rate
        
        if dnpv != 0:
            rate = rate - npv / dnpv
        else:
            break
    
    return rate

def calculate_payback_period(initial_investment: float, monthly_cash_flows: List[float]) -> float:
    """Calculate payback period in months."""
    if not monthly_cash_flows:
        return float('inf')
    
    cumulative = 0.0
    for month, cf in enumerate(monthly_cash_flows, 1):
        cumulative += cf
        if cumulative >= initial_investment:
            # Linear interpolation for partial month
            if month > 1:
                remaining = initial_investment - (cumulative - cf)
                fraction = remaining / cf if cf > 0 else 0
                return month - 1 + fraction
            return month
    
    return float('inf')  # Never pays back

def detailed_cash_flow_projection(fixed_costs: float, price: float, variable_cost: float, 
                                initial_sales: int, monthly_growth: float, months: int,
                                initial_investment: float = 0) -> List[Dict]:
    """Generate detailed monthly cash flow statements."""
    results = []
    cumulative_profit = 0
    cumulative_investment = initial_investment
    current_units = initial_sales
    
    for m in range(1, months + 1):
        revenue = current_units * price
        variable_costs = current_units * variable_cost
        gross_profit = revenue - variable_costs
        operating_expenses = fixed_costs
        net_income = gross_profit - operating_expenses
        
        # Cash flow calculation (simplified - assuming all revenue/costs are cash)
        operating_cash_flow = net_income
        cumulative_profit += net_income
        
        # Net cash flow (including initial investment in month 1)
        net_cash_flow = operating_cash_flow
        if m == 1:
            net_cash_flow -= initial_investment
            cumulative_investment += initial_investment
        
        results.append({
            "month": m,
            "revenue": round(revenue, 2),
            "variable_costs": round(variable_costs, 2),
            "gross_profit": round(gross_profit, 2),
            "operating_expenses": round(operating_expenses, 2),
            "net_income": round(net_income, 2),
            "operating_cash_flow": round(operating_cash_flow, 2),
            "net_cash_flow": round(net_cash_flow, 2),
            "cumulative_profit": round(cumulative_profit, 2),
            "cumulative_cash_flow": round(sum(r["net_cash_flow"] for r in results), 2)
        })
        
        current_units = current_units * (1 + monthly_growth)
    
    return results

def generate_sensitivity_heatmap(fixed_costs: float, price: float, variable_cost: float, 
                               initial_sales: int, monthly_growth: float, months: int,
                               param1: str, param2: str, 
                               range1: tuple = (-0.3, 0.3), range2: tuple = (-0.3, 0.3),
                               steps: int = 5) -> Dict:
    """Generate data for sensitivity heat map analysis."""
    results = []
    
    # Generate parameter ranges
    param1_values = []
    param1_step = (range1[1] - range1[0]) / (steps - 1)
    for i in range(steps):
        param1_values.append(range1[0] + i * param1_step)
    
    param2_values = []
    param2_step = (range2[1] - range2[0]) / (steps - 1)
    for i in range(steps):
        param2_values.append(range2[0] + i * param2_step)
    
    # Calculate NPV for each parameter combination
    for p1_val in param1_values:
        row = []
        for p2_val in param2_values:
            # Create parameter set
            params = {
                'fixed_costs': fixed_costs, 'price': price, 'variable_cost': variable_cost,
                'initial_sales': initial_sales, 'monthly_growth': monthly_growth, 'months': months,
            }
            
            # Apply variations
            if param1 in params:
                params[param1] *= (1 + p1_val)
            if param2 in params:
                params[param2] *= (1 + p2_val)
            
            # Adjust for integer types
            if param1 == 'initial_sales':
                params[param1] = int(params[param1])
            if param2 == 'initial_sales':
                params[param2] = int(params[param2])
            
            # Run simulation
            projection = project_months(**params)
            npv = projection[-1]['cumulative_profit'] if projection else 0
            
            row.append({
                'npv': round(npv, 2),
                'break_even_month': break_even_month(projection)
            })
        
        results.append(row)
    
    return {
        'param1': param1,
        'param2': param2,
        'param1_values': [round(v * 100, 1) for v in param1_values],
        'param2_values': [round(v * 100, 1) for v in param2_values],
        'data': results
    }

def cohort_projection(initial_customers: int, monthly_margin_per_customer: float, monthly_churn_rate: float, months: int):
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