from flask import Flask, render_template, request, send_file
from io import BytesIO
from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak

LAST_PLAN = None
LAST_SELECTED = None
app = Flask(__name__)
AGE_GROUPS = ["1-3 Years", "4-8 Years", "9-13 Years", "14-18 Years", "19-25 Years"]
RULES = {
"1-3 Years": {"portion": "Small portion, 1/2 to 3/4 cup per meal", "spice": "Very low, no chilli", "texture": "Soft and mashed, small pieces", "focus": "Brain growth, iron, calcium and easy digestion"},
"4-8 Years": {"portion": "Medium portion, 1 cup per meal", "spice": "Low spice", "texture": "Soft to normal, bite-size pieces", "focus": "Energy for school, protein, fiber and immunity"},
"9-13 Years": {"portion": "1 to 1.5 cups per meal", "spice": "Medium spice", "texture": "Normal texture", "focus": "Height growth, bones, protein and fiber"},
"14-18 Years": {"portion": "1.5 to 2 cups per meal", "spice": "Medium spice", "texture": "Normal texture", "focus": "Muscle growth, iron, protein and stamina"},
"19-25 Years": {"portion": "2 cups per meal, protein in every meal", "spice": "Medium spice", "texture": "Normal texture", "focus": "High protein, fiber, fitness and weight balance"},
}
NORMAL_MENU = {
"1-3 Years": [("Idli + Curd","Dal Rice + Carrot","Banana","Vegetable Khichdi"),("Ragi Porridge","Rice + Spinach Dal","Soft Papaya","Soft Dosa + Sambar"),("Banana + Oats","Rice + Vegetable Dal","Curd","Curd Rice + Vegetables"),("Vegetable Upma","Rice + Moong Dal","Boiled Sweet Potato","Soft Chapati + Dal"),("Idli + Sambar","Rice + Pumpkin Dal","Milk","Vegetable Khichdi"),("Soft Ragi Dosa","Rice + Curd + Vegetables","Soft Guava","Dal Rice"),("Oats + Milk","Rice + Vegetable Dal","Banana + Curd","Soft Vegetable Khichdi")],
"4-8 Years": [("Idli + Sambar","Rice + Dal + Curd","Banana","Chapati + Paneer"),("Oats + Milk","Rice + Chana Curry","Guava","Dosa + Sambar"),("Vegetable Upma","Rice + Dal + Vegetables","Boiled Corn","Chapati + Dal"),("Pesarattu","Rice + Vegetables + Curd","Apple","Vegetable Khichdi"),("Ragi Dosa","Rice + Rajma","Banana + Peanut Powder","Chapati + Paneer"),("Poha","Rice + Sambar","Papaya","Idli + Dal"),("Dosa + Coconut Chutney","Rice + Paneer Curry","Seasonal Fruit","Chapati + Mixed Dal")],
"9-13 Years": [("Dosa + Sambar","Rice + Dal + Vegetables","Fruit + Curd","Chapati + Paneer"),("Oats + Milk","Rice + Rajma","Sprouts Chaat","Vegetable Dosa"),("Pesarattu + Curd","Rice + Dal + Vegetables","Banana + Nuts","Chapati + Dal"),("Idli + Sambar","Rice + Chana Curry","Sweet Potato","Paneer Rice"),("Vegetable Poha","Rice + Dal","Guava","Chapati + Vegetables"),("Ragi Dosa + Curd","Rice + Sambar","Boiled Corn","Vegetable Khichdi"),("Dosa + Chutney","Rice + Dal + Curd","Papaya","Chapati + Paneer")],
"14-18 Years": [("Pesarattu + Curd","Rice + Dal + Vegetables","Fruit + Nuts","Chapati + Paneer"),("Whole Wheat Bread + Peanut Butter","Rice + Rajma","Sprouts Salad","Dosa + Sambar"),("Oats + Milk + Nuts","Rice + Dal","Banana","Chapati + Vegetables"),("Idli + Sambar","Rice + Paneer Curry","Boiled Corn","Vegetable Khichdi"),("Vegetable Upma","Rice + Chana Curry","Guava + Curd","Chapati + Dal"),("Ragi Dosa","Rice + Dal + Vegetables","Sweet Potato","Paneer Pulao"),("Vegetable Dosa","Rice + Dal + Vegetables","Seasonal Fruit","Chapati + Mixed Dal")],
"19-25 Years": [("Oats + Milk + Nuts","Rice + Dal + Vegetables","Fruit","Chapati + Paneer"),("Pesarattu + Curd","Rice + Rajma + Curd","Sprouts Salad","Vegetable Dosa"),("Whole Wheat Toast + Peanut Butter","Rice + Dal","Guava","Chapati + Vegetables"),("Idli + Sambar","Rice + Chana Curry","Curd + Fruit","Paneer Pulao"),("Vegetable Poha","Rice + Dal","Roasted Chana","Chapati + Dal"),("Ragi Dosa","Rice + Dal + Vegetables","Sweet Potato","Vegetable Khichdi"),("Vegetable Dosa","Rice + Dal + Vegetables","Seasonal Fruit","Chapati + Mixed Dal")],
}
NORMAL_NONVEG = {
"1-3 Years": {(1,1):"Rice + Soft Egg Curry + Vegetables",(3,1):"Rice + Chicken Soup Rice + Vegetables",(6,1):"Rice + Egg + Vegetables"},
"4-8 Years": {(2,1):"Rice + Egg Curry + Vegetables",(4,3):"Chapati + Chicken Curry + Vegetables",(6,1):"Rice + Fish Curry + Vegetables"},
"9-13 Years": {(0,0):"Eggs + Dosa + Vegetables",(2,1):"Rice + Egg Curry + Vegetables",(4,1):"Rice + Fish Curry + Vegetables",(6,0):"Vegetable Omelette + Dosa"},
"14-18 Years": {(1,0):"Eggs + Whole Wheat Bread + Fruit",(2,1):"Rice + Chicken Curry + Vegetables",(3,1):"Rice + Fish Curry + Vegetables",(5,1):"Rice + Egg Curry + Vegetables",(6,0):"Vegetable Omelette + Dosa"},
"19-25 Years": {(2,0):"Eggs + Whole Wheat Toast + Fruit",(2,1):"Rice + Chicken Curry + Vegetables",(4,1):"Rice + Fish Curry + Vegetables",(5,1):"Rice + Egg Curry + Vegetables",(6,0):"Vegetable Omelette + Dosa"},
}
BUDGET_MENU = [("Idli + Sambar","Rice + Dal + Vegetables","Banana","Chapati + Dal"),("Ragi Porridge","Rice + Chana Curry","Guava","Vegetable Khichdi"),("Vegetable Upma","Rice + Sambar","Banana + Peanut Powder","Dosa + Sambar"),("Pesarattu","Rice + Rajma","Boiled Corn","Chapati + Vegetables"),("Poha","Rice + Moong Dal","Papaya","Idli + Dal"),("Ragi Dosa","Rice + Vegetable Dal","Sweet Potato","Dal Rice + Vegetables"),("Dosa + Chutney","Rice + Curd + Vegetables","Seasonal Fruit","Chapati + Mixed Dal")]
BUDGET_NONVEG = {(2,1):"Rice + Egg Curry + Vegetables",(4,3):"Chapati + Egg Curry + Vegetables",(6,1):"Rice + Chicken Curry + Vegetables"}
HIGH_PROTEIN_MENU = [("Pesarattu + Curd","Rice + Rajma + Curd","Sprouts Salad","Chapati + Paneer + Vegetables"),("Oats + Milk + Nuts","Rice + Chana Curry + Curd","Paneer Cubes + Fruit","Paneer Khichdi"),("Paneer Dosa","Paneer Rice + Dal","Roasted Chana","Chapati + Dal + Paneer"),("Sprouts Upma","Rice + Dal + Paneer","Curd + Fruit","Vegetable Dosa + Paneer"),("Idli + Sambar + Curd","Rice + Sambar + Curd","Sprouts Chaat","Chapati + Chana Curry"),("Ragi Dosa + Paneer","Paneer Pulao + Dal","Milk + Nuts + Fruit","Paneer Pulao + Vegetables"),("Whole Wheat Toast + Peanut Butter","Rice + Mixed Dal + Curd","Guava + Curd","Chapati + Rajma")]
HIGH_PROTEIN_NONVEG = {(0,0):"Eggs + Dosa + Vegetables",(0,1):"Rice + Chicken Curry + Vegetables",(0,2):"Boiled Eggs + Fruit",(1,1):"Rice + Egg Curry + Vegetables",(1,3):"Chapati + Chicken Curry + Vegetables",(2,0):"Vegetable Omelette + Toast",(2,1):"Rice + Fish Curry + Vegetables",(2,2):"Boiled Eggs + Fruit",(3,1):"Rice + Chicken Curry + Vegetables",(3,3):"Chapati + Egg Curry + Vegetables",(4,0):"Eggs + Whole Wheat Bread + Fruit",(4,1):"Rice + Fish Curry + Vegetables",(5,1):"Rice + Egg Curry + Vegetables",(5,2):"Boiled Eggs + Fruit",(5,3):"Chapati + Chicken Curry + Vegetables",(6,0):"Vegetable Omelette + Dosa",(6,1):"Rice + Chicken Curry + Vegetables"}
GYM_VEG_MENU = [("Pesarattu + Curd","Rice + Soya Curry + Curd + Vegetables","Sprouts Salad","Chapati + Paneer + Vegetables"),("Oats + Milk + Nuts","Rice + Rajma + Curd","Paneer Cubes + Fruit","Chapati + Soya Curry + Vegetables"),("Paneer Dosa","Paneer Rice + Dal + Vegetables","Roasted Chana","Chapati + Dal + Vegetables"),("Sprouts Upma","Rice + Dal + Paneer","Curd + Fruit","Vegetable Dosa + Paneer"),("Idli + Sambar + Curd","Rice + Soya Curry + Vegetables","Sprouts Chaat","Chapati + Chana Curry"),("Ragi Dosa + Paneer","Paneer Pulao + Dal","Milk + Nuts + Fruit","Chapati + Rajma"),("Whole Wheat Toast + Peanut Butter + Fruit","Rice + Mixed Dal + Curd","Sprouts Salad","Chapati + Soya Curry + Vegetables")]
GYM_NONVEG_MENU = [("Eggs + Dosa + Vegetables","Rice + Chicken Curry + Vegetables","Boiled Eggs + Fruit","Chapati + Paneer + Vegetables"),("Pesarattu + Curd","Rice + Fish Curry + Vegetables","Sprouts Salad","Chapati + Chicken Curry + Vegetables"),("Vegetable Omelette + Toast","Rice + Rajma + Curd","Milk + Nuts + Fruit","Chapati + Egg Curry + Vegetables"),("Idli + Sambar + Curd","Rice + Chicken Curry + Vegetables","Paneer Cubes + Fruit","Chapati + Dal + Paneer"),("Sprouts Upma","Rice + Fish Curry + Vegetables","Boiled Eggs + Fruit","Paneer Khichdi"),("Ragi Dosa + Paneer","Rice + Chana Curry + Curd","Sprouts Chaat","Chapati + Chicken Curry + Vegetables"),("Whole Wheat Toast + Peanut Butter + Fruit","Rice + Dal + Paneer","Guava + Curd","Chapati + Rajma")]
INFO = {
"egg": ("15 mins","Boil or cook eggs well. For curry, cook with onion and tomato.","High protein, brain and muscle growth","Too much egg daily may cause gas"),
"chicken": ("35 mins","Cook chicken fully with onion, tomato and mild spices.","Very high protein, strength and growth","Avoid excess oil and very spicy curry"),
"fish": ("25 mins","Cook fish gently in tomato curry till soft. Remove bones for kids.","Protein and omega-3 for brain","Check bones carefully"),
"paneer": ("20 mins","Cook paneer with vegetables and mild masala.","Protein and calcium for bones","Too much paneer may feel heavy"),
"soya": ("20 mins","Soak soya chunks in hot water, squeeze water and cook like curry.","Very high veg protein for muscle","Too much soya may cause gas"),
"sprouts": ("10 mins","Mix sprouts with vegetables and lemon. Steam lightly for kids.","Protein, fiber and vitamins","Raw sprouts may cause gas"),
"rajma": ("40 mins","Soak rajma overnight, pressure cook soft and make curry.","High fiber and plant protein","May cause gas, soak well"),
"chana": ("35 mins","Soak chana overnight and cook soft.","Protein, fiber and long energy","May cause gas"),
"pesarattu": ("20 mins","Soak moong, grind batter and make pesarattu on tawa.","High protein and fiber","May cause gas if eaten too much"),
"dal": ("25 mins","Pressure cook dal soft and add tempering.","Protein, fiber and easy digestion","Dal may cause gas if not cooked well"),
"sambar": ("25 mins","Cook dal and vegetables, add tamarind and boil well.","Protein, fiber and vitamins","Keep spice low for small kids"),
"khichdi": ("25 mins","Cook rice, dal and vegetables together till soft.","Light food, protein and fiber","Soft khichdi is best for small kids"),
"oats": ("10 mins","Boil milk or water, add oats and cook 3 to 5 minutes.","Fiber, energy and good digestion","Too much oats may cause bloating"),
"chapati": ("20 mins","Make soft chapatis and serve with curry.","Fiber and steady energy","Make chapati soft for kids"),
"curd": ("10 mins","Serve fresh curd with the meal.","Good for stomach and calcium","Avoid at night if cold/cough"),
"idli": ("20 mins","Steam idlis soft for 10 to 12 minutes.","Easy digestion and energy","Use fresh batter"),
"dosa": ("15 mins","Make dosa on hot tawa with little oil.","Energy and easy to eat","Avoid too much oil"),
"ragi": ("15 mins","Cook ragi without lumps, or make ragi dosa on tawa.","Calcium and iron for bones","Drink enough water"),
"upma": ("15 mins","Roast rava and cook with vegetables and hot water.","Energy and vegetables","Keep soft for small kids"),
"poha": ("12 mins","Wash poha and cook with onion and turmeric.","Light breakfast and iron","Do not soak poha long"),
"peanuts": ("5 mins","Serve small quantity. Powder it for small kids.","Protein and healthy fats","Whole peanuts not safe for very small kids"),
"bread": ("10 mins","Toast bread lightly and serve hot.","Energy and protein","Choose whole wheat bread"),
"corn": ("15 mins","Boil corn well, add little salt and lemon.","Fiber and energy","Chew well"),
"sweet potato": ("20 mins","Boil till soft, peel and cut into pieces.","Energy, fiber and vitamin A","Too much may cause gas"),
"banana": ("5 mins","Peel and cut into small soft pieces.","Energy and potassium","Avoid if cough is more"),
"apple": ("5 mins","Wash and cut into small pieces.","Fiber and vitamins","Cut small for small kids"),
"milk": ("5 mins","Boil milk and serve warm.","Calcium and protein","Avoid if milk allergy"),
"fruit": ("5 mins","Wash and cut into safe small pieces.","Vitamins, fiber and immunity","Cut small for small kids"),
"guava": ("5 mins","Wash and cut into small pieces.","Vitamin C and fiber","Remove hard seeds for small kids"),
"papaya": ("5 mins","Peel and cut soft papaya into pieces.","Good digestion and vitamins","Use ripe papaya"),
"rice": ("20 mins","Cook rice soft and serve hot with curry.","Energy for daily activity","Do not eat only rice, add dal or curry"),
"vegetables": ("15 mins","Cook vegetables soft with little oil and mild spices.","Fiber, vitamins and immunity","Wash vegetables well"),
"nuts": ("5 mins","Serve small quantity. Powder it for small kids.","Healthy fats and protein","Whole nuts not safe for very small kids"),
"peanut butter": ("5 mins","Spread peanut butter on toast.","Protein and healthy fats","Use small quantity"),
"chutney": ("10 mins","Grind coconut or tomato with mild spices.","Taste and healthy fats","Keep spice low for kids"),
"mango": ("5 mins","Wash, peel and cut ripe mango into pieces.","Vitamin A, C and energy","Too much mango may cause heat"),
"orange": ("5 mins","Peel orange and remove seeds.","Vitamin C and immunity","Avoid if acidity is more"),
}
COMP = {"rice":(4,1),"dal":(9,7),"sambar":(6,6),"curd":(4,0),"idli":(4,3),"dosa":(4,3),"chapati":(6,6),"paneer":(14,2),"soya":(16,4),"egg":(12,0),"chicken":(22,0),"fish":(20,0),"rajma":(11,9),"chana":(11,9),"sprouts":(9,7),"pesarattu":(10,7),"oats":(5,5),"milk":(8,0),"nuts":(3,2),"banana":(1,3),"ragi":(5,6),"upma":(5,4),"poha":(5,4),"bread":(7,6),"peanut butter":(4,2),"vegetables":(2,4),"carrot":(1,3),"spinach":(2,3),"pumpkin":(1,3),"apple":(1,4),"fruit":(2,4),"guava":(2,5),"papaya":(2,3),"corn":(5,5),"sweet potato":(4,6),"peanuts":(7,4),"chutney":(1,2),"khichdi":(8,7),"mango":(1,3),"orange":(1,3)}
CAL = {"rice":200,"dal":180,"sambar":150,"curd":90,"idli":150,"dosa":180,"chapati":220,"paneer":220,"soya":180,"egg":160,"chicken":280,"fish":240,"rajma":230,"chana":230,"sprouts":150,"pesarattu":220,"oats":220,"milk":150,"nuts":90,"banana":105,"ragi":180,"upma":220,"poha":220,"bread":160,"peanut butter":95,"vegetables":60,"carrot":40,"spinach":30,"pumpkin":40,"apple":95,"fruit":90,"guava":70,"papaya":60,"corn":130,"sweet potato":130,"peanuts":160,"chutney":60,"khichdi":280,"mango":100,"orange":65}
QTY = {
"rice":[("Rice (cooked)",1,"cup")],"dal":[("Dal (cooked)",0.5,"cup"),("Onion",0.5,""),("Tomato",1,""),("Ghee",1,"tsp")],
"sambar":[("Toor dal (cooked)",0.5,"cup"),("Vegetables",0.5,"cup"),("Tamarind",1,"small piece")],"curd":[("Curd",0.75,"cup")],
"idli":[("Idli",3,"pcs"),("Idli batter (idli pindi)",1,"cup")],"dosa":[("Dosa",2,"pcs"),("Dosa batter (dosa pindi)",1,"cup"),("Oil",1,"tsp")],
"chapati":[("Chapati",2,"pcs"),("Wheat flour",0.5,"cup")],"paneer":[("Paneer",75,"g"),("Tomato",1,""),("Capsicum",0.5,"cup")],
"soya":[("Soya chunks (dry)",30,"g"),("Onion",0.5,""),("Tomato",1,"")],"egg":[("Eggs",2,"pcs"),("Onion",0.5,""),("Tomato",1,""),("Oil",1,"tsp")],
"chicken":[("Chicken",150,"g"),("Onion",1,""),("Tomato",1,"")],"fish":[("Fish",150,"g"),("Tomato",1,""),("Onion",0.5,"")],
"rajma":[("Rajma (cooked)",0.75,"cup"),("Onion",0.5,""),("Tomato",1,"")],"chana":[("Chana (cooked)",0.75,"cup"),("Onion",0.5,""),("Tomato",1,"")],
"sprouts":[("Sprouts",1,"cup"),("Onion",0.5,""),("Tomato",0.5,""),("Lemon",0.5,"")],"pesarattu":[("Green moong",0.5,"cup"),("Ginger",1,"small piece")],
"oats":[("Oats",0.5,"cup"),("Water/Milk",1,"cup")],"milk":[("Milk",1,"cup")],"nuts":[("Nuts",1,"tbsp")],"banana":[("Banana",1,"medium")],
"ragi":[("Ragi flour",0.5,"cup"),("Milk/Water",0.5,"cup")],"upma":[("Rava",0.5,"cup"),("Vegetables",0.5,"cup"),("Oil",1,"tsp")],
"poha":[("Poha",1,"cup"),("Onion",0.5,""),("Peanuts",1,"tbsp"),("Lemon",0.5,"")],"bread":[("Whole wheat bread",2,"slices")],
"peanut butter":[("Peanut butter",1,"tbsp")],"vegetables":[("Vegetables",0.5,"cup")],"carrot":[("Carrot",0.5,"cup")],
"spinach":[("Spinach",0.5,"cup")],"pumpkin":[("Pumpkin",0.5,"cup")],"apple":[("Apple",1,"medium")],"fruit":[("Seasonal fruit",1,"cup")],
"guava":[("Guava",1,"medium")],"papaya":[("Papaya",1,"cup")],"corn":[("Sweet corn",1,"cup"),("Lemon",0.5,"")],
"sweet potato":[("Sweet potato",1,"medium")],"peanuts":[("Peanut powder / roasted peanuts",2,"tbsp")],
"chutney":[("Coconut/Tomato chutney",0.25,"cup")],"khichdi":[("Rice (cooked)",0.5,"cup"),("Moong dal (cooked)",0.25,"cup"),("Vegetables",0.5,"cup"),("Ghee",1,"tsp")],
"mango":[("Mango",1,"medium")],"orange":[("Orange",1,"medium")],
}
AGE_FACTOR = {"1-3 Years":0.5,"4-8 Years":0.7,"9-13 Years":1.0,"14-18 Years":1.3,"19-25 Years":1.5}
PROTEIN_TARGET = {"1-3 Years":13,"4-8 Years":20,"9-13 Years":35,"14-18 Years":50,"19-25 Years":50}
FIBER_TARGET = {"1-3 Years":14,"4-8 Years":18,"9-13 Years":24,"14-18 Years":28,"19-25 Years":30}
MODERN_KIDS_TARGET = {"1-3 Years":16,"4-8 Years":26,"9-13 Years":45}
DAYS = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
MEALS = ["Breakfast","Lunch","Evening Snack","Dinner"]
def format_qty(value):
    value = round(value * 4) / 4
    whole = int(value)
    part = {0:"",0.25:"1/4",0.5:"1/2",0.75:"3/4"}[round(value - whole, 2)]
    if whole and part: return str(whole) + " " + part
    return str(whole) if whole else part

def ingredients_with_qty(key, factor, name=""):
    if key == "egg" and ("boiled" in name or "mashed" in name): items = [("Eggs",2,"pcs")]
    elif key == "chana" and "roasted" in name: items = [("Roasted chana",0.5,"cup")]
    elif key == "paneer" and ("cubes" in name or name.strip() == "soft paneer"): items = [("Paneer",75,"g")]
    else: items = QTY.get(key, [])
    parts = []
    for item_name, qty, unit in items:
        if unit == "g": parts.append(item_name + " " + str(int(round(qty * factor / 10) * 10)) + unit)
        elif unit in ("pcs", "slices"): parts.append(item_name + " " + str(max(1, round(qty * factor))) + " " + unit)
        else: parts.append(item_name + " " + format_qty(qty * factor) + (" " + unit if unit else ""))
    return ", ".join(parts)

def make_soft(name):
    changes = {"Whole Wheat Toast + Peanut Butter":"Soft Banana Oats","Eggs + Whole Wheat Bread + Fruit":"Mashed Egg + Soft Fruit","Vegetable Omelette + Toast":"Soft Egg + Soft Vegetables","Vegetable Omelette + Dosa":"Soft Egg + Soft Dosa","Oats + Milk + Nuts":"Oats + Milk","Milk + Nuts + Fruit":"Milk + Soft Fruit","Milk + Nuts":"Milk","Fruit + Nuts":"Soft Fruit + Curd","Banana + Nuts":"Banana + Curd","Paneer Cubes + Fruit":"Soft Paneer + Soft Fruit","Curd + Fruit":"Curd + Soft Fruit","Sprouts Salad":"Soft Moong Dal","Sprouts Chaat":"Soft Moong Dal","Sprouts Upma":"Soft Moong Dal Upma","Roasted Chana":"Soft Chana Mash","Chana Curry":"Soft Chana Mash","Paneer Cubes":"Soft Paneer","Boiled Eggs":"Mashed Egg","Chicken Curry":"Chicken Soup Rice","Fish Curry":"Soft Fish Rice","Egg Curry":"Soft Egg Curry","Boiled Corn":"Soft Corn Mash","Rajma":"Soft Rajma Mash","Seasonal Fruit":"Soft Seasonal Fruit","Pesarattu":"Soft Pesarattu","Poha":"Soft Poha","Guava":"Soft Guava","Ragi Dosa":"Soft Ragi Dosa","Nuts":"Milk"}
    for old, new in changes.items(): name = name.replace(old, new)
    return name
def find_items(name):
    n = name.lower()
    checks = [("chicken","chicken"),("fish","fish"),("omelette","egg"),("egg","egg"),("paneer","paneer"),("soya","soya"),("pesarattu","pesarattu"),("sprouts","sprouts"),("rajma","rajma"),("chana","chana"),("khichdi","khichdi"),("idli","idli"),("ragi","ragi"),("dosa","dosa"),("chapati","chapati"),("oats","oats"),("upma","upma"),("poha","poha"),("bread","bread"),("toast","bread"),("peanut butter","peanut butter"),("peanut","peanuts"),("sambar","sambar"),("dal","dal"),("rice","rice"),("pulao","rice"),("curd","curd"),("milk","milk"),("nuts","nuts"),("banana","banana"),("apple","apple"),("mango","mango"),("orange","orange"),("guava","guava"),("papaya","papaya"),("corn","corn"),("sweet potato","sweet potato"),("carrot","carrot"),("spinach","spinach"),("pumpkin","pumpkin"),("vegetable","vegetables"),("fruit","fruit"),("chutney","chutney")]
    items = []
    for word, key in checks:
        if word not in n or key in items: continue
        if key == "dosa" and ("pesarattu" in n or "ragi" in n): continue
        if key == "rice" and "khichdi" in n: continue
        if key == "vegetables" and ("khichdi" in n or "upma" in n or "sambar" in n): continue
        if key == "peanuts" and "peanut butter" in n: continue
        items.append(key)
    return items or ["dal"]

def base_protein(name):
    return sum(COMP[k][0] for k in find_items(name))

def make_food(name, factor):
    items = find_items(name)
    protein = sum(COMP[k][0] for k in items)
    fiber = sum(COMP[k][1] for k in items)
    calories = sum(CAL.get(k, 100) for k in items)
    ingredients = ", ".join(ingredients_with_qty(k, factor, name.lower()) for k in items)
    main = items[0]
    time, preparation, benefits, side = INFO.get(main, INFO["dal"])
    preparations = []
    for k in items[:2]:
        text = INFO.get(k, INFO["dal"])[1]
        if text not in preparations: preparations.append(text)
    return {"name": name, "calories": round(calories * factor), "protein": round(protein * factor), "fiber": round(fiber * factor), "time": time, "ingredients": ingredients, "preparation": " ".join(preparations), "benefits": benefits, "side_effects": side}

def make_shopping_list(plan, factor):
    totals = {}
    for day in plan:
        for meal in day["meals"]:
            name = meal["food"]["name"].lower()
            for key in find_items(name):
                if key == "egg" and ("boiled" in name or "mashed" in name): items = [("Eggs", 2, "pcs")]
                elif key == "chana" and "roasted" in name: items = [("Roasted chana", 0.5, "cup")]
                elif key == "paneer" and ("cubes" in name or name.strip() == "soft paneer"): items = [("Paneer", 75, "g")]
                else: items = QTY.get(key, [])
                for item_name, qty, unit in items:
                    totals[(item_name, unit)] = totals.get((item_name, unit), 0) + qty * factor
    shopping = []
    for (item_name, unit), qty in sorted(totals.items()):
        if unit == "g": text = str(int(round(qty / 10) * 10)) + "g"
        elif unit in ("pcs", "slices"): text = str(max(1, round(qty))) + " " + unit
        else: text = format_qty(qty) + (" " + unit if unit else "")
        shopping.append({"name": item_name, "qty": text})
    return shopping

def age_group_for(age):
    if age <= 3: return "1-3 Years"
    if age <= 8: return "4-8 Years"
    if age <= 13: return "9-13 Years"
    if age <= 18: return "14-18 Years"
    return "19-25 Years"

def season_fruit():
    m = date.today().month
    if m in (3,4,5,6): return "Summer", "Mango"
    if m in (7,8,9): return "Monsoon", "Guava"
    return "Winter", "Orange"

def normal_weight(age, gender):
    if age <= 3: return 12
    if age <= 8: return 22
    if age <= 13: return 40
    if age <= 18: return 55 if gender == "Male" else 50
    if age <= 60: return 65 if gender == "Male" else 58
    return 62 if gender == "Male" else 55

def calorie_target(age, gender, activity):
    if age <= 3: base = 1100
    elif age <= 8: base = 1600
    elif age <= 13: base = 2000 if gender == "Male" else 1900
    elif age <= 18: base = 2600 if gender == "Male" else 2200
    elif age <= 40: base = 2500 if gender == "Male" else 2100
    elif age <= 60: base = 2300 if gender == "Male" else 2000
    else: base = 2100 if gender == "Male" else 1850
    if activity == "Gym / Muscle Build": base += 300
    if activity == "Active / Weight Loss": base -= 300
    return base

@app.route("/")
def home():
    return render_template("index.html", age_groups=AGE_GROUPS, plan=None, selected=None)

@app.route("/plan", methods=["POST"])
def plan_page():
    age = min(max(int(request.form.get("age") or 10), 1), 75)
    gender = request.form.get("gender", "Male")
    age_group = age_group_for(age)
    food_type = request.form.get("food_type", "Veg")
    preference = request.form.get("preference", "Normal Healthy")
    activity = request.form.get("activity", "Normal / Active")
    plan_type = request.form.get("plan_type", "Week Plan")
    day_name = request.form.get("day_name", "Monday")
    weight_text = request.form.get("weight", "")
    weight = float(weight_text) if weight_text else None
    season, fruit = season_fruit()
    factor = AGE_FACTOR[age_group]
    if age > 60: factor = 1.2
    protein_target = PROTEIN_TARGET[age_group]
    if age > 25: protein_target = 60 if gender == "Male" else 50
    is_gym = preference == "Modern / High Protein" and age >= 14 and activity == "Gym / Muscle Build"
    use_weight = weight if weight else normal_weight(age, gender)
    if preference == "Modern / High Protein":
        if age_group in MODERN_KIDS_TARGET: protein_target = MODERN_KIDS_TARGET[age_group]
        elif activity == "Gym / Muscle Build": protein_target = round(use_weight * 1.7)
        else: protein_target = round(use_weight * 1.2)
    elif weight and age >= 14:
        protein_target = round(use_weight * (1.2 if activity == "Gym / Muscle Build" else 0.9))
    week_names = []
    for day_no in range(7):
        day_names = []
        for meal_no in range(4):
            if is_gym:
                food_name = (GYM_NONVEG_MENU if food_type == "Non-Veg" else GYM_VEG_MENU)[day_no][meal_no]
            elif preference == "Budget Friendly":
                food_name = BUDGET_NONVEG.get((day_no, meal_no), BUDGET_MENU[day_no][meal_no]) if food_type == "Non-Veg" else BUDGET_MENU[day_no][meal_no]
            elif preference == "Modern / High Protein":
                food_name = HIGH_PROTEIN_NONVEG.get((day_no, meal_no), HIGH_PROTEIN_MENU[day_no][meal_no]) if food_type == "Non-Veg" else HIGH_PROTEIN_MENU[day_no][meal_no]
            else:
                food_name = NORMAL_NONVEG[age_group].get((day_no, meal_no), NORMAL_MENU[age_group][day_no][meal_no]) if food_type == "Non-Veg" else NORMAL_MENU[age_group][day_no][meal_no]
            if age <= 3: food_name = make_soft(food_name)
            food_name = food_name.replace("Soft Seasonal Fruit", "Soft " + fruit).replace("Seasonal Fruit", fruit)
            day_names.append(food_name)
        week_names.append(day_names)
    if preference == "Modern / High Protein":
        avg_base = sum(base_protein(n) for day in week_names for n in day) / 7
        factor = min(max(protein_target / avg_base, 0.35), 2.2)
    elif weight:
        factor = factor * min(max(weight / normal_weight(age, gender), 0.75), 1.5)
    selected = {"age": age, "gender": gender, "age_group": age_group, "food_type": food_type, "preference": preference, "activity": activity, "weight": weight, "plan_type": plan_type, "day_name": day_name, "season": season, "season_fruit": fruit, "protein_target": protein_target, "fiber_target": FIBER_TARGET[age_group], "calories_target": calorie_target(age, gender, activity), "rule": RULES[age_group]}
    plan = []
    for day_no, dname in enumerate(DAYS):
        meals = [{"meal": MEALS[i], "food": make_food(week_names[day_no][i], factor)} for i in range(4)]
        plan.append({"day": dname, "meals": meals, "calories": sum(m["food"]["calories"] for m in meals), "protein": sum(m["food"]["protein"] for m in meals), "fiber": sum(m["food"]["fiber"] for m in meals)})
    if plan_type == "Day Plan":
        plan = [d for d in plan if d["day"] == day_name]
    selected["avg_calories"] = round(sum(d["calories"] for d in plan) / len(plan))
    selected["avg_protein"] = round(sum(d["protein"] for d in plan) / len(plan))
    selected["avg_fiber"] = round(sum(d["fiber"] for d in plan) / len(plan))
    selected["protein_gap"] = max(0, protein_target - selected["avg_protein"])
    selected["fiber_gap"] = max(0, selected["fiber_target"] - selected["avg_fiber"])
    selected["shopping"] = make_shopping_list(plan, factor)
    global LAST_PLAN, LAST_SELECTED
    LAST_PLAN, LAST_SELECTED = plan, selected
    return render_template("plan.html", age_groups=AGE_GROUPS, plan=plan, selected=selected)
@app.route("/download-pdf")
def download_pdf():
    if not LAST_PLAN: return "First plan generate cheyyandi", 400
    day = request.args.get("day", "All Days")
    plan_data = LAST_PLAN if day == "All Days" else [d for d in LAST_PLAN if d["day"] == day]
    if not plan_data: return "Day kanipinchaledhu", 400
    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=landscape(A4), leftMargin=10*mm, rightMargin=10*mm, topMargin=12*mm, bottomMargin=12*mm)
    title_style = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=16, leading=20, spaceAfter=4, textColor=colors.HexColor("#17406b"))
    head_style = ParagraphStyle("head", fontName="Helvetica-Bold", fontSize=10, textColor=colors.white, alignment=1)
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=9, leading=12)
    story = [Paragraph("Weekly Food Plan" if day == "All Days" else day + " Food Plan", title_style), Paragraph(f"Age {LAST_SELECTED['age']} | {LAST_SELECTED['gender']} | {LAST_SELECTED['food_type']} | {LAST_SELECTED['preference']} | {LAST_SELECTED['season']} - {LAST_SELECTED['season_fruit']}", cell), Spacer(1, 6*mm)]
    rows = [[Paragraph(h, head_style) for h in ["Day","Breakfast","Lunch","Snack","Dinner","Calories","Protein","Fiber"]]]
    for d in plan_data:
        row = [Paragraph("<b>" + d["day"] + "</b>", cell)]
        for m in d["meals"]:
            f = m["food"]
            row.append(Paragraph(f"<b>{f['name']}</b><br/>Calories: {f['calories']} kcal<br/>Protein: {f['protein']}g<br/>Fiber: {f['fiber']}g<br/>Time: {f['time']}", cell))
        row += [Paragraph(f"<b>{d['calories']} kcal</b>", cell), Paragraph(f"<b>{d['protein']}g</b>", cell), Paragraph(f"<b>{d['fiber']}g</b>", cell)]
        rows.append(row)
    table = Table(rows, colWidths=[24*mm,44*mm,44*mm,38*mm,44*mm,24*mm,22*mm,22*mm], repeatRows=1)
    table.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#17406b")), ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#dddddd")), ("VALIGN", (0,0), (-1,-1), "TOP"), ("TOPPADDING", (0,0), (-1,-1), 6), ("BOTTOMPADDING", (0,0), (-1,-1), 6)]))
    story.append(table)
    story.append(PageBreak())
    story.append(Paragraph("Food Details - Preparation & Benefits", title_style))
    story.append(Spacer(1, 4*mm))
    detail_rows = [[Paragraph(h, head_style) for h in ["Day","Meal","Food","Preparation","Benefits"]]]
    seen = set()
    for d in plan_data:
        for m in d["meals"]:
            f = m["food"]
            if f["name"] in seen: continue
            seen.add(f["name"])
            detail_rows.append([Paragraph(d["day"], cell), Paragraph(m["meal"], cell), Paragraph("<b>" + f["name"] + "</b>", cell), Paragraph(f["preparation"], cell), Paragraph(f["benefits"], cell)])
    detail_table = Table(detail_rows, colWidths=[24*mm,28*mm,55*mm,85*mm,85*mm], repeatRows=1)
    detail_table.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#17406b")), ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#dddddd")), ("VALIGN", (0,0), (-1,-1), "TOP"), ("TOPPADDING", (0,0), (-1,-1), 6), ("BOTTOMPADDING", (0,0), (-1,-1), 6)]))
    story.append(detail_table)
    if LAST_SELECTED.get("shopping"):
        story.append(Spacer(1, 8*mm)); story.append(Paragraph("Shopping List", title_style))
        shop_rows = [[Paragraph("<b>Item</b>", head_style), Paragraph("<b>Quantity</b>", head_style)]]
        for item in LAST_SELECTED["shopping"]: shop_rows.append([Paragraph(item["name"], cell), Paragraph(item["qty"], cell)])
        shop_table = Table(shop_rows, colWidths=[90*mm, 50*mm], repeatRows=1)
        shop_table.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#17406b")), ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#dddddd")), ("TOPPADDING", (0,0), (-1,-1), 5), ("BOTTOMPADDING", (0,0), (-1,-1), 5)]))
        story.append(shop_table)
    doc.build(story); output.seek(0)
    name = "weekly_food_plan.pdf" if day == "All Days" else day.lower() + "_food_plan.pdf"
    return send_file(output, as_attachment=True, download_name=name, mimetype="application/pdf")

@app.route("/download")
def download_excel():
    if not LAST_PLAN: return "First plan generate cheyyandi", 400
    day = request.args.get("day", "All Days")
    plan_to_download = LAST_PLAN if day == "All Days" else [d for d in LAST_PLAN if d["day"] == day]
    if not plan_to_download: return "Day kanipinchaledhu", 400
    title = "Weekly Food Plan" if day == "All Days" else day + " Food Plan"
    file_name = "weekly_food_plan.xlsx" if day == "All Days" else day.lower() + "_food_plan.xlsx"
    wb = Workbook(); blue = PatternFill("solid", fgColor="2563EB"); light = PatternFill("solid", fgColor="DBEAFE")
    white_bold = Font(bold=True, color="FFFFFF"); bold = Font(bold=True)
    thin = Border(*[Side(style="thin", color="BDBDBD")] * 4); wrap = Alignment(wrap_text=True, vertical="center")
    ws = wb.active; ws.title = "Food Plan"; ws.merge_cells("A1:H1"); ws["A1"] = title; ws["A1"].font = Font(bold=True, size=16, color="2563EB")
    ws["A2"] = f"Age {LAST_SELECTED['age']} | {LAST_SELECTED['gender']} | {LAST_SELECTED['food_type']} | {LAST_SELECTED['preference']}"
    headers = ["Day","Breakfast","Lunch","Evening Snack","Dinner","Calories (kcal)","Protein (g)","Fiber (g)"]
    for col, h in enumerate(headers, 1):
        c = ws.cell(row=4, column=col, value=h); c.font, c.fill, c.alignment, c.border = white_bold, blue, wrap, thin
    for r, day_data in enumerate(plan_to_download, 5):
        values = [day_data["day"]] + [m["food"]["name"] for m in day_data["meals"]] + [day_data["calories"], day_data["protein"], day_data["fiber"]]
        for col, v in enumerate(values, 1):
            c = ws.cell(row=r, column=col, value=v); c.alignment, c.border = wrap, thin
            if col == 1: c.font, c.fill = bold, light
        ws.row_dimensions[r].height = 45
    for col, w in zip("ABCDEFGH", [14,28,28,24,28,14,12,12]): ws.column_dimensions[col].width = w
    ws2 = wb.create_sheet("Food Details")
    headers2 = ["Day","Meal","Food","Calories (kcal)","Protein (g)","Fiber (g)","Time","Ingredients","Preparation","Benefits","Side Effects"]
    for col, h in enumerate(headers2, 1):
        c = ws2.cell(row=1, column=col, value=h); c.font, c.fill, c.alignment, c.border = white_bold, blue, wrap, thin
    r = 2
    for day_data in plan_to_download:
        for m in day_data["meals"]:
            f = m["food"]; values = [day_data["day"], m["meal"], f["name"], f["calories"], f["protein"], f["fiber"], f["time"], f["ingredients"], f["preparation"], f["benefits"], f["side_effects"]]
            for col, v in enumerate(values, 1):
                c = ws2.cell(row=r, column=col, value=v); c.alignment, c.border = wrap, thin
            ws2.row_dimensions[r].height = 60; r += 1
    for col, w in zip("ABCDEFGHIJK", [13,15,30,13,11,11,10,45,50,35,35]): ws2.column_dimensions[col].width = w
    ws2.freeze_panes = "A2"
    if LAST_SELECTED.get("shopping"):
        ws3 = wb.create_sheet("Shopping List")
        for col, h in enumerate(["Item","Quantity"], 1):
            c = ws3.cell(row=1, column=col, value=h); c.font, c.fill, c.alignment, c.border = white_bold, blue, wrap, thin
        for r, item in enumerate(LAST_SELECTED["shopping"], 2):
            ws3.cell(row=r, column=1, value=item["name"]).border = thin
            ws3.cell(row=r, column=2, value=item["qty"]).border = thin
        ws3.column_dimensions["A"].width = 45; ws3.column_dimensions["B"].width = 20
    output = BytesIO(); wb.save(output); output.seek(0)
    return send_file(output, as_attachment=True, download_name=file_name, mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

if __name__ == "__main__":
    app.run(debug=True)