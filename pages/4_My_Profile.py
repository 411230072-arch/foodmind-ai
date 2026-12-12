import streamlit as st
from foodmind.personalization.preference_storage import get_user_preferences
from foodmind.personalization.rating_storage import get_food_ratings

st.title("👤 My Profile")
st.caption("Your FoodMind AI account, saved preferences, and food ratings.")

user = st.session_state.get("auth_user")
if not user:
    st.warning("Please log in from the main page first.")
    st.stop()

try:
    preferences = get_user_preferences(user_id=user["user_id"])
    ratings = get_food_ratings(user_id=user["user_id"])
except Exception as error:
    st.error(f"Could not load your profile: {error}")
    st.stop()

st.subheader("Account information")
st.write(f"**Username:** {user.get('username', 'User')}")
st.divider()
st.subheader("🥗 Saved food preferences")

left, right = st.columns(2)
with left:
    st.markdown("**📍 Location**")
    st.write(preferences.get("location") or "Not specified")
    st.markdown("**💰 Meal budget**")
    budget = preferences.get("budget")
    st.write(f"NT$ {budget}" if budget is not None else "Not specified")
    st.markdown("**🎯 Nutrition goal**")
    st.write(preferences.get("nutrition_goal") or "No preference")
with right:
    st.markdown("**🥬 Dietary requirements**")
    dietary = preferences.get("dietary_preferences", [])
    st.write(", ".join(dietary) if dietary else "None selected")
    st.markdown("**🍱 Preferred categories**")
    categories = preferences.get("preferred_categories", [])
    st.write(", ".join(categories) if categories else "None selected")

st.divider()
st.subheader("⭐ Saved food ratings")
if ratings:
    st.write(f"You have rated {len(ratings)} dish(es).")
    for food_name, rating in ratings.items():
        try:
            stars = "⭐" * max(0, min(5, int(float(rating))))
        except (TypeError, ValueError):
            stars = ""
        st.write(f"**{food_name}** — {stars} ({rating}/5)")
else:
    st.info("You haven't saved any food ratings yet.")

st.divider()
st.caption("Your preferences and ratings are stored separately for your account.")
