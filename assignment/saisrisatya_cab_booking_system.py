import json
from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum


class PaymentMethod(Enum):
    UPI = "UPI"
    CARD = "CARD"
    WALLET = "WALLET"


class PricingType(Enum):
    NORMAL = "NORMAL"
    SURGE = "SURGE"


class Config:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.app_name = "QuickCab"
        self.currency_symbol = "₹"
        self.normal_rate = 10
        self.surge_rate = 25
    
    def get_app_name(self):
        return self.app_name
    
    def get_currency_symbol(self):
        return self.currency_symbol
    
    def set_pricing_rates(self, normal, surge):
        self.normal_rate = normal
        self.surge_rate = surge
    
    def get_rate(self, pricing_type):
        return self.surge_rate if pricing_type == PricingType.SURGE else self.normal_rate


class PricingStrategy(ABC):
    @abstractmethod
    def calculate_fare(self, distance):
        pass


class NormalPricing(PricingStrategy):
    def calculate_fare(self, distance):
        config = Config()
        return distance * config.normal_rate


class SurgePricing(PricingStrategy):
    def calculate_fare(self, distance):
        config = Config()
        return distance * config.surge_rate


class PaymentProcessor(ABC):
    @abstractmethod
    def process_payment(self, amount):
        pass


class UPIPayment(PaymentProcessor):
    def process_payment(self, amount):
        return f"Processing UPI payment of {Config().get_currency_symbol()}{amount}"


class CardPayment(PaymentProcessor):
    def process_payment(self, amount):
        return f"Processing Card payment of {Config().get_currency_symbol()}{amount}"


class WalletPayment(PaymentProcessor):
    def process_payment(self, amount):
        return f"Processing Wallet payment of {Config().get_currency_symbol()}{amount}"


class PaymentFactory:
    @staticmethod
    def get_payment_processor(payment_method):
        processors = {
            PaymentMethod.UPI: UPIPayment(),
            PaymentMethod.CARD: CardPayment(),
            PaymentMethod.WALLET: WalletPayment()
        }
        return processors.get(payment_method)


class User:
    def __init__(self, user_id, name, phone):
        self.user_id = user_id
        self.name = name
        self.phone = phone
    
    def get_details(self):
        return f"User: {self.name} (ID: {self.user_id})"


class Driver:
    def __init__(self, driver_id, name, vehicle_number):
        self.driver_id = driver_id
        self.name = name
        self.vehicle_number = vehicle_number
        self.available = True
    
    def get_details(self):
        return f"Driver: {self.name}, Vehicle: {self.vehicle_number}"


class Ride:
    def __init__(self, ride_id, user, pickup, destination, distance):
        self.ride_id = ride_id
        self.user = user
        self.pickup = pickup
        self.destination = destination
        self.distance = distance
        self.fare = 0
        self.driver = None
        self.pricing_strategy = None
        self.payment_method = None
        self.status = "PENDING"
    
    def set_pricing_strategy(self, strategy):
        self.pricing_strategy = strategy
    
    def calculate_fare(self):
        if self.pricing_strategy:
            self.fare = self.pricing_strategy.calculate_fare(self.distance)
        return self.fare
    
    def assign_driver(self, driver):
        self.driver = driver
        self.status = "ASSIGNED"
    
    def set_payment_method(self, payment_method):
        self.payment_method = payment_method
    
    def complete_ride(self):
        self.status = "COMPLETED"
    
    def get_summary(self):
        summary = f"\n{'='*50}\n"
        summary += f"Ride ID: {self.ride_id}\n"
        summary += f"{self.user.get_details()}\n"
        summary += f"Pickup: {self.pickup}\n"
        summary += f"Destination: {self.destination}\n"
        summary += f"Distance: {self.distance} km\n"
        summary += f"Fare: {Config().get_currency_symbol()}{self.fare}\n"
        if self.driver:
            summary += f"{self.driver.get_details()}\n"
        summary += f"Status: {self.status}\n"
        summary += f"{'='*50}\n"
        return summary


class AuthenticationLogger:
    def __init__(self):
        self.logs = []
    
    def log(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.logs.append(log_entry)
        print(log_entry)
    
    def get_logs(self):
        return self.logs


class BookingDecorator(ABC):
    def __init__(self, booking_service):
        self.booking_service = booking_service
    
    @abstractmethod
    def book_ride(self, user, pickup, destination, distance, pricing_type, payment_method):
        pass


class AuthenticatedBooking(BookingDecorator):
    def __init__(self, booking_service, auth_logger):
        super().__init__(booking_service)
        self.auth_logger = auth_logger
    
    def book_ride(self, user, pickup, destination, distance, pricing_type, payment_method):
        self.auth_logger.log(f"Authentication check for user {user.user_id}")
        self.auth_logger.log(f"User {user.user_id} authenticated successfully")
        
        result = self.booking_service.book_ride(user, pickup, destination, distance, pricing_type, payment_method)
        
        self.auth_logger.log(f"Ride {result.ride_id} booked for user {user.user_id}")
        return result


class BookingService:
    def __init__(self):
        self.rides = []
        self.ride_counter = 1
    
    def book_ride(self, user, pickup, destination, distance, pricing_type, payment_method):
        ride = Ride(f"R{self.ride_counter:03d}", user, pickup, destination, distance)
        self.ride_counter += 1
        
        if pricing_type == PricingType.SURGE:
            ride.set_pricing_strategy(SurgePricing())
        else:
            ride.set_pricing_strategy(NormalPricing())
        
        ride.calculate_fare()
        ride.set_payment_method(payment_method)
        self.rides.append(ride)
        
        return ride
    
    def assign_driver_to_ride(self, ride, driver):
        ride.assign_driver(driver)
    
    def complete_ride(self, ride):
        processor = PaymentFactory.get_payment_processor(ride.payment_method)
        if processor is not None:
            payment_msg = processor.process_payment(ride.fare)
            print(payment_msg)
        else:
            print(f"Error: No payment processor found for method {ride.payment_method}")
        ride.complete_ride()


class CabBookingSystem:
    def __init__(self):
        self.config = Config()
        self.booking_service = BookingService()
        self.auth_logger = AuthenticationLogger()
        self.authenticated_booking = AuthenticatedBooking(self.booking_service, self.auth_logger)
    
    def display_welcome(self):
        # print(f"\n{'='*50}")
        print(f"Welcome to {self.config.get_app_name()}")
        print(f"{'='*50}\n")
    
    def book_ride(self, user, pickup, destination, distance, pricing_type, payment_method):
        ride = self.authenticated_booking.book_ride(user, pickup, destination, distance, pricing_type, payment_method)
        return ride
    
    def update_pricing(self, normal_rate, surge_rate):
        self.config.set_pricing_rates(normal_rate, surge_rate)
        print(f"Pricing updated: Normal={Config().get_currency_symbol()}{normal_rate}/km, Surge={Config().get_currency_symbol()}{surge_rate}/km")


def main():
    system = CabBookingSystem()
    system.display_welcome()
    
    user1 = User("U001", "Raj Kumar", "9876543210")
    user2 = User("U002", "Priya Singh", "9876543211")
    
    driver1 = Driver("D001", "Arjun", "AP09XX1234")
    driver2 = Driver("D002", "Vikram", "AP09YY5678")
    
    print("Booking Ride 1 (Normal Pricing, UPI Payment)")
    ride1 = system.book_ride(user1, "Benz Circle", "Vijayawada Airport", 12, PricingType.NORMAL, PaymentMethod.UPI)
    system.booking_service.assign_driver_to_ride(ride1, driver1)
    print(ride1.get_summary())
    
    print("Booking Ride 2 (Surge Pricing, Card Payment)")
    ride2 = system.book_ride(user2, "Gandhi Nagar", "MG Road", 8, PricingType.SURGE, PaymentMethod.CARD)
    system.booking_service.assign_driver_to_ride(ride2, driver2)
    print(ride2.get_summary())
    
    print("Booking Ride 3 (Normal Pricing, Wallet Payment)")
    ride3 = system.book_ride(user1, "Gunadala", "Prakash Nagar", 5, PricingType.NORMAL, PaymentMethod.WALLET)
    system.booking_service.assign_driver_to_ride(ride3, driver1)
    print(ride3.get_summary())
    
    print("\nChanging pricing strategy at runtime...")
    system.update_pricing(12, 30)
    
    print("\nBooking Ride 4 with new pricing (Surge Pricing, UPI Payment)")
    ride4 = system.book_ride(user2, "Patamata", "Benz Circle", 6, PricingType.SURGE, PaymentMethod.UPI)
    system.booking_service.assign_driver_to_ride(ride4, driver2)
    print(ride4.get_summary())
    
    print("\nCompleting rides...")
    system.booking_service.complete_ride(ride1)
    system.booking_service.complete_ride(ride2)
    system.booking_service.complete_ride(ride3)
    system.booking_service.complete_ride(ride4)
    
    print("\n\nAuthentication Logs:")
    print("-" * 50)
    for log in system.auth_logger.get_logs():
        print(log)


if __name__ == "__main__":
    main()