import streamlit as st
from foodmind.data_loader import foods, df
from foodmind.recommendation.engine import recommend_foods
from foodmind.personalization.preference_storage import get_user_preferences
from foodmind.personalization.rating_storage import get_food_ratings

st.title("🍽️ Food Recommendations")
st.caption("Discover dishes that match your budget, dietary needs, and food preferences.")

user = st.session_state.get("auth_user")
if not user:
    st.warning("Please log in from the main page first.")
    st.stop()

user_id = user["user_id"]
try:
    preferences = get_user_preferences(user_id=user_id)
    ratings = get_food_ratings(user_id=user_id)
except Exception as error:
    st.error(f"Could not load your saved preferences: {error}")
    st.stop()

budget = st.number_input("Your meal budget (NT$)", min_value=1, value=int(preferences.get("budget") or 300), step=50)
dietary_options = sorted({item for food in foods for item in food.get("diet", [])})
saved_dietary = preferences.get("dietary_preferences", [])
dietary = st.multiselect("Dietary requirements", dietary_options, default=[x for x in saved_dietary if x in dietary_options])
category_options = sorted({food.get("category", "Other") for food in foods})
saved_categories = preferences.get("preferred_categories", [])
categories = st.multiselect("Preferred food categories", category_options, default=[x for x in saved_categories if x in category_options])
goal_options = ["No preference", "Lower calorie", "Balanced", "High protein"]
saved_goal = preferences.get("nutrition_goal", "No preference")
goal = st.selectbox("Nutrition goal", goal_options, index=goal_options.index(saved_goal) if saved_goal in goal_options else 0)

if st.button("Find my food", type="primary"):
    try:
        results = recommend_foods(df, budget=budget, dietary_preferences=dietary, preferred_categories=categories, nutrition_goal=goal, user_ratings=ratings)
        if results.empty:
            st.warning("No dishes match these filters. Try increasing your budget or changing your dietary requirements.")
        else:
            st.success(f"Found {len(results)} matching dish(es).")
            for _, dish in results.iterrows():
                with st.container(border=True):
                    left, right = st.columns([1, 2])
                    with left:
                        if isinstance(dish.get("image"), str) and dish.get("image"):
                            st.image(dish["image"], use_container_width=True)
                    with right:
                        st.subheader(str(dish["name"]))
                        st.write(f"**Price:** NT$ {int(dish['price'])} · **Estimated calories:** {int(dish['calories'])} kcal")
                        st.write(f"**Category:** {dish['category']}")
                        st.write(f"**Diet labels:** {', '.join(dish['diet'])}")
                        st.write(f"**Recommendation score:** {dish['recommendation_score']}/100")
                        st.write(dish["description"])
                        reasons = dish.get("recommendation_reasons", [])
                        if reasons:
                            st.caption("Why this matches: " + " · ".join(reasons))
    except Exception as error:
        st.error(f"Could not generate recommendations: {error}")
else:
    st.info("Choose your filters, then select **Find my food**.")
