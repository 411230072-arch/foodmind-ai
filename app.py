
import streamlit as st
import pandas as pd

from foodmind.data_loader import restaurants, foods, df
from foodmind.recommendation.engine import recommend_foods

from foodmind.personalization.rating_storage import (
    initialize_database,
    get_food_ratings,
    save_food_rating,
)

from foodmind.personalization.preference_storage import (
    get_user_preferences,
    save_user_preferences,
)

from foodmind.personalization.auth import (
    initialize_auth_table,
    register_user,
    authenticate_user,
)


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="FoodMind AI",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# 2. DATABASE INITIALIZATION

initialize_database()
initialize_auth_table()


# =====================================================


# 3. PROFESSIONAL DESIGN
# =====================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background-color: #F7F5F0;
    color: #172B4D;
}

header[data-testid="stHeader"] {
    background-color: #F7F5F0;
}

section[data-testid="stSidebar"] {
    background-color: #101D35;
}

section[data-testid="stSidebar"] * {
    color: #F5F3ED;
}

section[data-testid="stSidebar"] .stCaption {
    color: #AAB7C9;
}

.sidebar-brand {
    padding: 12px 0 24px 0;
    border-bottom: 1px solid #34445D;
    margin-bottom: 24px;
}

.sidebar-brand h1 {
    color: #FF9B54;
    font-size: 27px;
    margin: 0;
    font-weight: 800;
}

.sidebar-brand p {
    color: #B8C6D8;
    font-size: 11px;
    letter-spacing: 2px;
    margin-top: 5px;
}

.main-title {
    color: #172B4D;
    font-size: 34px;
    font-weight: 800;
    margin-bottom: 4px;
}

.subtitle {
    color: #718096;
    font-size: 15px;
    margin-bottom: 25px;
}

.hero {
    background: linear-gradient(120deg, #172B4D, #263F64);
    padding: 32px;
    border-radius: 18px;
    margin-bottom: 25px;
}

.hero h2 {
    color: #FFFFFF;
    font-size: 29px;
    margin: 0 0 10px 0;
}

.hero p {
    color: #D7E0EB;
    font-size: 15px;
    margin: 0;
}

.section-title {
    color: #172B4D;
    font-size: 22px;
    font-weight: 700;
    margin-top: 20px;
    margin-bottom: 15px;
}

.food-card {
    background: #FFFFFF;
    padding: 16px;
    border-radius: 15px;
    border: 1px solid #E9E5DC;
    margin-bottom: 12px;
}

.food-card h3 {
    color: #172B4D;
    font-size: 19px;
    margin-bottom: 7px;
}

.food-card p {
    color: #718096;
    font-size: 13px;
}

.price {
    color: #F08A45;
    font-size: 20px;
    font-weight: 800;
}

.tag {
    display: inline-block;
    background: #FFF0E4;
    color: #C76A2E;
    border-radius: 20px;
    padding: 4px 10px;
    margin: 3px 3px 3px 0;
    font-size: 11px;
    font-weight: 600;
}

.info-box {
    background: #FFFFFF;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #E9E5DC;
}

.prototype {
    background: #FFF0E4;
    color: #A65C2E;
    padding: 12px 16px;
    border-radius: 10px;
    font-size: 12px;
    margin-bottom: 20px;
}

</style>
""", unsafe_allow_html=True)


# =====================================================


# =====================================================
# 4. ACCOUNT REGISTRATION AND LOGIN
# =====================================================

if "auth_user" not in st.session_state:
    st.session_state.auth_user = None

if "auth_message" not in st.session_state:
    st.session_state.auth_message = ""

if st.session_state.auth_user is None:

    st.markdown(
        '<div class="main-title">Welcome to FoodMind AI</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="subtitle">Sign in or create an account to access your personal food dashboard.</div>',
        unsafe_allow_html=True
    )

    login_tab, register_tab = st.tabs(["Login", "Create Account"])

    with login_tab:
        st.markdown("### Welcome back")
        with st.form("login_form"):
            login_username = st.text_input(
                "Username",
                placeholder="Enter your username"
            )
            login_password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )
            login_submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if login_submitted:
            user = authenticate_user(login_username, login_password)
            if user:
                st.session_state.auth_user = user
                st.rerun()
            else:
                st.error("Incorrect username or password.")

    with register_tab:
        st.markdown("### Create your FoodMind account")
        with st.form("register_form"):
            register_username_input = st.text_input(
                "Choose a username",
                placeholder="At least 3 characters"
            )
            register_password_input = st.text_input(
                "Create a password",
                type="password",
                placeholder="At least 8 characters"
            )
            confirm_password_input = st.text_input(
                "Confirm password",
                type="password",
                placeholder="Enter your password again"
            )
            register_submitted = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

        if register_submitted:
            if register_password_input != confirm_password_input:
                st.error("The passwords do not match.")
            else:
                try:
                    new_user = register_user(
                        register_username_input,
                        register_password_input
                    )
                    st.session_state.auth_user = new_user
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))

    st.divider()
    st.caption(
        "FoodMind AI account access is a prototype. "
        "Use a unique password and do not reuse a sensitive password."
    )
    st.stop()


# =====================================================
# 5. LOAD DATA FOR THE LOGGED-IN USER
# =====================================================

current_user_id = st.session_state.auth_user["user_id"]
current_username = st.session_state.auth_user["username"]

if "food_ratings" not in st.session_state:
    st.session_state.food_ratings = get_food_ratings(
        user_id=current_user_id
    )

if "rating_message" not in st.session_state:
    st.session_state.rating_message = ""

if "preference_message" not in st.session_state:
    st.session_state.preference_message = ""

# Load preferences separately for each authenticated account.
# This also repairs missing session-state keys from older app sessions.
preference_keys = {
    "location_input": ("location", "Hualien City, Taiwan"),
    "budget_input": ("budget", 500),
    "dietary_input": ("dietary_preferences", []),
    "categories_input": ("preferred_categories", []),
    "nutrition_input": ("nutrition_goal", "No preference"),
}

if st.session_state.get("preferences_loaded_for_user") != current_user_id:
    saved_preferences = get_user_preferences(user_id=current_user_id)

    for session_key, (database_key, default_value) in preference_keys.items():
        st.session_state[session_key] = saved_preferences.get(
            database_key, default_value
        )

    st.session_state.preferences_loaded_for_user = current_user_id

else:
    # Safety check for keys missing from an existing Streamlit session.
    missing_preference_keys = [
        session_key
        for session_key in preference_keys
        if session_key not in st.session_state
    ]

    if missing_preference_keys:
        saved_preferences = get_user_preferences(user_id=current_user_id)

        for session_key in missing_preference_keys:
            database_key, default_value = preference_keys[session_key]
            st.session_state[session_key] = saved_preferences.get(
                database_key, default_value
            )


# =====================================================
# 6. SIDEBAR

# =====================================================

with st.sidebar:

    st.markdown("""
    <div class="sidebar-brand">
        <h1>🍽️ FoodMind AI</h1>
        <p>DISCOVER BETTER FOOD</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"**Signed in as:** {current_username}")

    if st.button("Logout", use_container_width=True):
        st.session_state.auth_user = None

        for state_key in [
            "food_ratings",
            "rating_message",
            "preference_message",
            "preferences_loaded_for_user",
            "location_input",
            "budget_input",
            "dietary_input",
            "categories_input",
            "nutrition_input",
        ]:
            st.session_state.pop(state_key, None)

        st.rerun()

    st.divider()

    st.markdown("### Navigation")

    selected_page = st.radio(
        "Explore",
        [
            "Home Dashboard",
            "Food Recommendations",
            "Restaurant Discovery",
            "Nutrition Overview",
            "My Preferences"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    # -------------------------------------------------
    # LOCATION
    # -------------------------------------------------

    st.markdown("### 📍 Your Location")

    location = st.text_input(
        "Location",
        key="location_input"
    )

    # -------------------------------------------------
    # BUDGET
    # -------------------------------------------------

    st.markdown("### 💰 Your Budget")

    budget = st.slider(
        "Maximum meal price (NT$)",
        min_value=50,
        max_value=1000,
        step=50,
        key="budget_input"
    )

    st.divider()

    # -------------------------------------------------
    # DIETARY PREFERENCES
    # -------------------------------------------------

    st.markdown("### 🥗 Dietary Preferences")

    dietary_preferences = st.multiselect(
        "Choose your dietary requirements",
        [
            "Vegetarian",
            "Vegan",
            "Gluten-free",
            "Halal"
        ],
        key="dietary_input"
    )

    # -------------------------------------------------
    # FAVORITE CATEGORIES
    # -------------------------------------------------

    st.markdown("### 🍱 Favorite Food Categories")

    available_categories = sorted(
        df["category"].dropna().unique().tolist()
    )

    # Keep only categories that exist in the current menu.
    st.session_state.categories_input = [
        category
        for category in st.session_state.categories_input
        if category in available_categories
    ]

    preferred_categories = st.multiselect(
        "What types of food do you enjoy?",
        available_categories,
        key="categories_input"
    )

    # -------------------------------------------------
    # NUTRITION GOAL
    # -------------------------------------------------

    st.markdown("### 🎯 Nutrition Goal")

    nutrition_options = [
        "No preference",
        "Lower calorie",
        "Balanced",
        "High protein"
    ]

    if st.session_state.nutrition_input not in nutrition_options:
        st.session_state.nutrition_input = "No preference"

    nutrition_goal = st.selectbox(
        "Choose your nutrition goal",
        nutrition_options,
        key="nutrition_input"
    )

    # -------------------------------------------------
    # SAVE USER PREFERENCES
    # -------------------------------------------------

    st.divider()

    st.markdown("### 💾 Save Your Preferences")

    if st.button(
        "Save My Preferences",
        use_container_width=True
    ):

        try:

            save_user_preferences(
                user_id=current_user_id,
                location=location,
                budget=budget,
                dietary_preferences=dietary_preferences,
                preferred_categories=preferred_categories,
                nutrition_goal=nutrition_goal
            )

            st.session_state.preference_message = (
                "Your preferences have been saved permanently!"
            )

        except Exception as error:

            st.error(f"Could not save preferences: {error}")

    if st.session_state.preference_message:
        st.success(st.session_state.preference_message)

    st.caption(
        "Your preferences will be available "
        "when you reopen FoodMind AI."
    )

    # -------------------------------------------------
    # USER FOOD RATINGS
    # -------------------------------------------------

    st.divider()

    st.markdown("### ⭐ Rate Your Food Experience")

    food_names = [
        food["name"] for food in foods
    ]

    selected_food = st.selectbox(
        "Select a dish",
        food_names
    )

    existing_rating = st.session_state.food_ratings.get(
        selected_food,
        5
    )

    food_rating = st.slider(
        "Your rating",
        min_value=1,
        max_value=5,
        value=existing_rating,
        help="1 = Dislike, 5 = Love it",
        key=f"rating_slider_{selected_food}"
    )

    if st.button(
        "Save My Rating",
        use_container_width=True
    ):

        try:

            save_food_rating(
                user_id=current_user_id,
                food_name=selected_food,
                rating=food_rating
            )

            st.session_state.food_ratings = get_food_ratings(
                user_id=current_user_id
            )

            st.session_state.rating_message = (
                f"Your rating for {selected_food} "
                f"was saved permanently!"
            )

        except Exception as error:

            st.error(f"Could not save rating: {error}")

    if st.session_state.rating_message:
        st.success(st.session_state.rating_message)

    if st.session_state.food_ratings:

        st.caption(
            f"You have rated "
            f"{len(st.session_state.food_ratings)} dishes."
        )

    st.divider()

    st.markdown("### 💡 FoodMind Tip")

    st.caption(
        "Your ratings and preferences help "
        "FoodMind AI personalize your recommendations."
    )

    st.caption("FoodMind AI | Version 2.2")


# =====================================================
# 5. INTELLIGENT RECOMMENDATION ENGINE
# =====================================================

recommendations = recommend_foods(
    foods_df=df,
    budget=budget,
    dietary_preferences=dietary_preferences,
    preferred_categories=preferred_categories,
    nutrition_goal=nutrition_goal,
    user_ratings=st.session_state.food_ratings,
    top_n=6
)


# =====================================================
# 6. DASHBOARD HEADER
# =====================================================

st.markdown(
    '<div class="main-title">Your Personal Food Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    f'<div class="subtitle">Discover better meals in {location}.</div>',
    unsafe_allow_html=True
)

st.markdown("""
<div class="prototype">
    Prototype notice: Restaurants and dishes are sample listings.
    Prices and calories are estimates. Dietary information
    has not been independently verified.
</div>
""", unsafe_allow_html=True)


# =====================================================
# 7. WELCOME BANNER
# =====================================================

st.markdown("""
<div class="hero">
    <h2>Discover better food.</h2>
    <p>
        Find your perfect meal. Explore restaurants.
        Eat smarter with FoodMind AI.
    </p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# 8. DASHBOARD METRICS
# =====================================================

st.markdown(
    '<div class="section-title">Your personalized overview</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total menu dishes", len(df))

with col2:
    st.metric("Matching dishes", len(recommendations))

with col3:
    st.metric("Your budget", f"NT$ {budget}")

with col4:
    st.metric("Dietary filters", len(dietary_preferences))


# =====================================================
# 9. INTELLIGENT FOOD RECOMMENDATIONS
# =====================================================

st.markdown(
    '<div class="section-title">🤖 Intelligent Recommendations</div>',
    unsafe_allow_html=True
)

st.caption(
    "FoodMind AI ranks meals using your budget, "
    "food preferences, nutrition goal and ratings."
)

if not recommendations.empty:

    food_rows = list(recommendations.iterrows())

    for start in range(0, len(food_rows), 2):

        columns = st.columns(2)

        for column, item in zip(
            columns,
            food_rows[start:start + 2]
        ):

            _, food = item

            restaurant = restaurants[food["restaurant_id"]]

            with column:

                st.markdown(
                    '<div class="food-card">',
                    unsafe_allow_html=True
                )

                st.image(
                    food["image"],
                    use_container_width=True
                )

                st.markdown(
                    f'<h3>{food["name"]}</h3>',
                    unsafe_allow_html=True
                )

                st.write(food["description"])

                st.markdown(
                    f'<div class="price">NT$ {food["price"]}</div>',
                    unsafe_allow_html=True
                )

                st.caption(
                    f'🔥 {food["calories"]} estimated kcal'
                )

                st.caption(
                    f'📍 {restaurant["name"]}'
                )

                score = float(food["recommendation_score"])

                st.markdown("**Personalized recommendation score**")

                st.progress(
                    min(max(score / 100, 0.0), 1.0)
                )

                st.markdown(
                    f"**{score:.1f} / 100**"
                )

                tags = "".join(
                    f'<span class="tag">{diet}</span>'
                    for diet in food["diet"]
                )

                st.markdown(
                    tags,
                    unsafe_allow_html=True
                )

                with st.expander("Why is this recommended?"):

                    for reason in food["recommendation_reasons"]:
                        st.write(f"✓ {reason}")

                st.markdown(
                    '</div>',
                    unsafe_allow_html=True
                )

else:

    st.warning(
        "No dishes match your current requirements. "
        "Try increasing your budget or changing your filters."
    )


# =====================================================
# 10. RESTAURANT DISCOVERY
# =====================================================

st.markdown(
    '<div class="section-title">📍 Restaurant Discovery</div>',
    unsafe_allow_html=True
)

restaurant_columns = st.columns(2)

for index, (restaurant_id, restaurant) in enumerate(
    restaurants.items()
):

    with restaurant_columns[index % 2]:

        st.markdown(
            f"""
            <div class="info-box">
                <h3 style="color:#172B4D;">
                    {restaurant["name"]}
                </h3>
                <p style="color:#F08A45;font-weight:700;">
                    {restaurant["cuisine"]}
                </p>
                <p style="color:#718096;">
                    📍 {restaurant["location"]}
                </p>
                <p style="color:#718096;">
                    {restaurant["description"]}
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.write("")


# =====================================================
# 11. RESTAURANT MAP
# =====================================================

st.markdown(
    '<div class="section-title">🗺️ Restaurant Map</div>',
    unsafe_allow_html=True
)

map_data = pd.DataFrame([
    {
        "latitude": restaurant["latitude"],
        "longitude": restaurant["longitude"]
    }
    for restaurant in restaurants.values()
])

st.map(
    map_data,
    latitude="latitude",
    longitude="longitude",
    use_container_width=True
)

st.caption(
    "Map locations are demonstration coordinates, "
    "not verified restaurant addresses."
)


# =====================================================
# 12. NUTRITION OVERVIEW
# =====================================================

st.markdown(
    '<div class="section-title">📊 Nutrition Overview</div>',
    unsafe_allow_html=True
)

if not recommendations.empty:

    average_calories = recommendations["calories"].mean()

    lowest_calorie = recommendations.loc[
        recommendations["calories"].idxmin()
    ]

    nutrition_col1, nutrition_col2 = st.columns(2)

    with nutrition_col1:

        st.metric(
            "Average estimated calories",
            f"{average_calories:.0f} kcal"
        )

    with nutrition_col2:

        st.metric(
            "Lowest calorie dish",
            f'{lowest_calorie["calories"]} kcal',
            lowest_calorie["name"]
        )

    st.markdown("#### Estimated calories by recommended dish")

    chart_data = recommendations[
        ["name", "calories"]
    ].set_index("name")

    st.bar_chart(
        chart_data,
        y="calories"
    )

else:

    st.info(
        "Nutrition analysis will appear when matching dishes are available."
    )


# =====================================================
# 13. USER PROFILE
# =====================================================

st.markdown(
    '<div class="section-title">👤 Your Food Profile</div>',
    unsafe_allow_html=True
)

profile_col1, profile_col2 = st.columns(2)

with profile_col1:

    st.markdown(
        '<div class="info-box">',
        unsafe_allow_html=True
    )

    st.markdown("**Your favorite categories**")

    if preferred_categories:

        for category in preferred_categories:
            st.write(f"✓ {category}")

    else:

        st.write("No favorite categories selected yet.")

    st.markdown("**Your dietary requirements**")

    if dietary_preferences:

        for preference in dietary_preferences:
            st.write(f"✓ {preference}")

    else:

        st.write("No dietary requirements selected.")

    st.markdown("**Your nutrition goal**")
    st.write(nutrition_goal)

    st.markdown("**Your location**")
    st.write(location)

    st.markdown("**Your budget**")
    st.write(f"NT$ {budget}")

    st.markdown('</div>', unsafe_allow_html=True)


with profile_col2:

    st.markdown(
        '<div class="info-box">',
        unsafe_allow_html=True
    )

    st.markdown("**Your saved food ratings**")

    if st.session_state.food_ratings:

        for name, rating in st.session_state.food_ratings.items():
            st.write(f"⭐ {name}: {rating}/5")

    else:

        st.write("You have not rated any dishes yet.")

    st.markdown('</div>', unsafe_allow_html=True)


# =====================================================
# 14. FOOTER
# =====================================================

st.divider()

st.markdown(
    """
    <div style="text-align:center;padding:20px;color:#8793A5;">
        <strong style="color:#172B4D;">FoodMind AI</strong><br>
        Your Personal Food Discovery Platform<br>
        <small>Discover better food. Eat smarter.</small>
    </div>
    """,
    unsafe_allow_html=True
)
