"""
Web Application Controller for Startup Profitability Simulator.
Handles routing, persona management, and simulation logic.
"""
import os
from flask import Flask, render_template, request, redirect, url_for
from simulator import project_months, break_even_month, sensitivity_analysis, cohort_projection
import scenarios

app = Flask(__name__)

# Try to register API, but handle failure gracefully if file is missing
try:
    from api import api
    app.register_blueprint(api)
except ImportError:
    pass

# --- 1. PERSONA DEFINITIONS ---
PERSONAS = {
    'SaaS': {
        'desc': 'Subscription business',
        'params': {
            'fixed_costs': 150000, 'price': 5000, 'variable_cost': 200,
            'initial_sales': 10, 'monthly_growth': 0.15, 'months': 24
        }
    },
    'Freemium': {
        'desc': 'Converting users',
        'params': {
            'fixed_costs': 200000, 'price': 1500, 'variable_cost': 50,
            'initial_sales': 500, 'monthly_growth': 0.10, 'months': 24
        }
    },
    'E-commerce': {
        'desc': 'Product margins',
        'params': {
            'fixed_costs': 50000, 'price': 3500, 'variable_cost': 2100,
            'initial_sales': 100, 'monthly_growth': 0.08, 'months': 12
        }
    },
    'Marketplace': {
        'desc': 'Take rate model',
        'params': {
            'fixed_costs': 120000, 'price': 500, 'variable_cost': 50,
            'initial_sales': 1000, 'monthly_growth': 0.12, 'months': 24
        }
    },
    'Consulting': {
        'desc': 'High margin services',
        'params': {
            'fixed_costs': 30000, 'price': 50000, 'variable_cost': 5000,
            'initial_sales': 2, 'monthly_growth': 0.05, 'months': 12
        }
    },
    'Hardware': {
        'desc': 'Upfront costs',
        'params': {
            'fixed_costs': 80000, 'price': 15000, 'variable_cost': 9000,
            'initial_sales': 20, 'monthly_growth': 0.07, 'months': 18
        }
    }
}

def preload_scenarios():
    """Ensure default scenarios exist in the scenarios folder."""
    existing = scenarios.list_scenarios()
    if not existing:
        for name, data in PERSONAS.items():
            scenarios.save_scenario(f"{name}_Default", data['params'])

# Run preload once on startup
preload_scenarios()

def get_defaults():
    """Return a safe default parameter set."""
    return PERSONAS['SaaS']['params'].copy()

# --- ROUTES ---

@app.route('/')
def home():
    """Render the landing page."""
    return render_template('simulator.html', mode='home', personas=PERSONAS)

@app.route('/simulator', methods=['GET', 'POST'])
def simulator():
    """Main simulation route."""
    results = []
    break_even = 0
    params = get_defaults()

    # Handle 'Persona' selection from URL
    persona_key = request.args.get('persona')
    if persona_key and persona_key in PERSONAS:
        params = PERSONAS[persona_key]['params'].copy()
        # Convert decimal growth to percentage for display
        if params['monthly_growth'] < 1:
            params['monthly_growth'] *= 100

    # Handle 'Load Scenario'
    load_name = request.args.get('load')
    if load_name:
        loaded = scenarios.load_scenario(load_name)
        if loaded:
            params.update(loaded)
            if params['monthly_growth'] < 1:
                params['monthly_growth'] *= 100

    if request.method == 'POST':
        # Handle Save
        if request.form.get('save_name'):
            save_data = {
                'fixed_costs': float(request.form.get('fixed_costs')),
                'price': float(request.form.get('price')),
                'variable_cost': float(request.form.get('variable_cost')),
                'initial_sales': int(request.form.get('initial_sales')),
                'monthly_growth': float(request.form.get('monthly_growth')) / 100.0,
                'months': int(request.form.get('months'))
            }
            scenarios.save_scenario(request.form.get('save_name'), save_data)

        # Handle Run
        try:
            # Update params from form
            params['fixed_costs'] = float(request.form.get('fixed_costs'))
            params['price'] = float(request.form.get('price'))
            params['variable_cost'] = float(request.form.get('variable_cost'))
            params['initial_sales'] = int(request.form.get('initial_sales'))
            params['monthly_growth'] = float(request.form.get('monthly_growth'))
            params['months'] = int(request.form.get('months'))

            results = project_months(
                params['fixed_costs'],
                params['price'],
                params['variable_cost'],
                params['initial_sales'],
                params['monthly_growth'] / 100.0,
                params['months']
            )
            break_even = break_even_month(results)
        except (ValueError, TypeError):
            pass

    return render_template(
        'simulator.html', mode='simulator', params=params,
        results=results, break_even=break_even
    )

@app.route('/sensitivity', methods=['GET', 'POST'])
def sensitivity():
    """Sensitivity Analysis Route."""
    params = get_defaults()
    results = []
    if request.method == 'POST':
        try:
            params['fixed_costs'] = float(request.form.get('fixed_costs'))
            params['price'] = float(request.form.get('price'))
            params['variable_cost'] = float(request.form.get('variable_cost'))
            params['initial_sales'] = int(request.form.get('initial_sales'))
            params['monthly_growth'] = float(request.form.get('monthly_growth'))
            params['months'] = int(request.form.get('months'))

            vary = request.form.get('vary_param')
            rng = float(request.form.get('range_pct', 20))

            results = sensitivity_analysis(
                params['fixed_costs'], params['price'], params['variable_cost'],
                params['initial_sales'], params['monthly_growth'] / 100.0, params['months'],
                parameter=vary, variation_range=rng / 100.0
            )
        except (ValueError, TypeError):
            pass
    return render_template('simulator.html', mode='sensitivity', params=params, results=results)

@app.route('/cohort', methods=['GET', 'POST'])
def cohort():
    """Cohort Analysis Route."""
    results = []
    params = {'initial_users': 1000, 'arpu': 50, 'retention': 90, 'months': 12}
    if request.method == 'POST':
        try:
            params['initial_users'] = int(request.form.get('initial_users'))
            params['arpu'] = float(request.form.get('arpu'))
            params['retention'] = float(request.form.get('retention'))
            params['months'] = int(request.form.get('months'))
            churn = 1.0 - (params['retention'] / 100.0)
            results = cohort_projection(params['initial_users'], params['arpu'], churn, params['months'])
        except (ValueError, TypeError):
            pass
    return render_template('simulator.html', mode='cohort', params=params, results=results)

@app.route('/compare', methods=['GET', 'POST'])
def compare():
    """Scenario Comparison Route."""
    saved = scenarios.list_scenarios()
    results_a, results_b = [], []
    name_a, name_b = None, None
    if request.method == 'POST':
        name_a, name_b = request.form.get('scenario_a'), request.form.get('scenario_b')
        if name_a and name_b:
            da = scenarios.load_scenario(name_a)
            db = scenarios.load_scenario(name_b)
            if da and db:
                results_a = project_months(
                    da['fixed_costs'], da['price'], da['variable_cost'],
                    da['initial_sales'], da['monthly_growth'], da['months']
                )
                results_b = project_months(
                    db['fixed_costs'], db['price'], db['variable_cost'],
                    db['initial_sales'], db['monthly_growth'], db['months']
                )
    return render_template(
        'simulator.html', mode='compare', saved=saved,
        results_a=results_a, results_b=results_b,
        name_a=name_a, name_b=name_b
    )

@app.route('/manage', methods=['GET', 'POST'])
def manage():
    """Scenario Management Route."""
    if request.method == 'POST':
        if request.form.get('delete_name'):
            scenarios.delete_scenario(request.form.get('delete_name'))
    saved = scenarios.list_scenarios()
    return render_template('simulator.html', mode='manage', saved=saved)

if __name__ == '__main__':
    app.run(debug=True, port=5002)