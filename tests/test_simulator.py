import unittest
import sys
import os

# Fix path to import src modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from simulator import project_months, break_even_month, break_even_units

class TestSimulator(unittest.TestCase):

    def test_basic_profitability(self):
        """Test a simple scenario where we know the answer."""
        # Fixed: 1000, Price: 10, Var: 5, Sales: 100 (Profit = 1000 - 500 - 1000 = -500)
        results = project_months(
            fixed_costs=1000, 
            price=10, 
            variable_cost=5, 
            initial_sales=100, 
            monthly_growth=0.0, 
            months=1
        )
        self.assertEqual(results[0]['profit'], -500)
        self.assertEqual(results[0]['revenue'], 1000)

    def test_break_even_calculation(self):
        """Test if the break-even month logic works."""
        # Scenario: Start losing money, eventually make profit
        # Month 1: -500, Month 2: +0 (Break even), Month 3: +500
        # This requires tweaking inputs precisely, but we can test the function logic directly.
        
        mock_results = [
            {'month': 1, 'cumulative_profit': -500},
            {'month': 2, 'cumulative_profit': -100},
            {'month': 3, 'cumulative_profit': 200}, # Break even here
            {'month': 4, 'cumulative_profit': 600},
        ]
        be_month = break_even_month(mock_results)
        self.assertEqual(be_month, 3)

    def test_break_even_never_reached(self):
        """Test that it returns 0 if we never make a profit."""
        mock_results = [
            {'month': 1, 'cumulative_profit': -500},
            {'month': 2, 'cumulative_profit': -1000},
        ]
        self.assertEqual(break_even_month(mock_results), 0)

    def test_break_even_units_formula(self):
        """Test the pure math formula."""
        # Fixed: 1000, Margin: 10 - 5 = 5. Units needed = 1000 / 5 = 200.
        units = break_even_units(1000, 10, 5)
        self.assertEqual(units, 200)

    def test_impossible_break_even(self):
        """If variable cost > price, we return infinity."""
        units = break_even_units(1000, 10, 20) # Losing 10 per unit
        self.assertEqual(units, float('inf'))

if __name__ == '__main__':
    unittest.main()