from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from simulator import project_months, break_even_month
import scenarios

# Create a Blueprint (a modular piece of the app)
api = Blueprint('api', __name__, url_prefix='/api')

@api.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "version": "2.0"})

@api.route('/simulate', methods=['POST'])
def run_simulation():
    if not current_user.is_authenticated:
        return jsonify({"error": "Authentication required"}), 401
    
    data = request.json
    try:
        # Extract params with defaults
        fixed_costs = data.get('fixed_costs', 10000)
        price = data.get('price', 50)
        variable_cost = data.get('variable_cost', 20)
        initial_sales = data.get('initial_sales', 200)
        monthly_growth = data.get('monthly_growth', 0.05)
        months = data.get('months', 12)

        results = project_months(fixed_costs, price, variable_cost, initial_sales, monthly_growth, months)
        be_month = break_even_month(results)
        
        return jsonify({
            "break_even_month": be_month,
            "results": results
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@api.route('/scenarios', methods=['GET'])
def list_scenarios():
    if not current_user.is_authenticated:
        return jsonify({"error": "Authentication required"}), 401
    
    return jsonify(scenarios.list_scenarios())