from strategies import PricingStrategy, PaymentMethod

# --- SHARED CONFIGURATION (Singleton Pattern) ---
class AppConfig:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AppConfig, cls).__new__(cls)
            # Requirements: App name and Currency
            cls._instance.app_name = "Mini Cab Booking"
            cls._instance.currency = "₹"
        return cls._instance

# --- LOGGING & AUTH (Decorator Pattern) ---
# This wraps the function without modifying its internal code
def apply_security_and_logs(func):
    def wrapper(self, distance, payment_method):
        print("\n" + "="*30)
        print("[AUTH] User Identity Verified.")
        print(f"[LOG] Initiating booking for {distance}km...")
        
        result = func(self, distance, payment_method)
        
        print("[LOG] Ride booking transaction logged in database.")
        print("="*30)
        return result
    return wrapper

class CabBookingSystem:
    def __init__(self, pricing_strategy: PricingStrategy):
        self.config = AppConfig()
        self.pricing_strategy = pricing_strategy # Pricing is changeable

    @apply_security_and_logs
    def book_ride(self, distance, payment_method: PaymentMethod):
        # Calculation based on distance
        fare = self.pricing_strategy.calculate(distance)
        
        print(f"Welcome to {self.config.app_name}")
        print(f"Fare calculated: {self.config.currency}{fare}")
        
        # Payment logic is NOT hardcoded (it uses the passed strategy)
        payment_method.pay(fare, self.config.currency)