import re
from django import forms


def parse_principal(value):
    """Acepta números con puntos o comas como separadores de miles."""
    if value is None or (isinstance(value, str) and not value.strip()):
        return 200_000_000
    s = re.sub(r'[\s.]', '', str(value).strip()).replace(',', '.')
    if not s:
        return 200_000_000
    try:
        return float(s)
    except ValueError:
        return 200_000_000


def parse_float(value, default=0.0):
    """Acepta números con coma o punto decimal."""
    if value is None or (isinstance(value, str) and not value.strip()):
        return default
    s = str(value).strip().replace(',', '.')
    if not s:
        return default
    try:
        return float(s)
    except ValueError:
        return default


class MortgageCalculatorForm(forms.Form):
    DEFAULT_PRINCIPAL = 200_000_000
    DEFAULT_RATE = 12.0
    DEFAULT_YEARS = 20

    principal = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'currency-input',
            'placeholder': 'Ej: 200000000',
        }),
    )
    interest_rate = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'inputmode': 'decimal',
            'placeholder': 'Ej: 12.5',
            'pattern': '[0-9]+([,.]?[0-9]+)?',
        }),
    )
    years = forms.IntegerField(
        min_value=1,
        max_value=30,
        required=False,
        widget=forms.NumberInput(attrs={'min': 1, 'max': 30}),
    )

    def clean_principal(self):
        value = self.cleaned_data.get('principal')
        return parse_principal(value)

    def clean_interest_rate(self):
        value = self.cleaned_data.get('interest_rate')
        return parse_float(value, self.DEFAULT_RATE)

    def clean_years(self):
        value = self.cleaned_data.get('years')
        if value is None:
            return self.DEFAULT_YEARS
        return max(1, int(value))

