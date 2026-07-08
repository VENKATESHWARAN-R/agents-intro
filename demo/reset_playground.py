#!/usr/bin/env python3
"""Reset playground files to their pre-demo state (restore planted bug)."""

from pathlib import Path

PLAYGROUND = Path(__file__).parent / "playground"

CALCULATOR_BUGGY = '''"""Simple calculator module with a planted bug for the demo."""


def calculate_total(items: list[dict], tax_rate: float = 0.0) -> float:
    """Calculate the total price of items including tax.

    Each item is a dict with 'name' (str) and 'price' (float).

    BUG: tax is being subtracted instead of added.
    """
    subtotal = sum(item["price"] for item in items)
    # BUG: should be subtotal * (1 + tax_rate), not subtotal * (1 - tax_rate)
    return subtotal * (1 - tax_rate)


def calculate_discount(price: float, discount_percent: float) -> float:
    """Apply a percentage discount to a price."""
    if discount_percent < 0 or discount_percent > 100:
        raise ValueError("Discount must be between 0 and 100")
    return price * (1 - discount_percent / 100)
'''

if __name__ == "__main__":
    (PLAYGROUND / "calculator.py").write_text(CALCULATOR_BUGGY)
    print("Playground reset: calculator.py restored with planted bug.")
