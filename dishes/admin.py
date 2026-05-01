from django.contrib import admin
from .models import DishCategory, Dish


class DishCategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "parent", "is_active", "created_at"]
    list_filter = ["is_active", "parent"]
    search_fields = ["name", "description"]
    ordering = ["name"]


class DishAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "category",
        "difficulty",
        "estimated_time",
        "reference_price",
        "status",
        "created_at",
    ]
    list_filter = ["category", "difficulty", "status"]
    search_fields = ["name", "description"]
    readonly_fields = ["created_at", "updated_at"]
    ordering = ["-created_at"]
    fieldsets = (
        (
            "基本信息",
            {
                "fields": (
                    "name",
                    "category",
                    "description",
                    "image",
                )
            },
        ),
        (
            "制作信息",
            {
                "fields": (
                    "difficulty",
                    "estimated_time",
                )
            },
        ),
        (
            "定价与状态",
            {
                "fields": (
                    "reference_price",
                    "status",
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


admin.site.register(DishCategory, DishCategoryAdmin)
admin.site.register(Dish, DishAdmin)
