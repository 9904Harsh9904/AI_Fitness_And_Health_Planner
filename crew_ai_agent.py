# crew_ai_agent.py
from dotenv import load_dotenv
import os
import math
from random import choice, shuffle

load_dotenv()

# Optional Gemini/LLM usage placeholder:
GEMINI_KEY = os.getenv("GEMINI_API_KEY")
USE_GEMINI = bool(GEMINI_KEY)  # If true you can extend with real calls

# ----------------------
# Helper math / nutrition
# ----------------------
def bmi_calc(weight_kg: float, height_cm: float) -> float:
    h = height_cm / 100.0
    if h <= 0:
        return 0.0
    return round(weight_kg / (h * h), 1)

def bmr_mifflin(weight_kg: float, height_cm: float, age: int, sex: str) -> float:
    if sex.lower() == "female":
        return round(10 * weight_kg + 6.25 * height_cm - 5 * age - 161, 1)
    else:
        return round(10 * weight_kg + 6.25 * height_cm - 5 * age + 5, 1)

def activity_multiplier(level: str) -> float:
    return {"low":1.2, "moderate":1.55, "high":1.725}.get(level, 1.55)

# ----------------------
# Exercise DB (with variants) — ADDED 'Arms' KEY
# ----------------------
EX_DB = {
    "Chest": {
        "full gym":["Barbell Bench Press 4x6-8","Incline Dumbbell Press 4x8-10","Cable Flyes 3x12","Chest Press Machine 3x10","Push-ups 3xMax"],
        "dumbbells":["Dumbbell Bench Press 4x8-10","Incline DB Press 4x8-10","Dumbbell Fly 3x12","Push-ups 3xMax"],
        "no equipment":["Push-ups (wide) 4x12","Decline Push-ups 3x10","Pike push-ups 3x8"]
    },
    "Back": {
        "full gym":["Deadlift 4x5","Barbell Row 4x6-8","Lat Pulldown 4x8-10","Seated Row 3x10","Face Pulls 3x12"],
        "dumbbells":["Single-arm DB Row 4x8","Bent-over DB Row 4x8","Pull-ups (if bar) 3xMax","Renegade Row 3x10"],
        "no equipment":["Inverted Rows (under table) 4x8","Supermans 3x15","Pull-up alternative rows 3x10"]
    },
    "Shoulders": {
        "full gym":["Standing Overhead Press 4x6-8","Seated DB Shoulder Press 4x8","Lateral Raises 3x12","Rear Delt Fly 3x12","Shrugs 3x10"],
        "dumbbells":["DB Shoulder Press 4x8-10","Arnold Press 3x10","Lateral Raises 3x12","Front Raises 3x12"],
        "no equipment":["Pike Push-ups 4x8","Handstand practice 3x5 holds (if safe)","Plank to Downward Dog 3x10"]
    },
    "Biceps": {
        "full gym":["Barbell Curl 4x8-10","Incline DB Curls 3x10","Preacher Curl 3x10","Hammer Curl 3x12"],
        "dumbbells":["DB Bicep Curls 4x10","Hammer Curls 3x12","Concentration Curls 3x10"],
        "no equipment":["Towel Curls (isometric) 4x10","Reverse Grip Push-ups 3x12"]
    },
    "Triceps": {
        "full gym":["Close-grip Bench Press 4x6-8","Cable Tricep Pushdown 3x12","Overhead Tricep Extension 3x10"],
        "dumbbells":["Overhead DB Tricep 3x10","Bench Dips 3x12","Skull Crushers (DB) 3x10"],
        "no equipment":["Tricep Dips (chair) 4x10","Diamond Push-ups 3x8"]
    },
    "Legs": {
        "full gym":["Back Squat 4x6-8","Leg Press 4x10","Romanian Deadlift 3x8","Leg Curl 3x12","Calf Raise 4x15"],
        "dumbbells":["Goblet Squat 4x10","Walking Lunges 3x12 each","DB Romanian Deadlift 3x10","Calf Raises 4x15"],
        "no equipment":["Bodyweight Squat 4x15","Lunges 3x12 each","Single-leg Romanian (bodyweight) 3x10","Calf Raises 4x20"]
    },
    "Core": {
        "any":["Plank 3x45s","Hanging Knee Raises 3x12","Russian Twists 3x20","Leg Raises 3x12"]
    },
    "Full Body": {
        "full gym":["Power Clean 4x5","Deadlift 3x5","Bench Press 3x6","Pull-ups 3xMax"],
        "dumbbells":["Kettlebell Swings 4x15","Goblet Squats 3x12","Push Press 3x8"],
        "no equipment":["Burpees 4x10","Mountain Climbers 3x30s","Jump Squats 3x12"]
    },
    "Arms": {
        "full gym":["Barbell Curl 4x10","Hammer Curl 3x12","Preacher Curl 3x10","Tricep Rope Pushdown 4x12","Skull Crushers 3x10","Overhead DB Extension 3x12"],
        "dumbbells":["DB Bicep Curl 4x10","Hammer Curl 3x12","Bench Dips 3x12","Overhead DB Extension 3x10"],
        "no equipment":["Towel Curls 4x10","Chair Dips 4x10","Diamond Push-ups 3x8"]
    }
}

# ----------------------
# Meal DB (varied per diet)
# ----------------------
MEAL_DB = {
    "non-veg": {
        "breakfast": [
            "4-egg omelette + oats + fruit",
            "Greek yogurt + banana + honey + oats",
            "Scrambled eggs + whole-wheat toast + avocado"
        ],
        "lunch": [
            "Grilled chicken + brown rice + mixed salad",
            "Fish curry + rice + veggies",
            "Turkey sandwich + salad + soup"
        ],
        "dinner": [
            "Chicken stir-fry + quinoa",
            "Baked salmon + sweet potato + broccoli",
            "Lean beef curry + roti"
        ],
        "snack": ["Protein shake", "Peanut butter sandwich", "Mixed nuts"]
    },
    "veg": {
        "breakfast":[ "Paneer bhurji + roti + veggies", "Oats porridge + milk + nuts", "Chickpea sundal + idli" ],
        "lunch":[ "Paneer curry + rice + salad", "Dal + roti + sabzi", "Rajma chawal + salad" ],
        "dinner":[ "Palak paneer + roti", "Mixed veg + quinoa", "Chole + roti" ],
        "snack":["Sprouts chaat", "Fruit + nuts", "Greek yogurt (if ovo-lacto)"]
    },
    "egg-veg": {
        "breakfast":["2 boiled eggs + oats + fruit","Egg omelette + toast"],
        "lunch":["Egg fried rice + salad","Paneer + eggs + roti"],
        "dinner":["Egg curry + rice","Egg bhurji + roti"],
        "snack":["Boiled eggs","Protein shake"]
    },
    "vegan": {
        "breakfast":["Tofu scramble + oats","Smoothie bowl (banana + spinach + soy milk)"],
        "lunch":["Tofu stir-fry + brown rice","Lentil salad + quinoa"],
        "dinner":["Chickpea curry + rice","Tofu + vegetable stir fry"],
        "snack":["Roasted chickpeas","Almonds and fruit"]
    }
}

# ----------------------
# Agents
# ----------------------
class AnalyzerAgent:
    def run(self, profile):
        bmi = bmi_calc(profile["weight_kg"], profile["height_cm"])
        bmr = bmr_mifflin(profile["weight_kg"], profile["height_cm"], profile["age"], profile["sex"])
        tdee = int(round(bmr * activity_multiplier(profile.get("activity_level","moderate"))))
        # determine target calories from goal + calorie_pref
        calorie_pref = profile.get("calorie_pref","auto")
        if calorie_pref == "custom" and profile.get("custom_calories"):
            target_cal = int(profile.get("custom_calories"))
        else:
            if profile.get("goal") == "muscle gain":
                target_cal = tdee + 300 if calorie_pref == "auto" else (tdee + 300 if calorie_pref=="surplus (+300)" else (tdee - 300 if calorie_pref=="deficit (-300)" else tdee))
            elif profile.get("goal") == "fat loss":
                target_cal = tdee - 300 if calorie_pref == "auto" else (tdee - 300 if calorie_pref=="deficit (-300)" else (tdee + 300 if calorie_pref=="surplus (+300)" else tdee))
            else:
                target_cal = tdee

        # protein target g per kg
        if profile.get("goal") == "muscle gain":
            protein_g = round(profile["weight_kg"] * 1.8, 1)
        elif profile.get("goal") == "fat loss":
            protein_g = round(profile["weight_kg"] * 1.6, 1)
        else:
            protein_g = round(profile["weight_kg"] * 1.6, 1)

        notes = []
        if bmi < 18.5:
            notes.append("Underweight: focus on caloric surplus and progressive resistance training.")
        elif bmi >= 25:
            notes.append("Overweight: create calorie deficit, combine cardio + strength training.")
        if profile.get("age",0) >= 60:
            notes.append("Age >=60: prioritize low-impact exercises and medical clearance.")
        if profile.get("injury_desc"):
            notes.append("Note: Injuries present — modify exercises to avoid pain and consult professional if needed.")

        return {"bmi": bmi, "bmr": bmr, "tdee": tdee, "target_calories": target_cal, "protein_g": protein_g, "notes": notes}

class WorkoutPlannerAgent:
    def plan_bro_split(self, profile):
        # Bro split order: Chest, Back, Shoulders, Legs, Arms, Rest/Optional Core
        equipment = profile.get("equipment","full gym")
        # map to detailed weekly schedule: Monday..Saturday
        week_days = ["Monday - Chest","Tuesday - Back","Wednesday - Shoulders","Thursday - Legs","Friday - Arms","Saturday - Full Body / Core"]
        detailed = {}
        for i, day in enumerate(week_days):
            muscle = day.split(" - ")[-1]
            if muscle == "Full Body / Core":
                ex_list = EX_DB.get("Full Body", {}).get(equipment, EX_DB["Full Body"]["full gym"])
                ex_list += EX_DB.get("Core", {}).get("any", [])
            else:
                ex_list = EX_DB.get(muscle, {}).get(equipment, EX_DB.get(muscle, {}).get("full gym", []))
            # shallow copy and limit to 6
            detailed[day] = ex_list[:6]
        return {"detailed_days": detailed, "recommended_equipment": equipment}

    def plan_custom_split(self, profile):
        # custom_days is an ordered list chosen by user (up to 6)
        equipment = profile.get("equipment","full gym")
        custom_days = profile.get("custom_days", [])
        detailed = {}
        # assign days Monday..Saturday in order
        day_names = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"]
        for idx, muscle in enumerate(custom_days[:6]):
            day_label = f"{day_names[idx]} - {muscle}"
            ex_list = EX_DB.get(muscle, {}).get(equipment, EX_DB.get(muscle, {}).get("full gym", []))
            if not ex_list:
                # fallback to Full Body if unknown
                ex_list = EX_DB["Full Body"].get(equipment, EX_DB["Full Body"]["full gym"])
            detailed[day_label] = ex_list[:6]
        # optional rest day Sunday
        return {"detailed_days": detailed, "recommended_equipment": equipment}

    def run(self, profile):
        split_choice = profile.get("split_choice","Bro Split (Chest/Back/Shoulders/Legs/Arms/Rest)")
        if split_choice.startswith("Bro"):
            return self.plan_bro_split(profile)
        else:
            return self.plan_custom_split(profile)

class DietPlannerAgent:
    def compute_macros(self, calories, weight_kg, goal):
        # protein depends on goal
        if goal == "muscle gain":
            protein_g = round(weight_kg * 1.8)
        elif goal == "fat loss":
            protein_g = round(weight_kg * 1.6)
        else:
            protein_g = round(weight_kg * 1.6)
        protein_kcal = protein_g * 4
        # assign carbs/fats split: carbs 45%, fat 25% (kcal)
        carbs_kcal = int(calories * 0.45)
        fat_kcal = int(calories * 0.25)
        carbs_g = int(carbs_kcal / 4)
        fat_g = int(fat_kcal / 9)
        return {"protein_g": protein_g, "carbs_g": carbs_g, "fat_g": fat_g}

    def make_daily_schedule_indexed(self, diet_type, calories, protein_g, day_index):
        # deterministic rotation by day index to ensure variety across week
        db = MEAL_DB.get(diet_type, MEAL_DB["non-veg"])
        breakfast = db["breakfast"][day_index % len(db["breakfast"])]
        lunch = db["lunch"][day_index % len(db["lunch"])]
        dinner = db["dinner"][day_index % len(db["dinner"])]
        snack = db["snack"][day_index % len(db["snack"])]
        meals = {
            "7:30 AM": "Hot water with lemon",
            "8:00 AM": "1 banana + protein shake",
            "9:00-10:00 AM": "Gym / Training",
            "10:30 AM": breakfast,
            "1:00 PM": lunch,
            "3:00 PM": snack,
            "5:00 PM": "Protein shake",
            "6:00 PM": "30-min walk / mobility",
            "8:00 PM": dinner,
            "10:00 PM": "Warm milk / Almond milk"
        }
        return meals

    def run(self, profile, analysis):
        # create 7-day plan with day-to-day variety using indexed rotation
        t_cal = int(analysis.get("target_calories", analysis.get("tdee", 2000)))
        diet_type = profile.get("veg_pref","non-veg")
        weight = profile.get("weight_kg", 70)
        week = {}
        for i, day in enumerate(["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]):
            # rotate calories slightly for variety (e.g., refeed on weekend)
            day_cal = t_cal + (200 if i in (5,6) and profile.get("goal")=="muscle gain" else 0)
            macros = self.compute_macros(day_cal, weight, profile.get("goal","maintenance"))
            meals = self.make_daily_schedule_indexed(diet_type, day_cal, macros["protein_g"], i)
            week[day] = {
                "calories": day_cal,
                "protein_g": macros["protein_g"],
                "carbs_g": macros["carbs_g"],
                "fat_g": macros["fat_g"],
                "meals": meals
            }
        return {"week": week}

# ----------------------
# Orchestrator
# ----------------------
class FitnessOrchestrator:
    def __init__(self):
        self.analyzer = AnalyzerAgent()
        self.workout = WorkoutPlannerAgent()
        self.diet = DietPlannerAgent()

    def run(self, profile):
        analysis = self.analyzer.run(profile)
        workout_plan = self.workout.run(profile)
        diet_plan = self.diet.run(profile, analysis)
        return {"analysis": analysis, "workout": workout_plan, "diet": diet_plan}
