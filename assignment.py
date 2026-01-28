from abc import ABC, abstractmethod

class AppConfig:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AppConfig, cls).__new__(cls)
            cls._instance.app_name = "MiniCab"
            cls._instance.currency_symbol = "₹"
        return cls._instance

class PricingStrategy(ABC):

    @abstractmethod
    def calculate_fare(self, distance_km: float) -> float:
        pass


class NormalPricing(PricingStrategy):

    def calculate_fare(self, distance_km: float) -> float:
        return distance_km * 10


class SurgePricing(PricingStrategy):

    def calculate_fare(self, distance_km: float) -> float:
        return distance_km * 25


class PaymentMethod(ABC):

    @abstractmethod
    def pay(self, amount: float):
        pass


class UpiPayment(PaymentMethod):

    def pay(self, amount: float):
        print(f"paid {amount} via upi")


class CardPayment(PaymentMethod):

    def pay(self, amount: float):
        print(f"paid {amount} via card")


class WalletPayment(PaymentMethod):

    def pay(self, amount: float):
        print(f"paid {amount} via wallet")


class RideBookingService:

    def __init__(self, pricing_strategy: PricingStrategy, payment_method: PaymentMethod):
        self.pricing_strategy = pricing_strategy
        self.payment_method = payment_method

    def set_pricing_strategy(self, pricing_strategy: PricingStrategy):
        self.pricing_strategy = pricing_strategy

    def set_payment_method(self, payment_method: PaymentMethod):
        self.payment_method = payment_method

    def book_ride(self, distance_km: float):
        fare = self.pricing_strategy.calculate_fare(distance_km)
        self.payment_method.pay(fare)

        config = AppConfig()
        print(f"ride booked using {config.app_name} | total: {config.currency_symbol}{fare}")


class BookingDecorator(RideBookingService):

    def __init__(self, wrapped: RideBookingService):
        self.wrapped = wrapped

    def book_ride(self, distance_km: float):
        self.wrapped.book_ride(distance_km)


class LoggingDecorator(BookingDecorator):

    def book_ride(self, distance_km: float):
        print("log: booking started")
        self.wrapped.book_ride(distance_km)
        print("log: booking finished")


class AuthenticationDecorator(BookingDecorator):

    def book_ride(self, distance_km: float):
        if not self.authenticate():
            print("authentication failed")
            return
        self.wrapped.book_ride(distance_km)

    def authenticate(self) -> bool:
        #simulated authentication
        return True


if __name__ == "__main__":

    pricing = NormalPricing()
    payment = UpiPayment()

    service = RideBookingService(pricing, payment)

    #add decorators without touching original code
    service = LoggingDecorator(service)
    service = AuthenticationDecorator(service)

    service.book_ride(10)

    print("----- switching pricing and payment at runtime -----")

    service.wrapped.set_pricing_strategy(SurgePricing())
    service.wrapped.set_payment_method(CardPayment())

    service.book_ride(10)
