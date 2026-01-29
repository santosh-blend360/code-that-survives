from system import CabBookingSystem
from strategies import NormalPricing, SurgePricing, UPIPayment, CardPayment, WalletPayment

# 1. Initialize System
app = CabBookingSystem(NormalPricing())

# 2. Normal Ride with UPI
app.book_ride(12, UPIPayment())

# 3. CHANGE PRICING AT RUNTIME (Surge starts)
app.pricing_strategy = SurgePricing()

# 4. Surge Ride with Card
app.book_ride(8, CardPayment())

# 5. Surge Ride with Wallet
app.book_ride(5, WalletPayment())