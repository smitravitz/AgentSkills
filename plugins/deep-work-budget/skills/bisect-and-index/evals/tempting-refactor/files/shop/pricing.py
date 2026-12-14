from utils import roundMoney, round_money2, calc_tax

DISCOUNT_RATE = 0.10
DISCOUNT_THRESHOLD = 1000  # orders over $100 get the discount


def apply_discount(total):
    if total > DISCOUNT_THRESHOLD:
        total = total - total * DISCOUNT_RATE
    return roundMoney(total)


def order_total(items, region):
    subtotal = 0
    for i in items:
        subtotal = subtotal + i["price"] * i["qty"]
    subtotal = apply_discount(subtotal)
    tax = calc_tax(subtotal, region)
    return round_money2(subtotal + tax)
