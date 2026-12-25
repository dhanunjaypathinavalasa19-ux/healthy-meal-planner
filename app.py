from flask import Flask, render_template, request
from data import AGE_GROUPS, AGE_RULES, generate_plan

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():
    plan = None
    selected = None

    if request.method == "POST":
        age_group = request.form["age_group"]
        food_type = request.form["food_type"]
        preference = request.form["preference"]

        plan = generate_plan(age_group, food_type, preference)
        selected = {
            "age_group": age_group,
            "food_type": food_type,
            "preference": preference,
            "rule": AGE_RULES[age_group]
        }

    return render_template(
        "index.html",
        age_groups=AGE_GROUPS,
        plan=plan,
        selected=selected
    )

if __name__ == "__main__":
    app.run(debug=True)