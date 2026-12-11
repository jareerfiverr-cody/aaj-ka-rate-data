"""Item catalog: what the app shows, how it is found in search, and how
store products are matched to it.

spi:   regex matched against the PBS SPI item description
store: words a store product title must contain (any one of them)
skip:  words that mean the store product is a different thing
"""

ITEMS = [
    # id, english, urdu, category, aliases, spi regex, store words, skip words
    ("atta", "Wheat Flour (Atta) 20 kg", "آٹا", "Grocery",
     ["atta", "aata", "flour", "wheat flour", "gandum"], r"wheat flour",
     ["atta"], ["maida", "corn", "besan", "rice", "barley", "multigrain", "oat", "jau", "bajra"]),
    ("rice-basmati", "Rice Basmati (Broken)", "باسمتی چاول", "Grocery",
     ["chawal", "rice", "basmati", "chawel"], r"rice basmati",
     ["basmati"], []),
    ("rice-irri", "Rice IRRI-6/9", "اری چاول", "Grocery",
     ["chawal", "rice", "irri", "sela"], r"rice irri", ["irri"], []),
    ("bread", "Bread (small)", "ڈبل روٹی", "Grocery",
     ["bread", "double roti", "dabal roti"], r"bread plain", ["bread"],
     ["crumbs", "rusk", "sticks"]),
    ("beef", "Beef with Bone", "گائے کا گوشت", "Meat",
     ["beef", "gosht", "gaye ka gosht", "bara gosht"], r"beef with bone",
     ["beef"], ["boneless", "mince", "keema", "qeema", "steak", "kabab", "burger", "nugget", "sausage", "salami", "paya", "liver"]),
    ("mutton", "Mutton", "بکرے کا گوشت", "Meat",
     ["mutton", "bakra", "chota gosht", "gosht"], r"^mutton", ["mutton"],
     ["mince", "keema", "qeema", "chops", "paya", "liver", "heart", "kidney", "brain", "head", "kapura", "boti"]),
    ("chicken", "Chicken Broiler (Live)", "مرغی", "Meat",
     ["chicken", "murghi", "murgh", "broiler"], r"chicken", ["chicken"],
     ["nugget", "sausage", "kabab", "breast", "boneless", "wings", "mince", "keema", "neck", "feet", "liver", "drumstick", "tikka", "noodle", "soup", "cube", "masala", "karahi", "spread"]),
    ("milk", "Milk Fresh", "دودھ", "Dairy",
     ["milk", "doodh", "dudh"], r"milk fresh", ["fresh milk"], ["powder"]),
    ("dahi", "Curd (Dahi)", "دہی", "Dairy",
     ["dahi", "yogurt", "curd", "yoghurt"], r"curd", ["yogurt", "dahi"], ["raita", "masala", "bara", "flavour", "flavored", "drink"]),
    ("nido", "Powdered Milk Nido 390g", "نیڈو دودھ", "Dairy",
     ["nido", "milk powder", "powdered milk"], r"powdered milk", ["nido"], []),
    ("eggs", "Eggs (Farm, dozen)", "انڈے", "Dairy",
     ["eggs", "egg", "anday", "anda", "ande"], r"eggs", ["egg"], ["noodle", "desi", "eggless", "mayo", "pasta", "plant"]),
    ("mustard-oil", "Mustard Oil", "سرسوں کا تیل", "Grocery",
     ["mustard oil", "sarson", "sarson ka tel"], r"mustard oil", ["mustard oil"], ["hair", "massage"]),
    ("cooking-oil", "Cooking Oil 5 Litre", "کوکنگ آئل", "Grocery",
     ["oil", "cooking oil", "tel", "dalda oil"], r"cooking oil", ["cooking oil"], []),
    ("ghee-2-5", "Vegetable Ghee 2.5 kg", "گھی 2.5 کلو", "Grocery",
     ["ghee", "banaspati", "dalda"], r"ghee.*2\.5", ["ghee"], ["desi"]),
    ("ghee-1", "Vegetable Ghee 1 kg", "گھی 1 کلو", "Grocery",
     ["ghee", "banaspati", "dalda"], r"ghee.*1 kg", ["ghee"], ["desi"]),
    ("bananas", "Bananas (dozen)", "کیلے", "Fruits",
     ["banana", "kela", "kele"], r"bananas", ["banana", "kela"], ["chips"]),
    ("daal-masoor", "Daal Masoor", "دال مسور", "Grocery",
     ["masoor", "daal", "dal", "lentil"], r"masoor", ["masoor"], []),
    ("daal-moong", "Daal Moong", "دال مونگ", "Grocery",
     ["moong", "mung", "daal", "dal"], r"moong", ["moong", "mung"], []),
    ("daal-mash", "Daal Mash", "دال ماش", "Grocery",
     ["mash", "maash", "urad", "daal", "dal"], r"pulse mash", ["mash"], ["potato"]),
    ("daal-chana", "Daal Chana (Gram)", "دال چنا", "Grocery",
     ["chana", "gram", "chana daal", "daal", "dal"], r"pulse gram", ["chana"], ["besan", "white"]),
    ("potatoes", "Potatoes", "آلو", "Vegetables",
     ["aloo", "alu", "potato", "potatoes"], r"potatoes", ["potato", "aloo"],
     ["sweet", "chips", "fries", "shakarkandi"]),
    ("onions", "Onions", "پیاز", "Vegetables",
     ["pyaz", "piaz", "onion", "onions"], r"onions", ["onion", "pyaz"], ["spring", "green", "powder"]),
    ("tomatoes", "Tomatoes", "ٹماٹر", "Vegetables",
     ["tamatar", "tamater", "tomato", "tomatoes"], r"tomatoes", ["tomato", "tamatar"],
     ["cherry", "ketchup", "paste", "puree", "sauce"]),
    ("sugar", "Sugar", "چینی", "Grocery",
     ["cheeni", "chini", "sugar", "shakar"], r"sugar", ["sugar"],
     ["free", "zero", "added", "chocolate", "blend", "brown", "icing", "cane", "muscovado", "khaand", "candy", "syrup", "tea", "biscuit", "cubes", "sachet"]),
    ("gur", "Gur (Jaggery)", "گڑ", "Grocery",
     ["gur", "gurh", "jaggery"], r"gur", ["gur", "jaggery"], []),
    ("salt", "Salt 800g", "نمک", "Grocery",
     ["namak", "salt"], r"salt", ["salt"], ["black", "salted", "stick", "chips", "pepper", "snack", "low sodium", "biscuit"]),
    ("chili-powder", "Red Chilli Powder 200g", "لال مرچ", "Grocery",
     ["mirch", "lal mirch", "chili", "chilli"], r"chilies powder", ["chilli powder", "chili powder"], []),
    ("garlic", "Garlic", "لہسن", "Vegetables",
     ["lehsan", "lahsan", "garlic", "lasan"], r"garlic", ["garlic", "lehsan"], ["paste", "powder", "bread"]),
    ("tea", "Tea Lipton Yellow Label 190g", "چائے کی پتی", "Grocery",
     ["chai", "patti", "tea", "lipton"], r"tea lipton", ["yellow label"], ["green", "ice"]),
    ("hotel-beef", "Cooked Beef (hotel plate)", "ہوٹل سالن", "Ready food",
     ["salan", "plate", "hotel"], r"cooked beef", [], []),
    ("hotel-daal", "Cooked Daal (hotel plate)", "ہوٹل دال", "Ready food",
     ["daal plate", "hotel", "plate"], r"cooked daal", [], []),
    ("tea-cup", "Tea (cup)", "چائے کا کپ", "Ready food",
     ["chai cup", "tea cup", "chai"], r"tea prepared", [], []),
    ("washing-soap", "Washing Soap (Sufi 250g)", "کپڑے دھونے کا صابن", "Household",
     ["sabun", "soap", "washing soap"], r"washing soap", [], []),
    ("bath-soap", "Bath Soap (Lifebuoy 115g)", "نہانے کا صابن", "Household",
     ["sabun", "soap", "lifebuoy"], r"toilet soap", ["lifebuoy"], []),
    ("firewood", "Firewood (40 kg)", "لکڑی", "Household",
     ["lakri", "lakdi", "firewood", "wood"], r"firewood", [], []),
    ("lpg", "LPG Cylinder 11.67 kg", "ایل پی جی سلنڈر", "Fuel",
     ["lpg", "gas cylinder", "cylinder", "gas"], r"lpg", [], []),
    ("petrol", "Petrol (Super)", "پٹرول", "Fuel",
     ["petrol", "patrol", "fuel"], r"petrol", [], []),
    ("diesel", "Diesel (HSD)", "ڈیزل", "Fuel",
     ["diesel", "dizal", "hsd"], r"diesel", [], []),
]

# Store product types / tags that count as groceries
STORE_FOOD_TYPES = {
    "fruits & vegetables", "fruits", "vegetables", "flour", "mutton", "beef",
    "chicken", "meat", "grocery", "groceries", "dairy", "rice", "pulses",
    "daal", "oil", "ghee", "spices", "tea", "sugar", "eggs", "bakery",
    "edible oil", "breakfast", "snacks & beverages",
}
STORE_FOOD_TAGS = {
    "fruits", "vegetables", "fruits & vegetables", "grocery", "dairy", "rice",
    "pulses", "daal", "cooking oil", "ghee", "spices", "tea", "sugar", "atta",
    "flour", "meat", "mutton", "beef", "chicken", "eggs", "bakery",
}

# Store category a product must be in to count for an item (stops
# "potato sticks" showing up under potatoes, or noodles under chicken)
STORE_CATS = {
    "potatoes": {"Vegetables"}, "onions": {"Vegetables"}, "tomatoes": {"Vegetables"},
    "garlic": {"Vegetables"}, "bananas": {"Fruits", "Vegetables"},
    "beef": {"Meat"}, "mutton": {"Meat"}, "chicken": {"Meat"},
}

# Cities a store product can be limited to, found in its title or tags
STORE_CITIES = ["Lahore", "Islamabad", "Rawalpindi", "Sialkot", "Faisalabad",
                "Multan", "Gujranwala", "Peshawar", "Karachi", "Sargodha", "Bahawalpur"]
