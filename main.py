# main.py
from crew_ai_agent import FitnessOrchestrator

if __name__ == "__main__":
    # Example profile:
    profile = {
        "name": "TestUser",
        "age": 28,
        "sex": "male",
        "height_cm": 175,
        "weight_kg": 75,
        "goal": "muscle gain",
        "activity_level": "moderate",
        "calorie_pref": "auto",
        "custom_calories": None,
        "veg_pref": "non-veg",
        "equipment": "full gym",
        "injury_desc": "",
        "split_choice": "Bro Split (Chest/Back/Shoulders/Legs/Arms/Rest)",
        "custom_days": []
    }
    orchestrator = FitnessOrchestrator()
    out = orchestrator.run(profile)
    import json
    print(json.dumps(out, indent=2))
