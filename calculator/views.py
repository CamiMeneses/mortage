import json
import re
from django.shortcuts import render
from .forms import MortgageCalculatorForm
from .logic import MortgageCalculator


def _parse_extra_payments(post):
    """Extrae abonos extra del POST. Devuelve dict mes -> (monto, tipo)."""
    extra_months = post.getlist('extra_month[]')
    extra_amounts = post.getlist('extra_amount[]')
    extra_types = post.getlist('extra_type[]')
    result = {}
    for m, a, t in zip(extra_months, extra_amounts, extra_types):
        if not m or not a:
            continue
        try:
            amount_str = re.sub(r'[\s.]', '', str(a).strip()).replace(',', '.')
            if amount_str:
                typ = (t or 'reduction_term').strip() or 'reduction_term'
                result[int(m)] = (float(amount_str), typ)
        except (ValueError, TypeError):
            continue
    return result


def _build_initial_extra_list(post):
    """Lista de dicts para repoblar el formulario de abonos extra."""
    extra_months = post.getlist('extra_month[]')
    extra_amounts = post.getlist('extra_amount[]')
    extra_types = post.getlist('extra_type[]')
    out = []
    for m, a, t in zip(extra_months, extra_amounts, extra_types):
        if not m or not a:
            continue
        try:
            amount_str = re.sub(r'[\s.]', '', str(a).strip()).replace(',', '.')
            if amount_str:
                out.append({
                    'month': int(m),
                    'amount': float(amount_str),
                    'type': (t or 'reduction_term').strip() or 'reduction_term',
                })
        except (ValueError, TypeError):
            continue
    return out


def calculator_view(request):
    results = None
    initial_data = {'extra_payments': []}
    form = MortgageCalculatorForm(
        initial={
            'principal': MortgageCalculatorForm.DEFAULT_PRINCIPAL,
            'interest_rate': MortgageCalculatorForm.DEFAULT_RATE,
            'years': MortgageCalculatorForm.DEFAULT_YEARS,
        }
    )

    if request.method == 'POST':
        form = MortgageCalculatorForm(request.POST)
        if form.is_valid():
            principal = form.cleaned_data['principal']
            interest_rate = form.cleaned_data['interest_rate']
            years = form.cleaned_data['years']
            extra_payments = _parse_extra_payments(request.POST)

            calc = MortgageCalculator(principal, interest_rate, years, extra_payments)
            results = calc.generate_schedule()

        initial_data['extra_payments'] = _build_initial_extra_list(request.POST)

    return render(request, 'calculator/index.html', {
        'form': form,
        'results': results,
        'schedule_json': json.dumps(results['schedule']) if results else None,
        'initial_data': initial_data,
    })
