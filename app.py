# app.py
import streamlit as st
from crew_ai_agent import FitnessOrchestrator
from dotenv import load_dotenv
import os

load_dotenv()

# Page config
st.set_page_config(page_title="BeastMode AI Fitness Coach", layout="wide", initial_sidebar_state="expanded")

# -- CSS / styling for Red-Black Beast Mode + glassmorphism
st.markdown(
    """
    <style>
    /* Background image (dark gym) */
    .stApp {
      background: linear-gradient(rgba(8,8,8,0.82), rgba(8,8,8,0.82)), url('https://images.unsplash.com/photo-1554284126-aa88f22d8dfe?q=80&w=1600&auto=format&fit=crop&ixlib=rb-4.0.3&s=3f7e6a82e9f0e5d4c2d2ff4a5c9c0d62') no-repeat center center fixed;
      background-size: cover;
      color: #fff;
    }

    /* Glass card */
    .glass {
      background: rgba(20,20,20,0.56);
      border-radius: 12px;
      padding: 20px;
      border: 1px solid rgba(200,20,20,0.12);
      box-shadow: 0 8px 32px rgba(0,0,0,0.6);
      backdrop-filter: blur(6px);
      -webkit-backdrop-filter: blur(6px);
      color: #eee;
    }

    /* Header */
    .title {
      font-size: 38px;
      font-weight: 800;
      color: #ff2b2b;
      text-shadow: 0 4px 24px rgba(255,43,43,0.18);
      margin-bottom: 12px;
    }

    /* Subtitles */
    .sub {
      color: #f3f3f3;
    }

    /* Buttons */
    .stButton>button {
      background: linear-gradient(90deg,#ff2b2b66,#ff6b6b);
      color: white;
      border: none;
      padding: 10px 18px;
      border-radius: 10px;
      font-weight: 700;
    }

    /* Input boxes */
    .stTextInput>div>input, .stNumberInput>div>input, .stSelectbox>div>div>div {
      background: rgba(0,0,0,0.45) !important;
      color: #eee !important;
      border-radius: 8px;
      padding: 10px;
    }

    /* Card headings */
    .card-h {
      color: #ff8a8a;
      font-weight: 700;
      font-size: 18px;
    }

    /* workout boxes */
    .workout-ex {
      color: #ffdede;
      margin: 4px 0;
      padding: 6px 10px;
      background: rgba(255,255,255,0.02);
      border-radius: 8px;
    }

    /* table style */
    .stDataFrame table {
      color: #fff;
    }

    </style>
    """,
    unsafe_allow_html=True,
)

# Title area
st.markdown('<div class="glass"><div class="title">🔥 BeastMode: AI Fitness & Health Planner</div>'
            '<div class="sub">Premium red-black theme • glass UI • Bro & Custom splits • 7-day diet with macros</div></div>',
            unsafe_allow_html=True)

# Profile form container
with st.form("profile"):
    st.markdown('<div class="glass">', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1.2, 1, 1])

    with col1:
        name = st.text_input("Name", value="User")
        age = st.number_input("Age", min_value=12, max_value=80, value=25)
        sex = st.selectbox("Sex", options=["male", "female"])
        height = st.number_input("Height (cm)", min_value=120, max_value=230, value=170)
        weight = st.number_input("Weight (kg)", min_value=30, max_value=200, value=70)

    with col2:
        goal = st.selectbox("Goal", options=["muscle gain", "fat loss", "maintenance"])
        activity = st.selectbox("Activity level", options=["low", "moderate", "high"])
        calorie_pref = st.selectbox("Calorie preference", options=["auto", "deficit (-300)", "surplus (+300)", "custom"])
        custom_calories = None
        if calorie_pref == "custom":
            custom_calories = st.number_input("Custom calories", min_value=1000, max_value=5000, value=2500)

        veg_pref = st.selectbox("Diet preference", options=["non-veg", "veg", "egg-veg", "vegan"])
        equipment = st.selectbox("Available equipment", options=["full gym", "dumbbells", "no equipment"])

    with col3:
        st.markdown("**Workout split**")
        split_choice = st.radio("Choose split", options=["Bro Split (Chest/Back/Shoulders/Legs/Arms/Rest)", "Custom Split (choose muscle groups)"])

        custom_days = []
        if split_choice.startswith("Custom"):
            # include 'Arms' option so default is valid
            muscles = ["Chest", "Back", "Shoulders", "Arms", "Biceps", "Triceps", "Legs", "Full Body", "Core", "Cardio"]
            custom_days = st.multiselect(
                "Select muscle groups (in order, up to 6)",
                options=muscles,
                default=["Chest", "Back", "Legs", "Shoulders", "Arms"]
            )
            if len(custom_days) == 0:
                st.warning("Choose at least one muscle group for a custom split.")

    submitted = st.form_submit_button("Generate Plan")
    st.markdown('</div>', unsafe_allow_html=True)

# Move injuries outside the form so it appears instantly (fix responsiveness)
st.markdown('<div class="glass">', unsafe_allow_html=True)
st.markdown("**Health conditions / injuries**")
has_health = st.checkbox("I have injuries / health conditions")
injury_desc = ""
if has_health:
    injury_desc = st.text_area("Describe injuries / conditions (knee/back/shoulder etc.)", height=120)
st.markdown('</div>', unsafe_allow_html=True)

# On submit: orchestrate agents and display beautiful output
if submitted:
    # Build profile dict
    profile = {
        "name": name,
        "age": int(age),
        "sex": sex,
        "height_cm": float(height),
        "weight_kg": float(weight),
        "goal": goal,
        "activity_level": activity,
        "calorie_pref": calorie_pref,
        "custom_calories": custom_calories,
        "veg_pref": veg_pref,
        "equipment": equipment,
        "injury_desc": injury_desc,
        "split_choice": split_choice,
        "custom_days": custom_days
    }

    orchestrator = FitnessOrchestrator()
    output = orchestrator.run(profile)

    # Display Analysis
    st.markdown('<div class="glass">', unsafe_allow_html=True)
    st.subheader("📊 Body Analysis & Notes")
    analysis = output.get("analysis", {})
    # Nicely display key metrics
    cols = st.columns(4)
    cols[0].metric("BMI", analysis.get("bmi", "-"))
    cols[1].metric("BMR (kcal/day)", analysis.get("bmr", "-"))
    cols[2].metric("TDEE (maintenance)", analysis.get("tdee", "-"))
    cols[3].metric("Target Calories", analysis.get("target_calories", "-"))

    # Safety notes
    if analysis.get("notes"):
        st.markdown("**Safety / Notes:**")
        for n in analysis.get("notes"):
            st.markdown(f"- {n}")

    st.markdown("---")

    # Workout Plan (formatted)
    st.subheader("💪 Workout Plan — Detailed (Bro / Custom)")
    workout = output.get("workout", {})
    # show per-day cards
    for day_name, exercises in workout.get("detailed_days", {}).items():
        st.markdown(f"<div class='glass'><div class='card-h'>{day_name}</div>", unsafe_allow_html=True)
        for ex in exercises:
            st.markdown(f"<div class='workout-ex'>• {ex}</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")

    # 7-Day Diet Plan with macros — display as table per day
    st.subheader("🥗 7-Day Diet Plan (Schedule + Macros)")
    diet = output.get("diet", {})
    # diet is dict day-> dict of times/meals + macros
    import pandas as pd
    rows = []
    for day in ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]:
        day_plan = diet.get("week", {}).get(day, {})
        # create readable string of meals
        meals_str = "\n".join([f"{t}: {m}" for t,m in day_plan.get("meals", {}).items()])
        rows.append({
            "Day": day,
            "Calories": day_plan.get("calories"),
            "Protein (g)": day_plan.get("protein_g"),
            "Carbs (g)": day_plan.get("carbs_g"),
            "Fat (g)": day_plan.get("fat_g"),
            "Meals (schedule)": meals_str
        })
    df = pd.DataFrame(rows)
    st.dataframe(df.style.set_table_styles([{'selector':'th','props':[('background','#1f1f1f')]}]), height=520)

    st.markdown("</div>", unsafe_allow_html=True)
