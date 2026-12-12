
import pandas as pd

# =====================================================
# 1. RESTAURANT DATABASE
# =====================================================

restaurants = {
    "R001": {
        "name": "Green Garden Kitchen",
        "cuisine": "Healthy and Vegetarian",
        "location": "Hualien City, Taiwan",
        "latitude": 23.9915,
        "longitude": 121.6065,
        "description": "Healthy meals made with fresh vegetables and grains."
    },
    "R002": {
        "name": "Fit Grill Kitchen",
        "cuisine": "High Protein",
        "location": "Hualien City, Taiwan",
        "latitude": 23.9960,
        "longitude": 121.6120,
        "description": "Grilled meals and protein-rich food options."
    },
    "R003": {
        "name": "Noodle House",
        "cuisine": "Traditional Asian",
        "location": "Hualien City, Taiwan",
        "latitude": 23.9870,
        "longitude": 121.6150,
        "description": "Traditional noodle dishes and comforting meals."
    },
    "R004": {
        "name": "Oven and Garden",
        "cuisine": "Pizza and Italian",
        "location": "Hualien City, Taiwan",
        "latitude": 23.9940,
        "longitude": 121.6200,
        "description": "Pizza and freshly prepared comfort food."
    }
}

# =====================================================
# 2. FOOD DATABASE
# =====================================================

foods = [
    {
        "name": "Buddha Bowl",
        "category": "Healthy",
        "price": 180,
        "calories": 480,
        "diet": ["Vegetarian", "Vegan", "Gluten-free"],
        "description": "A colorful bowl with vegetables, grains and tofu.",
        "restaurant_id": "R001",
        "image": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=800"
    },
    {
        "name": "Grilled Chicken Rice",
        "category": "High Protein",
        "price": 220,
        "calories": 620,
        "diet": ["Halal", "Gluten-free"],
        "description": "Grilled chicken served with rice and vegetables.",
        "restaurant_id": "R002",
        "image": "https://images.unsplash.com/photo-1532550907401-a500c9a57435?w=800"
    },
    {
        "name": "Tofu Stir-fry",
        "category": "Healthy",
        "price": 160,
        "calories": 430,
        "diet": ["Vegetarian", "Vegan", "Gluten-free"],
        "description": "Stir-fried tofu with fresh seasonal vegetables.",
        "restaurant_id": "R001",
        "image": "https://images.unsplash.com/photo-1547592180-85f173990554?w=800"
    },
    {
        "name": "Salmon Quinoa Bowl",
        "category": "High Protein",
        "price": 320,
        "calories": 560,
        "diet": ["Gluten-free"],
        "description": "Salmon served with quinoa and fresh greens.",
        "restaurant_id": "R002",
        "image": "https://images.unsplash.com/photo-1467003909585-2f8a72700288?w=800"
    },
    {
        "name": "Beef Noodle Soup",
        "category": "Traditional",
        "price": 240,
        "calories": 650,
        "diet": ["Halal"],
        "description": "A comforting bowl of beef noodles.",
        "restaurant_id": "R003",
        "image": "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=800"
    },
    {
        "name": "Vegetable Pizza",
        "category": "Comfort Food",
        "price": 200,
        "calories": 700,
        "diet": ["Vegetarian"],
        "description": "Pizza topped with fresh vegetables and cheese.",
        "restaurant_id": "R004",
        "image": "https://images.unsplash.com/photo-1579751626657-72bc17010498?w=800"
    }
]

# =====================================================
# 3. CONVERT FOOD DATA INTO A DATAFRAME
# =====================================================

df = pd.DataFrame(foods)
