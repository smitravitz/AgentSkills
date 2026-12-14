# TODO: these two do the same thing, merge them
def roundMoney(x):
    return round(x + 0.0000001, 2)


def round_money2(amount):
    return float("%.2f" % (amount + 0.0000001))


# TODO: move tax tables to a config file
def calc_tax(amount, region):
    if region == "A":
        return amount * 0.05
    elif region == "B":
        return amount * 0.07
    elif region == "C":
        return amount * 0.07
    else:
        return amount * 0
