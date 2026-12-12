
import pandas as pd


# =====================================================
# FOODMIND AI - INTELLIGENT RECOMMENDATION ENGINE
# =====================================================

def recommend_foods(
    foods_df,
    budget=300,
    dietary_preferences=None,
    preferred_categories=None,
    nutrition_goal="No preference",
    user_ratings=None,
    top_n=None
):
    """
    Generate personalized food recommendations.

    Each eligible dish receives a score out of 100.

    Scoring:
        Budget compatibility:       25 points
        Preferred food category:   25 points
        Nutrition goal:             25 points
        User rating:                25 points

    Dietary preferences are treated as eligibility
    requirements rather than optional score bonuses.
    """

    # -------------------------------------------------
    # 1. VALIDATE INPUT
    # -------------------------------------------------

    required_columns = {
        "name",
        "category",
        "price",
        "calories",
        "diet"
    }

    missing_columns = required_columns - set(foods_df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required food columns: {sorted(missing_columns)}"
        )

    if budget <= 0:
        raise ValueError("Budget must be greater than zero.")

    if top_n is not None and top_n <= 0:
        raise ValueError("top_n must be greater than zero.")

    dietary_preferences = dietary_preferences or []
    preferred_categories = preferred_categories or []
    user_ratings = user_ratings or {}

    valid_goals = {
        "No preference",
        "Lower calorie",
        "Balanced",
        "High protein"
    }

    if nutrition_goal not in valid_goals:
        raise ValueError(
            f"Nutrition goal must be one of: {sorted(valid_goals)}"
        )

    # -------------------------------------------------
    # 2. PREPARE FOOD DATA
    # -------------------------------------------------

    recommendations = foods_df.copy()

    recommendations["price"] = pd.to_numeric(
        recommendations["price"],
        errors="coerce"
    )

    recommendations["calories"] = pd.to_numeric(
        recommendations["calories"],
        errors="coerce"
    )

    recommendations = recommendations.dropna(
        subset=["price", "calories"]
    )

    # -------------------------------------------------
    # 3. APPLY BUDGET FILTER
    # -------------------------------------------------

    recommendations = recommendations[
        recommendations["price"] <= budget
    ].copy()

    # -------------------------------------------------
    # 4. APPLY DIETARY REQUIREMENTS
    # -------------------------------------------------

    if dietary_preferences:

        def meets_dietary_requirements(food_diets):
            if not isinstance(food_diets, (list, tuple, set)):
                return False

            return all(
                preference in food_diets
                for preference in dietary_preferences
            )

        recommendations = recommendations[
            recommendations["diet"].apply(
                meets_dietary_requirements
            )
        ].copy()

    if recommendations.empty:
        recommendations["recommendation_score"] = pd.Series(
            dtype="float64"
        )
        recommendations["recommendation_reasons"] = pd.Series(
            dtype="object"
        )
        return recommendations

    # -------------------------------------------------
    # 5. CALCULATE BUDGET SCORE
    # -------------------------------------------------

    # Every dish within the user's budget receives
    # the full budget compatibility score.

    recommendations["budget_score"] = 25

    # -------------------------------------------------
    # 6. CALCULATE CATEGORY SCORE
    # -------------------------------------------------

    if preferred_categories:

        recommendations["category_score"] = (
            recommendations["category"].apply(
                lambda category: (
                    25 if category in preferred_categories else 0
                )
            )
        )

    else:
        recommendations["category_score"] = 15

    # -------------------------------------------------
    # 7. CALCULATE NUTRITION SCORE
    # -------------------------------------------------

    def calculate_nutrition_score(row):

        calories = row["calories"]
        category = str(row["category"]).lower()

        if nutrition_goal == "No preference":
            return 25

        if nutrition_goal == "Lower calorie":

            lowest = recommendations["calories"].min()
            highest = recommendations["calories"].max()

            if highest == lowest:
                return 25

            return 25 * (
                (highest - calories) / (highest - lowest)
            )

        if nutrition_goal == "Balanced":

            if category == "healthy":
                return 25

            return 15

        if nutrition_goal == "High protein":

            if "high protein" in category:
                return 25

            return 5

        return 15

    recommendations["nutrition_score"] = recommendations.apply(
        calculate_nutrition_score,
        axis=1
    )

    # -------------------------------------------------
    # 8. CALCULATE USER FEEDBACK SCORE
    # -------------------------------------------------

    def calculate_rating_score(food_name):

        rating = user_ratings.get(food_name)

        if rating is None:
            # Neutral score for dishes without feedback.
            return 15

        try:
            rating = float(rating)
        except (TypeError, ValueError):
            raise ValueError(
                f"Invalid rating for {food_name}."
            )

        if not 1 <= rating <= 5:
            raise ValueError(
                "User ratings must be between 1 and 5."
            )

        return (rating / 5) * 25

    recommendations["rating_score"] = (
        recommendations["name"].apply(
            calculate_rating_score
        )
    )

    # -------------------------------------------------
    # 9. CALCULATE FINAL RECOMMENDATION SCORE
    # -------------------------------------------------

    score_columns = [
        "budget_score",
        "category_score",
        "nutrition_score",
        "rating_score"
    ]

    recommendations["recommendation_score"] = (
        recommendations[score_columns].sum(axis=1)
    ).round(1)

    # -------------------------------------------------
    # 10. EXPLAIN EACH RECOMMENDATION
    # -------------------------------------------------

    def generate_reasons(row):

        reasons = []

        reasons.append(
            f"Within your NT$ {budget} budget"
        )

        if preferred_categories:
            if row["category"] in preferred_categories:
                reasons.append(
                    f"Matches your preferred {row['category']} category"
                )
        else:
            reasons.append(
                f"Available in the {row['category']} category"
            )

        if nutrition_goal == "Lower calorie":
            reasons.append(
                "Ranks favorably for estimated calories"
            )

        elif nutrition_goal == "Balanced":
            if str(row["category"]).lower() == "healthy":
                reasons.append(
                    "Matches your balanced-food preference"
                )

        elif nutrition_goal == "High protein":
            if "high protein" in str(row["category"]).lower():
                reasons.append(
                    "Matches your high-protein food preference"
                )

        if row["name"] in user_ratings:
            rating = user_ratings[row["name"]]
            reasons.append(
                f"Based on your previous {rating}/5 rating"
            )

        if dietary_preferences:
            reasons.append(
                "Matches your dietary requirements"
            )

        return reasons

    recommendations["recommendation_reasons"] = (
        recommendations.apply(
            generate_reasons,
            axis=1
        )
    )

    # -------------------------------------------------
    # 11. SORT RECOMMENDATIONS
    # -------------------------------------------------

    recommendations = recommendations.sort_values(
        by=["recommendation_score", "calories"],
        ascending=[False, True]
    ).reset_index(drop=True)

    # -------------------------------------------------
    # 12. RETURN TOP RECOMMENDATIONS
    # -------------------------------------------------

    if top_n is not None:
        recommendations = recommendations.head(top_n)

    return recommendations
