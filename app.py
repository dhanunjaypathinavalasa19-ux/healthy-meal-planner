from flask import Flask, render_template, request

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
"1-3 Years": [("Idli + Curd","Dal Rice + Carrot","Banana","Vegetable Khichdi"),("Ragi Porridge","Rice + Spinach Dal","Soft Papaya","Soft Dosa + Sambar"),("Banana + Oats","Rice + Vegetable Dal","Curd","Curd Rice + Vegetables"),("Vegetable Upma","Rice + Moong Dal","Boiled Sweet Potato","Soft Chapati + Dal"),("Idli + Sambar","Rice + Pumpkin Dal","Milk","Vegetable Khichdi"),("Ragi Dosa","Rice + Curd + Vegetables","Soft Guava","Dal Rice"),("Oats + Milk","Rice + Vegetable Dal","Banana + Curd","Soft Vegetable Khichdi")],
"4-8 Years": [("Idli + Sambar","Rice + Dal + Curd","Banana","Chapati + Paneer"),("Oats + Milk","Rice + Chana Curry","Guava","Dosa + Sambar"),("Vegetable Upma","Rice + Dal + Vegetables","Boiled Corn","Chapati + Dal"),("Pesarattu","Rice + Vegetables + Curd","Apple","Vegetable Khichdi"),("Ragi Dosa","Rice + Rajma","Roasted Peanuts","Chapati + Paneer"),("Poha","Rice + Sambar","Papaya","Idli + Dal"),("Dosa + Coconut Chutney","Rice + Paneer Curry","Seasonal Fruit","Chapati + Mixed Dal")],
"9-13 Years": [("Dosa + Sambar","Rice + Dal + Vegetables","Fruit + Curd","Chapati + Paneer"),("Oats + Milk","Rice + Rajma","Sprouts Chaat","Vegetable Dosa"),("Pesarattu + Curd","Rice + Dal + Vegetables","Banana + Nuts","Chapati + Dal"),("Idli + Sambar","Rice + Chana Curry","Sweet Potato","Paneer Rice"),("Vegetable Poha","Rice + Dal","Guava","Chapati + Vegetables"),("Ragi Dosa + Curd","Rice + Sambar","Boiled Corn","Vegetable Khichdi"),("Dosa + Chutney","Rice + Dal + Curd","Papaya","Chapati + Paneer")],
"14-18 Years": [("Pesarattu + Curd","Rice + Dal + Vegetables","Fruit + Nuts","Chapati + Paneer"),("Whole Wheat Bread + Peanut Butter","Rice + Rajma","Sprouts Salad","Dosa + Sambar"),("Oats + Milk + Nuts","Rice + Dal","Banana","Chapati + Vegetables"),("Idli + Sambar","Rice + Paneer Curry","Boiled Corn","Vegetable Khichdi"),("Vegetable Upma","Rice + Chana Curry","Guava + Curd","Chapati + Dal"),("Ragi Dosa","Rice + Dal + Vegetables","Sweet Potato","Paneer Pulao"),("Vegetable Dosa","Rice + Dal + Vegetables","Seasonal Fruit","Chapati + Mixed Dal")],
"19-25 Years": [("Oats + Milk + Nuts","Rice + Dal + Vegetables","Fruit","Chapati + Paneer"),("Pesarattu + Curd","Rice + Rajma + Curd","Sprouts Salad","Vegetable Dosa"),("Whole Wheat Toast + Peanut Butter","Rice + Dal","Guava","Chapati + Vegetables"),("Idli + Sambar","Rice + Chana Curry","Curd + Fruit","Paneer Pulao"),("Vegetable Poha","Rice + Dal","Roasted Chana","Chapati + Dal"),("Ragi Dosa","Rice + Dal + Vegetables","Sweet Potato","Vegetable Khichdi"),("Vegetable Dosa","Rice + Dal + Vegetables","Seasonal Fruit","Chapati + Mixed Dal")],
}

NORMAL_NONVEG = {
"1-3 Years": {(1,1):"Rice + Soft Egg Curry",(3,1):"Rice + Chicken Soup Rice",(6,1):"Rice + Egg"},
"4-8 Years": {(2,1):"Rice + Egg Curry",(4,3):"Chapati + Chicken Curry",(6,1):"Rice + Fish Curry"},
"9-13 Years": {(0,0):"Eggs + Dosa",(2,1):"Rice + Egg Curry",(4,1):"Rice + Fish Curry",(6,0):"Vegetable Omelette + Dosa"},
"14-18 Years": {(1,0):"Eggs + Whole Wheat Bread",(2,1):"Rice + Chicken Curry",(3,1):"Rice + Fish Curry",(5,1):"Rice + Egg Curry",(6,0):"Vegetable Omelette + Dosa"},
"19-25 Years": {(2,0):"Eggs + Whole Wheat Toast",(2,1):"Rice + Chicken Curry",(4,1):"Rice + Fish Curry",(5,1):"Rice + Egg Curry",(6,0):"Vegetable Omelette + Dosa"},
}

BUDGET_MENU = [
("Idli + Sambar","Rice + Dal + Vegetables","Banana","Chapati + Dal"),
("Ragi Porridge","Rice + Chana Curry","Guava","Vegetable Khichdi"),
("Vegetable Upma","Rice + Sambar","Roasted Peanuts","Dosa + Sambar"),
("Pesarattu","Rice + Rajma","Boiled Corn","Chapati + Vegetables"),
("Poha","Rice + Moong Dal","Papaya","Idli + Dal"),
("Ragi Dosa","Rice + Vegetable Dal","Sweet Potato","Dal Rice + Vegetables"),
("Dosa + Chutney","Rice + Curd + Vegetables","Seasonal Fruit","Chapati + Mixed Dal"),
]
BUDGET_NONVEG = {(2,1):"Rice + Egg Curry",(4,3):"Chapati + Egg Curry",(6,1):"Rice + Chicken Curry"}

HIGH_PROTEIN_MENU = [
("Pesarattu + Curd","Rice + Rajma + Curd","Sprouts Salad","Chapati + Paneer"),
("Oats + Milk + Nuts","Rice + Chana Curry + Curd","Paneer Cubes","Paneer Khichdi"),
("Paneer Dosa","Paneer Rice + Dal","Roasted Chana","Chapati + Dal + Paneer"),
("Sprouts Upma","Rice + Dal + Paneer","Curd + Fruit","Vegetable Dosa + Paneer"),
("Idli + Sambar + Curd","Rice + Sambar + Curd","Sprouts Chaat","Chapati + Chana Curry"),
("Ragi Dosa + Paneer","Paneer Pulao + Dal","Milk + Nuts","Paneer Pulao"),
("Whole Wheat Toast + Peanut Butter","Rice + Mixed Dal + Curd","Guava + Curd","Chapati + Rajma"),
]
HIGH_PROTEIN_NONVEG = {
(0,0):"Eggs + Dosa",(0,1):"Rice + Chicken Curry",(0,2):"Boiled Eggs",
(1,1):"Rice + Egg Curry",(1,3):"Chapati + Chicken Curry",
(2,0):"Vegetable Omelette + Toast",(2,1):"Rice + Fish Curry",(2,2):"Boiled Eggs",
(3,1):"Rice + Chicken Curry",(3,3):"Chapati + Egg Curry",
(4,0):"Eggs + Whole Wheat Bread",(4,1):"Rice + Fish Curry",
(5,1):"Rice + Egg Curry",(5,2):"Boiled Eggs",(5,3):"Chapati + Chicken Curry",
(6,0):"Vegetable Omelette + Dosa",(6,1):"Rice + Chicken Curry",
}

INFO = {
"egg": (14,1,"15 mins","Eggs, onion, tomato, turmeric, salt, oil","Boil or cook eggs well with onion and tomato. Serve hot.","High protein, brain and muscle growth","Too much egg daily may cause gas"),
"omelette": (14,1,"15 mins","Eggs, vegetables, onion, salt, oil","Beat eggs with vegetables and cook well on both sides.","High protein and vitamins","Use less oil"),
"chicken": (26,2,"35 mins","Chicken, onion, tomato, ginger, garlic, turmeric","Cook chicken fully with onion, tomato and mild spices.","Very high protein, strength and growth","Avoid excess oil and very spicy curry"),
"fish": (24,1,"25 mins","Fish, turmeric, tomato, onion, curry leaves, rice","Cook fish gently in tomato curry till soft. Remove bones for kids.","Protein and omega-3 for brain","Check bones carefully"),
"paneer": (18,3,"20 mins","Paneer, tomato, capsicum, turmeric, chapati/rice","Cook paneer with vegetables and mild masala.","Protein and calcium for bones","Too much paneer may feel heavy"),
"sprouts": (11,7,"10 mins","Sprouted moong/chana, onion, tomato, lemon","Mix sprouts with vegetables and lemon. Steam lightly for kids.","Protein, fiber and vitamins","Raw sprouts may cause gas"),
"rajma": (14,9,"40 mins","Rice, rajma, onion, tomato, ginger","Soak rajma overnight, pressure cook soft and make curry.","High fiber and plant protein","May cause gas, soak well"),
"chana": (13,10,"35 mins","Chana, onion, tomato, turmeric","Soak chana overnight and cook soft. Roasted chana can be eaten as snack.","Protein, fiber and long energy","May cause gas"),
"pesarattu": (12,6,"20 mins","Green moong, ginger, curd","Soak moong, grind batter and make pesarattu on tawa.","High protein and fiber","May cause gas if eaten too much"),
"dal": (12,6,"25 mins","Rice, dal, vegetables, turmeric, ghee/oil","Pressure cook dal soft, add vegetables and tempering.","Protein, fiber and easy digestion","Dal may cause gas if not cooked well"),
"sambar": (10,5,"25 mins","Toor dal, vegetables, tamarind, sambar powder","Cook dal and vegetables, add tamarind and boil well.","Protein, fiber and vitamins","Keep spice low for small kids"),
"khichdi": (10,5,"25 mins","Rice, moong dal, vegetables, turmeric, ghee","Cook rice, dal and vegetables together till soft.","Light food, protein and fiber","Soft khichdi is best for small kids"),
"oats": (10,6,"10 mins","Oats, milk, banana/nuts","Boil milk, add oats and cook 3 to 5 minutes.","Fiber, energy and good digestion","Too much oats may cause bloating"),
"chapati": (10,6,"20 mins","Wheat flour, dal/vegetables","Make soft chapatis and serve with curry.","Fiber and steady energy","Make chapati soft for kids"),
"curd": (8,2,"10 mins","Curd, rice/fruit, vegetables","Serve fresh curd with rice or fruit.","Good for stomach and calcium","Avoid at night if cold/cough"),
"idli": (7,3,"20 mins","Idli batter, sambar/curd","Steam idlis soft for 10 to 12 minutes.","Easy digestion and energy","Use fresh batter"),
"dosa": (7,3,"15 mins","Dosa batter, sambar/chutney, oil","Make dosa on hot tawa with little oil.","Energy and easy to eat","Avoid too much oil"),
"ragi": (7,5,"15 mins","Ragi flour, milk/water, curd","Cook ragi without lumps or make ragi dosa.","Calcium and iron for bones","Drink enough water"),
"upma": (7,4,"15 mins","Rava, vegetables, curry leaves","Roast rava and cook with vegetables and hot water.","Energy and vegetables","Keep soft for small kids"),
"poha": (6,3,"12 mins","Poha, onion, peanuts, turmeric, lemon","Wash poha and cook with onion and turmeric.","Light breakfast and iron","Do not soak poha long"),
"peanuts": (7,3,"5 mins","Roasted peanuts","Serve small quantity. Powder it for small kids.","Protein and healthy fats","Whole peanuts not safe for very small kids"),
"bread": (10,4,"10 mins","Whole wheat bread, peanut butter/eggs","Toast bread lightly and serve hot.","Energy and protein","Choose whole wheat bread"),
"toast": (10,4,"10 mins","Whole wheat bread, peanut butter/eggs","Toast bread lightly and serve hot.","Energy and protein","Choose whole wheat bread"),
"corn": (5,4,"15 mins","Sweet corn, salt, lemon","Boil corn well, add little salt and lemon.","Fiber and energy","Chew well"),
"sweet potato": (4,5,"20 mins","Sweet potato","Boil till soft, peel and cut into pieces.","Energy, fiber and vitamin A","Too much may cause gas"),
"banana": (2,3,"5 mins","Banana","Peel and cut into small soft pieces.","Energy and potassium","Avoid if cough is more"),
"milk": (8,0,"5 mins","Milk","Boil milk and serve warm.","Calcium and protein","Avoid if milk allergy"),
"fruit": (2,4,"5 mins","Seasonal fruit","Wash and cut into safe small pieces.","Vitamins, fiber and immunity","Cut small for small kids"),
"guava": (2,5,"5 mins","Guava","Wash and cut into small pieces.","Vitamin C and fiber","Remove hard seeds for small kids"),
"papaya": (2,3,"5 mins","Papaya","Peel and cut soft papaya into pieces.","Good digestion and vitamins","Use ripe papaya"),
}

QTY = {
"egg": [("Eggs",2,"pcs"),("Onion",0.5,""),("Tomato",1,""),("Oil",1,"tsp")],
"omelette": [("Eggs",2,"pcs"),("Vegetables",0.5,"cup"),("Onion",0.5,""),("Oil",1,"tsp")],
"chicken": [("Chicken",150,"g"),("Onion",1,""),("Tomato",1,""),("Rice/Chapati",1,"cup/2 pcs")],
"fish": [("Fish",150,"g"),("Rice",1,"cup"),("Tomato",1,""),("Onion",0.5,"")],
"paneer": [("Paneer",100,"g"),("Tomato",1,""),("Capsicum",0.5,"cup"),("Chapati/Rice",2,"pcs/1 cup")],
"sprouts": [("Sprouts",1,"cup"),("Onion",0.5,""),("Tomato",0.5,""),("Lemon",0.5,"")],
"rajma": [("Rice",1,"cup"),("Rajma",0.75,"cup"),("Onion",0.5,""),("Tomato",1,"")],
"chana": [("Chana",0.75,"cup"),("Onion",0.5,""),("Tomato",1,""),("Rice/Chapati",1,"cup/2 pcs")],
"pesarattu": [("Green moong",0.5,"cup"),("Curd",0.5,"cup"),("Ginger",1,"small piece")],
"dal": [("Rice",1,"cup"),("Dal",0.5,"cup"),("Vegetables",0.5,"cup"),("Ghee",1,"tsp")],
"sambar": [("Toor dal",0.5,"cup"),("Vegetables",0.5,"cup"),("Rice/Idli",1,"cup/3 pcs"),("Tamarind",1,"small piece")],
"khichdi": [("Rice",0.5,"cup"),("Moong dal",0.25,"cup"),("Vegetables",0.5,"cup"),("Ghee",1,"tsp")],
"oats": [("Oats",0.5,"cup"),("Milk",1,"cup"),("Banana/Nuts",1,"/1 tbsp")],
"chapati": [("Chapati",2,"pcs"),("Dal/Vegetables",0.75,"cup"),("Wheat flour",0.5,"cup")],
"curd": [("Curd",0.75,"cup"),("Rice/Fruit",0.75,"cup"),("Vegetables",0.25,"cup")],
"idli": [("Idli",3,"pcs"),("Sambar/Curd",0.75,"cup")],
"dosa": [("Dosa",2,"pcs"),("Sambar/Chutney",0.75,"cup"),("Oil",1,"tsp")],
"ragi": [("Ragi flour",0.5,"cup"),("Milk/Curd",1,"cup")],
"upma": [("Rava",0.5,"cup"),("Vegetables",0.5,"cup"),("Oil",1,"tsp")],
"poha": [("Poha",1,"cup"),("Onion",0.5,""),("Peanuts",1,"tbsp"),("Lemon",0.5,"")],
"peanuts": [("Roasted peanuts",2,"tbsp")],
"bread": [("Bread",2,"slices"),("Peanut butter/Egg",1,"tbsp/1 pc")],
"toast": [("Bread",2,"slices"),("Peanut butter/Egg",1,"tbsp/1 pc")],
"corn": [("Sweet corn",1,"cup"),("Lemon",0.5,"")],
"sweet potato": [("Sweet potato",1,"medium")],
"banana": [("Banana",1,"medium")],
"milk": [("Milk",1,"cup")],
"fruit": [("Seasonal fruit",1,"cup")],
"guava": [("Guava",1,"medium")],
"papaya": [("Papaya",1,"cup")],
}

# Age batti quantity. 9-13 Years base.
AGE_FACTOR = {"1-3 Years":0.5,"4-8 Years":0.7,"9-13 Years":1.0,"14-18 Years":1.3,"19-25 Years":1.5}
# Normal vallaki rojuki kavalsina protein, ICMR base
PROTEIN_TARGET = {"1-3 Years":13,"4-8 Years":20,"9-13 Years":35,"14-18 Years":50,"19-25 Years":50}
# Modern, chinna pillalaki age batti eh. Weight adagamu.
MODERN_KIDS_TARGET = {"1-3 Years":16,"4-8 Years":26,"9-13 Years":45}
DAYS = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
MEALS = ["Breakfast","Lunch","Evening Snack","Dinner"]

def format_qty(value):
    value = round(value * 4) / 4
    whole = int(value)
    part = {0:"",0.25:"1/4",0.5:"1/2",0.75:"3/4"}[round(value - whole, 2)]
    if whole and part:
        return str(whole) + " " + part
    return str(whole) if whole else part

def ingredients_with_qty(key, factor):
    import re
    parts = []
    for name, qty, unit in QTY.get(key, []):
        if unit == "g":
            parts.append(name + " " + str(int(round(qty * factor / 10) * 10)) + unit)
        elif "/" in unit:
            def scale(m):
                num = int(m.group(1)) * factor
                return str(max(1, round(num))) + m.group(2) if m.group(2) else format_qty(num)
            scaled_unit = re.sub(r"(\d+)(\s*(?:pcs|slices))?", scale, unit)
            main_qty = str(max(1, round(qty * factor))) if unit.startswith(("pcs", "slices")) else format_qty(qty * factor)
            parts.append(name + " " + main_qty + " " + scaled_unit)
        elif unit in ("pcs", "slices"):
            parts.append(name + " " + str(max(1, round(qty * factor))) + " " + unit)
        else:
            parts.append(name + " " + format_qty(qty * factor) + (" " + unit if unit else ""))
    return ", ".join(parts)

def make_soft(name):
    changes = {"Sprouts Salad":"Soft Moong Dal","Sprouts Chaat":"Soft Moong Dal","Sprouts Upma":"Soft Moong Dal Upma","Roasted Chana":"Soft Chana Mash","Roasted Peanuts":"Peanut Powder","Paneer Cubes":"Soft Paneer","Boiled Eggs":"Mashed Egg","Chicken Curry":"Chicken Soup Rice","Fish Curry":"Soft Fish Rice","Egg Curry":"Soft Egg Curry","Nuts":"Milk","Rajma":"Soft Rajma Mash"}
    for old, new in changes.items():
        name = name.replace(old, new)
    return name

def make_food(name, factor):
    key = next((k for k in INFO if k in name.lower()), "dal")
    protein, fiber, time, ingredients, preparation, benefits, side = INFO[key]
    return {"name": name, "protein": round(protein * factor), "fiber": round(fiber * factor),
    "time": time, "ingredients": ingredients_with_qty(key, factor), "preparation": preparation,
    "benefits": benefits, "side_effects": side}

@app.route("/")
def home():
    return render_template("index.html", age_groups=AGE_GROUPS, plan=None, selected=None)

@app.route("/plan", methods=["POST"])
def plan_page():
    age_group = request.form.get("age_group", AGE_GROUPS[0])
    food_type = request.form.get("food_type", "Veg")
    preference = request.form.get("preference", "Normal Healthy")
    activity = request.form.get("activity", "Active / Weight Loss")
    try:
        weight = float(request.form.get("weight") or 60)
    except ValueError:
        weight = 60
    weight = min(max(weight, 30), 120)

    factor = AGE_FACTOR[age_group]
    protein_target = PROTEIN_TARGET[age_group]

    # Modern ki matrame weight batti. Chinna pillalaki age batti.
    if preference == "Modern / High Protein":
        if age_group in MODERN_KIDS_TARGET:
            protein_target = MODERN_KIDS_TARGET[age_group]
            factor = factor * 1.1
        elif activity == "Gym / Muscle Build":
            protein_target = round(weight * 1.7)
            factor = factor * 1.2
        else:
            protein_target = round(weight * 1.2)
            factor = factor * 1.05

    selected = {"age_group": age_group, "food_type": food_type, "preference": preference,
    "activity": activity, "weight": weight, "protein_target": protein_target,
    "rule": RULES[age_group]}
    plan = []
    for day_no, day_name in enumerate(DAYS):
        meals = []
        for meal_no, meal_name in enumerate(MEALS):
            if preference == "Budget Friendly":
                food_name = BUDGET_MENU[day_no][meal_no]
                if food_type == "Non-Veg":
                    food_name = BUDGET_NONVEG.get((day_no, meal_no), food_name)
            elif preference == "Modern / High Protein":
                food_name = HIGH_PROTEIN_MENU[day_no][meal_no]
                if food_type == "Non-Veg":
                    food_name = HIGH_PROTEIN_NONVEG.get((day_no, meal_no), food_name)
            else:
                food_name = NORMAL_MENU[age_group][day_no][meal_no]
                if food_type == "Non-Veg":
                    food_name = NORMAL_NONVEG[age_group].get((day_no, meal_no), food_name)
            if age_group == "1-3 Years":
                food_name = make_soft(food_name)
            meals.append({"meal": meal_name, "food": make_food(food_name, factor)})
        plan.append({"day": day_name, "meals": meals,
        "protein": sum(m["food"]["protein"] for m in meals),
        "fiber": sum(m["food"]["fiber"] for m in meals)})

    selected["avg_protein"] = round(sum(d["protein"] for d in plan) / len(plan))
    selected["protein_gap"] = max(0, protein_target - selected["avg_protein"])
    return render_template("plan.html", age_groups=AGE_GROUPS, plan=plan, selected=selected)

if __name__ == "__main__":
    app.run(debug=True)
