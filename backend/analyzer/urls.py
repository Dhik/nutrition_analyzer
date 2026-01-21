from django.urls import path
from .views import (
    RegisterView, LoginView, LogoutView, ProfileView, DashboardView,
    NutritionAnalysisView, RecipeGeneratorView, RecipeListView,
    ChatbotView, HealthLogView, StatisticsView, HealthCheckView
)

urlpatterns = [
    # Authentication
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/logout/', LogoutView.as_view(), name='logout'),
    
    # Profile & Dashboard
    path('profile/', ProfileView.as_view(), name='profile'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('statistics/', StatisticsView.as_view(), name='statistics'),
    
    # Nutrition Analysis
    path('analyze/', NutritionAnalysisView.as_view(), name='nutrition-analysis'),
    path('analyze/history/', NutritionAnalysisView.as_view(), name='analysis-history'),
    
    # Recipe Features
    path('recipe/generate/', RecipeGeneratorView.as_view(), name='generate-recipe'),
    path('recipe/list/', RecipeListView.as_view(), name='recipe-list'),
    path('recipe/delete/<int:recipe_id>/', RecipeListView.as_view(), name='delete-recipe'),
    
    # Chatbot
    path('chat/', ChatbotView.as_view(), name='chatbot'),
    path('chat/history/', ChatbotView.as_view(), name='chat-history'),
    
    # Health Logging
    path('health/log/', HealthLogView.as_view(), name='health-log'),
    path('health/history/', HealthLogView.as_view(), name='health-history'),
    
    # Utility
    path('health-check/', HealthCheckView.as_view(), name='health-check'),
]