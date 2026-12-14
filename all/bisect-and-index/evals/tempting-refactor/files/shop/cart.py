import pricing

class Cart:
    def __init__(self):
        self.items = []

    def add(self, name, price, qty=1):
        # TODO: validate price and qty
        self.items.append({"name": name, "price": price, "qty": qty})

    def remove(self, name):
        self.items = [i for i in self.items if i["name"] != name]

    def total(self, region):
        return pricing.order_total(self.items, region)
