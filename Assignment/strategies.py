from abc import ABC, abstractmethod

# --- PRICING RULES (Strategy Pattern) ---
class PricingStrategy(ABC):
    @abstractmethod
    def calculate(self, distance): pass

class NormalPricing(PricingStrategy):
    def calculate(self, distance):
        return distance * 10  # Requirement: ₹10/km

class SurgePricing(PricingStrategy):
    def calculate(self, distance):
        return distance * 25  # Requirement: ₹25/km

# --- PAYMENT METHODS (Strategy Pattern) ---
class PaymentMethod(ABC):
    @abstractmethod
    def pay(self, amount, currency): pass

class UPIPayment(PaymentMethod):
    def pay(self, amount, currency):
        print(f"Payment of {currency}{amount} successful via UPI.")

class CardPayment(PaymentMethod):
    def pay(self, amount, currency):
        print(f"Payment of {currency}{amount} successful via Credit/Debit Card.")

class WalletPayment(PaymentMethod):
    def pay(self, amount, currency):
        print(f"Payment of {currency}{amount} successful via Digital Wallet.")