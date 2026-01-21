from django.contrib import admin
from .models import NutritionAnalysis

@admin.register(NutritionAnalysis)
class NutritionAnalysisAdmin(admin.ModelAdmin):
    list_display = ['id', 'created_at', 'user', 'has_analysis']
    list_filter = ['created_at']
    readonly_fields = ['extracted_text', 'nutrition_analysis', 'insights', 'created_at']
    
    def has_analysis(self, obj):
        return bool(obj.nutrition_analysis)
    has_analysis.boolean = True
    has_analysis.short_description = 'Has Analysis'