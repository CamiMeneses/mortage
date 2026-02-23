from django.test import TestCase, Client
from .logic import MortgageCalculator


class MortgageCalculatorTestCase(TestCase):
    """Tests para la lógica de amortización."""

    def test_schedule_length_without_extra_payments(self):
        calc = MortgageCalculator(principal=100_000_000, annual_interest_rate=12, years=20)
        result = calc.generate_schedule()
        self.assertEqual(len(result['schedule']), 20 * 12)
        self.assertEqual(result['summary']['final_month'], 240)
        self.assertEqual(result['summary']['months_saved'], 0)

    def test_balance_zero_at_end(self):
        calc = MortgageCalculator(principal=50_000_000, annual_interest_rate=10, years=10)
        result = calc.generate_schedule()
        last_row = result['schedule'][-1]
        self.assertEqual(last_row['balance'], 0)

    def test_total_paid_equals_principal_plus_interest(self):
        calc = MortgageCalculator(principal=100_000_000, annual_interest_rate=12, years=15)
        result = calc.generate_schedule()
        total_paid = result['summary']['total_paid']
        total_interest = result['summary']['total_interest']
        self.assertAlmostEqual(total_paid, 100_000_000 + total_interest, places=0)

    def test_extra_payment_reduces_months(self):
        calc = MortgageCalculator(
            principal=100_000_000,
            annual_interest_rate=12,
            years=20,
            extra_payments={12: (20_000_000, 'reduction_term')},
        )
        result = calc.generate_schedule()
        self.assertLess(len(result['schedule']), 240)
        self.assertGreater(result['summary']['months_saved'], 0)
        self.assertEqual(result['summary']['total_extra'], 20_000_000)

    def test_zero_interest(self):
        calc = MortgageCalculator(principal=120_000, annual_interest_rate=0, years=1)
        result = calc.generate_schedule()
        self.assertEqual(len(result['schedule']), 12)
        self.assertEqual(result['summary']['total_interest'], 0)
        self.assertEqual(result['summary']['total_paid'], 120_000)


class CalculatorViewTestCase(TestCase):
    """Tests para la vista de la calculadora."""

    def test_get_calculator_page(self):
        client = Client()
        response = client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Calculadora Hipotecaria', response.content)

    def test_post_calculator_returns_schedule(self):
        import re
        client = Client()
        get_resp = client.get('/')
        self.assertEqual(get_resp.status_code, 200)
        match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', get_resp.content.decode())
        token = match.group(1) if match else ''
        response = client.post('/', {
            'principal': '100000000',
            'interest_rate': '12',
            'years': '20',
            'csrfmiddlewaretoken': token,
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Total Pagado', response.content)
        self.assertIn(b'Tabla de Amortizaci', response.content)
