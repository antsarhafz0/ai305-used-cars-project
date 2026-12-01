"""Call the two endpoints of the running container and print the results."""
import requests

URL = "http://localhost:5000"

camry = {
    "Year": 2018, "Engine_Size": 2.5, "Mileage": 90000, "Make": "Toyota", "Type": "Camry",
    "Origin": "Saudi", "Color": "White", "Options": "Full", "Fuel_Type": "Gas",
    "Gear_Type": "Automatic", "Region": "Riyadh",
}
hilux = {
    "Year": 2015, "Engine_Size": 2.7, "Mileage": 180000, "Make": "Toyota", "Type": "Hilux",
    "Origin": "Saudi", "Color": "White", "Options": "Standard", "Fuel_Type": "Gas",
    "Region": "Qassim", "Price": 0,
}

print("health:", requests.get(f"{URL}/health").json())
print("price  :", requests.post(f"{URL}/predict/price", json=camry).json())
print("gear   :", requests.post(f"{URL}/predict/gear_type", json=hilux).json())
print("error  :", requests.post(f"{URL}/predict/price", json={"Year": 2018}).json())
