from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile, NutritionAnalysis, Recipe, ChatMessage, HealthLog

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password_confirm']
    
    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Password tidak cocok")
        return data
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user

class UserProfileSerializer(serializers.ModelSerializer):
    usia = serializers.ReadOnlyField()
    bmi = serializers.ReadOnlyField()
    status_gula_darah = serializers.ReadOnlyField()
    
    class Meta:
        model = UserProfile
        exclude = ['user']

class NutritionAnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = NutritionAnalysis
        exclude = ['user']

class RecipeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recipe
        exclude = ['user']

class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        exclude = ['user']

class HealthLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = HealthLog
        exclude = ['user']

class UserDashboardSerializer(serializers.Serializer):
    profile = UserProfileSerializer()
    recent_analyses = NutritionAnalysisSerializer(many=True)
    recent_recipes = RecipeSerializer(many=True)
    health_stats = serializers.DictField()