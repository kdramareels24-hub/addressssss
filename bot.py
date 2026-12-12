import os
import random
import logging
from threading import Thread
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# Logging setup
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Flask app for background running
app_flask = Flask('')

@app_flask.route('/')
def home():
    return "Bot is running!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app_flask.run(host='0.0.0.0', port=port)

# ----------------- DATASETS & WEIGHTED REGIONS -----------------
STATES_DATA = {
    "Uttar Pradesh": {
        "districts": ["Lucknow", "Kanpur", "Varanasi", "Agra", "Meerut", "Prayagraj", "Ghaziabad", "Noida", "Bareilly", "Gorakhpur", "Aligarh", "Moradabad", "Jhansi", "Mathura"],
        "weight": 25,
        "pincode_prefix": ["201", "226", "208", "221", "282", "250", "211", "243", "273"]
    },
    "Bihar": {
        "districts": ["Patna", "Gaya", "Muzaffarpur", "Bhagalpur", "Purnia", "Darbhanga", "Ara", "Begusarai", "Katihar", "Chhapra", "Samastipur"],
        "weight": 20,
        "pincode_prefix": ["800", "823", "842", "812", "854", "846", "802", "851", "841"]
    },
    "Madhya Pradesh": {
        "districts": ["Bhopal", "Indore", "Gwalior", "Jabalpur", "Ujjain", "Sagar", "Dewas", "Satna", "Ratlam", "Rewa", "Katni", "Singrauli"],
        "weight": 20,
        "pincode_prefix": ["462", "452", "474", "482", "456", "470", "455", "485", "457"]
    },
    "Rajasthan": {
        "districts": ["Jaipur", "Jodhpur", "Udaipur", "Kota", "Ajmer", "Bikaner", "Alwar", "Bhilwara", "Sikar", "Pali", "Sri Ganganagar"],
        "weight": 18,
        "pincode_prefix": ["302", "342", "313", "324", "305", "334", "301", "311", "332"]
    },
    "Delhi": {
        "districts": ["New Delhi", "North Delhi", "South Delhi", "West Delhi", "East Delhi", "Central Delhi"],
        "weight": 12,
        "pincode_prefix": ["110"]
    },
    "Maharashtra": {
        "districts": ["Mumbai", "Pune", "Nagpur", "Nashik", "Aurangabad", "Solapur", "Thane", "Kolhapur", "Amravati"],
        "weight": 10,
        "pincode_prefix": ["400", "411", "440", "422", "431", "413", "421"]
    },
    "Karnataka": {
        "districts": ["Bengaluru", "Mysuru", "Hubballi", "Mangaluru", "Belagavi", "Davangere", "Ballari"],
        "weight": 8,
        "pincode_prefix": ["560", "570", "580", "575", "590"]
    }
}

# Clean aur real Road Names (koi fake numbers nahi)
ROAD_NAMES = [
    "MG Road", "Station Road", "Civil Lines", "Main Market Road", "Ring Road", 
    "Subhash Chowk", "Gandhi Path", "Hospital Road", "Temple Street", "University Road", 
    "IT Park Avenue", "Industrial Area Road", "Rajendra Nagar Road", "Patel Marg", 
    "Nehru Street", "Ambedkar Road", "Tagore Path", "Shastri Marg", "Link Road", 
    "Bypass Road", "Mall Road", "Kacheri Road", "Court Road", "Sadar Bazar Road", 
    "Jail Road", "Post Office Road", "Bus Stand Road", "Fort Road", "Palace Road", 
    "Ashok Marg", "VIP Road", "Airport Road", "Cantonment Road", "Chhawani Road"
]

FLOORS = ["Ground Floor", "1st Floor", "2nd Floor", "3rd Floor", "4th Floor"]

def get_dynamic_block():
    # Random block numbers jo har baar badlenge
    formats = [
        f"Sector {random.randint(1, 150)}",
        f"Block {random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ')}",
        f"Ward No. {random.randint(1, 100)}",
        f"Phase {random.randint(1, 5)}"
    ]
    return random.choice(formats)

def get_dynamic_village():
    # Real lagne wale villages jo hamesha naye banenge
    prefixes = ["Ram", "Gopal", "Madho", "Kishan", "Shanti", "Narayan", "Govind", "Mirza", "Kalyan", "Jagdish", "Bhavani", "Sita", "Hari", "Kamal", "Lakshman", "Mohan", "Prem", "Anand", "Shiv", "Fateh", "Sultan", "Nawab", "Vijay", "Bharat", "Indira"]
    suffixes = ["pur", "nagar", "garh", "gaon", "abad", "khera", "vihar", "kunj", "talab", "wadi"]
    return f"{random.choice(prefixes)}{random.choice(suffixes)}"

def get_random_address():
    # Select state (UP, MP, Bihar, Raj ko zyada priority)
    states = list(STATES_DATA.keys())
    weights = [STATES_DATA[s]["weight"] for s in states]
    
    selected_state = random.choices(states, weights=weights, k=1)[0]
    state_info = STATES_DATA[selected_state]
    
    # Generate Components
    district = random.choice(state_info["districts"])
    city = district 
    
    road = random.choice(ROAD_NAMES)
    village = get_dynamic_village()
    block = get_dynamic_block()
    floor = random.choice(FLOORS)
    
    # Generate 6-digit Pincode matching the state
    pin_prefix = random.choice(state_info["pincode_prefix"])
    pincode = f"{pin_prefix}{random.randint(100, 999)}"
    
    return (road, floor, village, block, city, district, selected_state, pincode)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    addr = get_random_address()
    road, floor, village, block, city, district, state, pincode = addr
    
    response_text = (
        f"Road Name: {road}\n"
        f"Floor: {floor}\n"
        f"Village: {village}\n"
        f"Block: {block}\n"
        f"City: {city}\n"
        f"District: {district}\n"
        f"State: {state}\n"
        f"Pincode: {pincode}"
    )
    
    await update.message.reply_text(response_text)

def main():
    flask_thread = Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()
    
    TOKEN = os.environ.get("BOT_TOKEN")
    if not TOKEN:
        logger.error("BOT_TOKEN environment variable missing!")
        return
    
    app = (
        ApplicationBuilder()
        .token(TOKEN)
        .connect_timeout(30.0)
        .read_timeout(30.0)
        .write_timeout(30.0)
        .pool_timeout(30.0)
        .build()
    )
    
    app.add_handler(CommandHandler("start", start_command))
    
    logger.info("Telegram Bot started polling...")
    app.run_polling(timeout=30)

if __name__ == "__main__":
    main()
