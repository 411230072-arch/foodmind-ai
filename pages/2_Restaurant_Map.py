import streamlit as st
import pandas as pd
from foodmind.data_loader import restaurants, foods

st.title("📍 Restaurant Discovery")
st.caption("Explore the sample restaurants included in FoodMind AI.")

if not st.session_state.get("auth_user"):
    st.warning("Please log in from the main page first.")
    st.stop()

rows = []
for restaurant_id, restaurant in restaurants.items():
    rows.append({
        "restaurant_id": restaurant_id,
        "name": restaurant["name"],
        "cuisine": restaurant["cuisine"],
        "location": restaurant["location"],
        "latitude": restaurant["latitude"],
        "longitude": restaurant["longitude"],
        "description": restaurant["description"],
    })

restaurant_df = pd.DataFrame(rows)
st.subheader("Restaurant map")
st.map(restaurant_df.rename(columns={"latitude": "lat", "longitude": "lon"})[["lat", "lon"]])

selected_name = st.selectbox("Choose a restaurant", [item["name"] for item in rows])
selected = next(item for item in rows if item["name"] == selected_name)
st.subheader(selected["name"])
st.write(f"**Cuisine:** {selected['cuisine']}")
st.write(f"**Location:** {selected['location']}")
st.write(selected["description"])

menu = [food for food in foods if food.get("restaurant_id") == selected["restaurant_id"]]
st.markdown("### Menu")
if menu:
    for dish in menu:
        with st.container(border=True):
            st.markdown(f"**{dish['name']}**")
            st.write(f"NT$ {dish['price']} · Estimated {dish['calories']} kcal")
            st.caption(dish["description"])
else:
    st.info("No sample menu items are listed for this restaurant.")

st.caption("These are sample project records and coordinates, not verified live restaurant listings.")
