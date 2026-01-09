import json
import os
import glob

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCENARIO_DIR = os.path.join(BASE_DIR, 'scenarios')

def ensure_dir():
    if not os.path.exists(SCENARIO_DIR):
        os.makedirs(SCENARIO_DIR)

def save_scenario(name, params):
    ensure_dir()
    safe_name = "".join([c for c in name if c.isalpha() or c.isdigit() or c in (' ', '-', '_')]).strip()
    if not safe_name: return False
    filepath = os.path.join(SCENARIO_DIR, f"{safe_name}.json")
    with open(filepath, 'w') as f:
        json.dump(params, f, indent=4)
    return True

def load_scenario(name):
    filepath = os.path.join(SCENARIO_DIR, f"{name}.json")
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            return json.load(f)
    return None

def list_scenarios():
    ensure_dir()
    files = glob.glob(os.path.join(SCENARIO_DIR, "*.json"))
    return [os.path.basename(f).replace('.json', '') for f in files]

def delete_scenario(name):
    filepath = os.path.join(SCENARIO_DIR, f"{name}.json")
    if os.path.exists(filepath):
        os.remove(filepath)
        return True
    return False