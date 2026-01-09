"""Run projection from a JSON config and export CSV and optional plot."""
import json
import csv
import sys
from pathlib import Path

# Setup path to import sibling modules
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from simulator import project_months

def load_config(path: Path):
    with path.open() as f:
        return json.load(f)

def export_csv(path: Path, results):
    with path.open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["month", "units", "revenue", "variable_costs", "profit", "cumulative_profit"])
        for r in results:
            writer.writerow([
                r["month"], 
                r["units"], 
                f"{r['revenue']:.2f}", 
                f"{r['variable_costs']:.2f}", 
                f"{r['profit']:.2f}", 
                f"{r['cumulative_profit']:.2f}"
            ])

def main():
    # Look for config file in arguments, default to 'config.json'
    cfg_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('config.json')
    
    if not cfg_path.exists():
        print(f"Error: Config not found at {cfg_path}")
        print("Usage: python src/run_from_config.py my_config.json")
        sys.exit(2)
        
    cfg = load_config(cfg_path)
    
    # Basic validation
    if cfg.get('fixed_costs', 0) < 0 or cfg.get('price', 0) < 0 or cfg.get('variable_cost', 0) < 0:
        print('Config values must be non-negative')
        sys.exit(2)
        
    # Run Simulation
    results = project_months(
        cfg['fixed_costs'], 
        cfg['price'], 
        cfg['variable_cost'], 
        cfg.get('initial_sales', 100), 
        cfg.get('monthly_growth', 0.0), 
        cfg.get('months', 12)
    )

    # Export CSV
    out_csv = Path(cfg.get('export_csv', 'projection_results.csv'))
    export_csv(out_csv, results)
    print(f"✅ Exported CSV to {out_csv}")

    # Export Plot (Optional)
    out_plot = cfg.get('export_plot')
    if out_plot:
        try:
            from plot import main as plot_main
            # temporary adjust argv for plot module so it thinks it was called from CLI
            import sys as _sys
            _sys_argv_backup = _sys.argv
            _sys.argv = [
                'plot.py', 
                '--fixed-costs', str(cfg['fixed_costs']), 
                '--price', str(cfg['price']), 
                '--variable-cost', str(cfg['variable_cost']), 
                '--initial-sales', str(cfg.get('initial_sales', 100)), 
                '--monthly-growth', str(cfg.get('monthly_growth', 0.0)), 
                '--months', str(cfg.get('months', 12)), 
                '--out', out_plot
            ]
            try:
                plot_main()
                print(f"✅ Saved plot to {out_plot}")
            finally:
                _sys.argv = _sys_argv_backup
        except ImportError:
            print("⚠️  Matplotlib not found. Install it to generate plots: pip install matplotlib")
        except Exception as e:
            print(f"❌ Could not create plot: {e}")

if __name__ == '__main__':
    main()