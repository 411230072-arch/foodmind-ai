import streamlit as st
from foodmind.data_loader import foods, df

st.title("🥗 Nutrition Analysis")
st.caption("Review estimated calories and nutrition information for the sample dishes.")

if not st.session_state.get("auth_user"):
    st.warning("Please log in from the main page first.")
    st.stop()

names = [food["name"] for food in foods]
selected_name = st.selectbox("Select a dish", names)
selected = next(food for food in foods if food["name"] == selected_name)

a, b, c = st.columns(3)
a.metric("Estimated calories", f"{selected['calories']} kcal")
b.metric("Price", f"NT$ {selected['price']}")
c.metric("Category", selected["category"])

st.subheader(selected["name"])
if selected.get("image"):
    st.image(selected["image"], width=420)
st.write(selected["description"])
st.write("**Dietary labels:** " + ", ".join(selected.get("diet", [])))

st.divider()
st.subheader("Compare all sample dishes")
st.bar_chart(df[["name", "calories"]].set_index("name"))

average = float(df["calories"].mean())
lowest = df.loc[df["calories"].idxmin()]
highest = df.loc[df["calories"].idxmax()]
x, y, z = st.columns(3)
x.metric("Average calories", f"{average:.0f} kcal")
y.metric("Lowest-calorie dish", f"{int(lowest['calories'])} kcal", str(lowest["name"]))
z.metric("Highest-calorie dish", f"{int(highest['calories'])} kcal", str(highest["name"]))

st.caption("Nutrition values are estimates from the project's sample dataset, not verified nutrition facts.")
