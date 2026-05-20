from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required
from simulator import project_months, break_even_month
import scenarios
import time
import traceback
import json
import google.genai as genai
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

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

        results = project_months(
            fixed_costs,
            price,
            variable_cost,
            initial_sales,
            monthly_growth,
            months
        )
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


@api.route('/ask-agent', methods=['POST'])
@login_required
def ask_agent():
    """AI Business Advisor endpoint with Model Fallback."""

    data = request.json
    if not data:
        return jsonify({
            "status": "error",
            "answer": "No data provided."
        }), 400

    question = data.get('question', '').strip()

    if not question:
        return jsonify({
            "status": "error",
            "answer": "Please enter a question."
        }), 400

    # THE DATA CROWBAR: Check if frontend sent simulation data
    sim_context = data.get('context', '')
    if sim_context:
        sim_context_str = (
            json.dumps(sim_context, indent=2)
            if isinstance(sim_context, (dict, list))
            else str(sim_context)
        )
        final_prompt = (
            "You are the CEOAI advisor embedded in the Startup Profitability Simulator web app. "
            "Your scope is strictly business oriented and limited to this simulator. "
            "Use only the provided simulation input values and computed metrics. "
            "Do not answer unrelated general questions or speculate about outside domains.\n\n"
            f"Simulation data:\n{sim_context_str}\n\n"
            f"Question: {question}\n\n"
            "Based on the simulator values, identify the current break-even status, profitability trend, and cash flow outlook. "
            "Then give one specific recommendation for pricing, costs, customer acquisition, or growth."
        )
    else:
        final_prompt = (
            "You are the CEOAI advisor embedded in the Startup Profitability Simulator web app. "
            "Your scope is strictly business oriented and limited to this simulator. "
            f"Question: {question}\n\n"
            "If you do not have simulator data, ask the user to provide the simulator inputs or results needed to answer."
        )

    try:
        # Get API key from environment variables
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            print("[CeoAI] ERROR: API key not configured")
            return jsonify({
                "status": "error",
                "answer": "CeoAI is not configured. Please check API key "
                          "configuration."
            }), 500

        # Initialize the client
        client = genai.Client(api_key=api_key)

        # Initialize the system instruction
        system_prompt = (
            "You are the CEOAI advisor for the Startup Profitability Simulator. "
            "Your job is to provide high-quality, business-oriented startup advice using only the simulator inputs and computed results. "
            "Do not answer unrelated general questions or speculate about outside domains. "
            "Always mention the current break-even status, gross margin or profitability trend, cash flow risk, and whether the model is sustainable. "
            "Provide one specific, actionable recommendation for pricing, costs, sales, customer acquisition, or growth. "
            "If the user asks something outside the simulator's business scope, explain that you can only advise within the startup profitability simulator."
        )

        # THE FAILOVER STRATEGY: List models in order of preference
        fallback_models = [
            'gemini-2.5-flash',
            'gemini-1.5-pro',
            'gemini-1.5-flash'
        ]

        answer = None

        print(f"[CeoAI] Processing question: {question[:50]}...")

        # Loop through the models until one works
        for model_name in fallback_models:
            try:
                print(f"[CeoAI] Attempting to use model: {model_name}...")

                response = client.models.generate_content(
                    model=model_name,
                    contents=final_prompt,
                    config=genai.types.GenerateContentConfig(
                        system_instruction=system_prompt
                    )
                )
                answer = response.text
                print(f"[CeoAI] Success! {model_name} answered the question.")
                break  # If it succeeds, break out of the loop!

            except Exception as model_error:
                print(
                    f"[CeoAI] {model_name} failed or is out of quota. "
                    f"Trying next... Error snippet: {str(model_error)[:50]}"
                )
                # Brief pause to prevent rate-limit cascading failures
                time.sleep(1)
                continue  # Skip to the next model in the list

        # Check if ALL models failed
        if answer is None:
            return jsonify({
                "status": "error",
                "answer": (
                    "All AI models are currently busy or out of quota. "
                    "Please wait a minute and try again."
                )
            }), 503

        return jsonify({
            "status": "success",
            "answer": answer
        })

    except Exception as e:
        print(f"[CeoAI] Exception: {str(e)}")
        traceback.print_exc()
        return jsonify({
            "status": "error",
            "answer": f"Error communicating with CeoAI: {str(e)}"
        }), 500
