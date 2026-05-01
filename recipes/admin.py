from django.contrib import admin
from .models import (
    IngredientCategory,
    Ingredient,
    Recipe,
    RecipeIngredient,
)


class IngredientCategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "is_active", "created_at"]
    list_filter = ["is_active"]
    search_fields = ["name", "description"]
    ordering = ["name"]


class IngredientAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "category",
        "unit",
        "unit_price",
        "supplier",
        "is_active",
        "created_at",
    ]
    list_filter = ["category", "unit", "is_active"]
    search_fields = ["name", "supplier", "description"]
    readonly_fields = ["created_at", "updated_at"]
    ordering = ["name"]


class RecipeIngredientInline(admin.TabularInline):
    model = RecipeIngredient
    extra = 1
    fields = [
        "ingredient",
        "quantity",
        "unit",
        "tolerance_min",
        "tolerance_max",
        "preparation_notes",
        "order",
    ]
    ordering = ["order", "id"]


class RecipeAdmin(admin.ModelAdmin):
    list_display = [
        "dish",
        "version",
        "preparation_time",
        "cooking_time",
        "servings",
        "status",
        "created_at",
    ]
    list_filter = ["status", "dish__category"]
    search_fields = ["dish__name", "description", "notes"]
    readonly_fields = ["created_at", "updated_at", "approved_at"]
    inlines = [RecipeIngredientInline]
    ordering = ["-created_at"]
    fieldsets = (
        (
            "基本信息",
            {
                "fields": (
                    "dish",
                    "version",
                    "description",
                )
            },
        ),
        (
            "时间信息",
            {
                "fields": (
                    "preparation_time",
                    "cooking_time",
                    "servings",
                )
            },
        ),
        (
            "状态与审批",
            {
                "fields": (
                    "status",
                    "notes",
                    "approved_at",
                    "approved_by",
                )
            },
        ),
        (
            "系统信息",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                ),
                "classes": ("collapse",),
            },
        ),
    )


admin.site.register(IngredientCategory, IngredientCategoryAdmin)
admin.site.register(Ingredient, IngredientAdmin)
admin.site.register(Recipe, RecipeAdmin)
