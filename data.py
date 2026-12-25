AGE_GROUPS = [
    "1-2 Years",
    "3-4 Years",
    "5-6 Years",
    "7-8 Years",
    "9-10 Years",
    "11-12 Years",
    "13-14 Years",
    "15-16 Years",
    "17-18 Years",
]

AGE_RULES = {
    "1-2 Years": {"portion": "Very small portion", "spice": "No spice, no honey, less salt", "texture": "Very soft, mashed, small pieces", "focus": "Brain development, calcium and iron"},
    "3-4 Years": {"portion": "Small portion", "spice": "No spice", "texture": "Soft pieces", "focus": "Growth, immunity and energy"},
    "5-6 Years": {"portion": "Medium small portion", "spice": "Very mild", "texture": "Soft normal texture", "focus": "Concentration, protein and fiber"},
    "7-8 Years": {"portion": "Medium portion", "spice": "Mild", "texture": "Normal texture", "focus": "Bones, protein and stamina"},
    "9-10 Years": {"portion": "Medium large portion", "spice": "Mild", "texture": "Normal texture", "focus": "Muscle growth and immunity"},
    "11-12 Years": {"portion": "Large portion", "spice": "Normal mild", "texture": "Normal texture", "focus": "Puberty growth, iron and calcium"},
    "13-14 Years": {"portion": "Large portion", "spice": "Normal", "texture": "Normal texture", "focus": "Height growth, protein and energy"},
    "15-16 Years": {"portion": "Extra large portion", "spice": "Normal", "texture": "Normal texture", "focus": "Muscle strength, bones and stamina"},
    "17-18 Years": {"portion": "Adult size portion", "spice": "Normal", "texture": "Normal texture", "focus": "Strength, stamina and balanced nutrition"},
}

FOODS = [
    ("Breakfast", "Idli with Sambar", "Veg", "Budget Friendly", 6, 4, "20 mins", "Idli batter, dal, vegetables", "Steam idlis and serve with hot sambar", "Light, easy to digest, good energy", "Too much sambar may cause gas"),
    ("Breakfast", "Vegetable Upma", "Veg", "Budget Friendly", 5, 5, "15 mins", "Rava, carrot, peas, onion", "Roast rava and cook with vegetables", "Fiber and vitamins", "Dry upma may be hard to swallow"),
    ("Breakfast", "Oats Banana Bowl", "Veg", "Modern / High Protein", 9, 6, "10 mins", "Oats, milk, banana, nuts powder", "Cook oats in milk and add banana", "Protein, calcium and energy", "Excess nuts may cause allergy"),
    ("Breakfast", "Egg Dosa", "Non-Veg", "Normal Healthy", 11, 3, "15 mins", "Dosa batter, egg, pepper", "Spread batter, pour egg and cook both sides", "High protein for growth", "Avoid if egg allergy"),
    ("Breakfast", "Peanut Poha", "Veg", "Budget Friendly", 7, 4, "12 mins", "Poha, peanut powder, curry leaves", "Wash poha and toss with peanut powder", "Iron and healthy fats", "Peanut allergy check needed"),

    ("Lunch", "Dal Rice with Carrot Curry", "Veg", "Budget Friendly", 10, 7, "30 mins", "Rice, dal, carrot, ghee", "Cook dal and rice, serve with carrot curry", "Protein, fiber and vitamin A", "Too much ghee increases calories"),
    ("Lunch", "Chicken Rice Bowl", "Non-Veg", "Modern / High Protein", 24, 4, "35 mins", "Rice, chicken, vegetables", "Cook chicken softly and mix with rice", "High protein and iron", "Avoid spicy masala for small kids"),
    ("Lunch", "Rajma Rice", "Veg", "Normal Healthy", 12, 9, "40 mins", "Rajma, rice, tomato", "Pressure cook rajma soft and serve with rice", "Protein and fiber", "May cause gas if not soaked well"),
    ("Lunch", "Egg Curry with Rice", "Non-Veg", "Budget Friendly", 15, 3, "25 mins", "Egg, rice, tomato, onion", "Boil eggs and cook in mild curry", "Protein and brain development", "Avoid excess oil"),
    ("Lunch", "Vegetable Khichdi", "Veg", "Budget Friendly", 9, 6, "25 mins", "Rice, moong dal, vegetables", "Cook everything together soft", "Balanced and easy to digest", "Very soft texture may bore older kids"),

    ("Snack", "Fruit Salad", "Veg", "Normal Healthy", 2, 5, "10 mins", "Apple, banana, papaya, grapes", "Cut fruits into small pieces", "Vitamins and immunity", "Cut grapes to avoid choking"),
    ("Snack", "Roasted Chana Powder Mix", "Veg", "Budget Friendly", 7, 6, "5 mins", "Roasted chana powder, milk or water", "Mix powder with warm milk", "Protein and fiber", "Whole chana is hard for small kids"),
    ("Snack", "Milk with Dates", "Veg", "Normal Healthy", 8, 3, "5 mins", "Milk, dates", "Blend dates with warm milk", "Calcium and iron", "Avoid extra sugar"),
    ("Snack", "Boiled Egg", "Non-Veg", "Modern / High Protein", 6, 0, "10 mins", "Egg", "Boil, peel and cut into pieces", "Protein for muscles", "Avoid if egg allergy"),
    ("Snack", "Corn Chaat", "Veg", "Budget Friendly", 4, 4, "12 mins", "Sweet corn, lemon, cucumber", "Boil corn soft and mix vegetables", "Fiber and energy", "Avoid chilli for small kids"),

    ("Dinner", "Chapati with Paneer Curry", "Veg", "Modern / High Protein", 16, 5, "30 mins", "Wheat flour, paneer, tomato", "Make soft chapatis and mild paneer curry", "Protein and calcium", "Paneer excess may cause heaviness"),
    ("Dinner", "Fish Curry with Rice", "Non-Veg", "Normal Healthy", 22, 3, "30 mins", "Fish, rice, tomato", "Cook fish in mild curry, remove bones", "Omega-3 for brain", "Check bones carefully"),
    ("Dinner", "Moong Dal Dosa", "Veg", "Budget Friendly", 10, 5, "20 mins", "Moong dal, rice flour", "Grind batter and make soft dosa", "Protein and easy digestion", "Fermented batter may cause gas"),
    ("Dinner", "Chicken Soup with Chapati", "Non-Veg", "Normal Healthy", 20, 4, "35 mins", "Chicken, carrot, chapati", "Boil chicken with vegetables", "Immunity and protein", "Remove bones before serving"),
    ("Dinner", "Vegetable Pulao with Raita", "Veg", "Normal Healthy", 8, 6, "30 mins", "Rice, vegetables, curd", "Cook pulao and serve with raita", "Fiber and probiotics", "Curd at night may not suit some kids"),
]

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MEALS = ["Breakfast", "Lunch", "Snack", "Dinner"]

def generate_plan(age_group, food_type, preference):
    plan = []

    for day_index, day in enumerate(DAYS):
        meals = []
        total_protein = 0
        total_fiber = 0

        for meal in MEALS:
            options = [
                f for f in FOODS
                if f[0] == meal and (food_type == "Non-Veg" or f[2] == "Veg")
            ]
            preferred = [f for f in options if f[3] == preference]
            if preferred:
                options = preferred

            food = options[day_index % len(options)]
            food_data = {
                "name": food[1],
                "protein": food[4],
                "fiber": food[5],
                "time": food[6],
                "ingredients": food[7],
                "preparation": food[8],
                "benefits": food[9],
                "side_effects": food[10],
            }

            meals.append({"meal": meal, "food": food_data})
            total_protein += food[4]
            total_fiber += food[5]

        plan.append({
            "day": day,
            "meals": meals,
            "protein": total_protein,
            "fiber": total_fiber,
        })

    return plan