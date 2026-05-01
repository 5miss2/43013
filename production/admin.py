from django.contrib import admin
from .models import (
    Workstation,
    PreparationStep,
    PreparationRequirement,
    CookingStep,
    ProductionOrder,
)


class WorkstationAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "type", "location", "is_active", "created_at"]
    list_filter = ["type", "is_active"]
    search_fields = ["name", "code", "location", "equipment", "description"]
    readonly_fields = ["created_at", "updated_at"]
    ordering = ["code", "name"]


class PreparationRequirementInline(admin.TabularInline):
    model = PreparationRequirement
    extra = 1
    fields = [
        "ingredient_name",
        "cut_type",
        "size_specification",
        "thickness",
        "shape_requirement",
        "notes",
        "image",
    ]


class PreparationStepAdmin(admin.ModelAdmin):
    list_display = [
        "recipe",
        "step_number",
        "name",
        "workstation",
        "estimated_time",
        "is_active",
        "created_at",
    ]
    list_filter = ["is_active", "workstation"]
    search_fields = [
        "recipe__dish__name",
        "name",
        "description",
        "key_points",
    ]
    readonly_fields = ["created_at", "updated_at"]
    inlines = [PreparationRequirementInline]
    ordering = ["recipe", "step_number"]
    fieldsets = (
        (
            "基本信息",
            {
                "fields": (
                    "recipe",
                    "step_number",
                    "name",
                    "description",
                )
            },
        ),
        (
            "工位与时间",
            {
                "fields": (
                    "workstation",
                    "estimated_time",
                )
            },
        ),
        (
            "操作详情",
            {
                "fields": (
                    "tools",
                    "key_points",
                    "image",
                )
            },
        ),
        (
            "状态",
            {
                "fields": (
                    "is_active",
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


class CookingStepAdmin(admin.ModelAdmin):
    list_display = [
        "recipe",
        "step_number",
        "name",
        "cooking_method",
        "workstation",
        "estimated_time",
        "is_active",
        "created_at",
    ]
    list_filter = ["cooking_method", "is_active", "workstation"]
    search_fields = [
        "recipe__dish__name",
        "name",
        "description",
        "key_points",
    ]
    readonly_fields = ["created_at", "updated_at"]
    ordering = ["recipe", "step_number"]
    fieldsets = (
        (
            "基本信息",
            {
                "fields": (
                    "recipe",
                    "step_number",
                    "name",
                    "description",
                    "cooking_method",
                )
            },
        ),
        (
            "工位与时间",
            {
                "fields": (
                    "workstation",
                    "estimated_time",
                )
            },
        ),
        (
            "烹饪参数",
            {
                "fields": (
                    "temperature",
                    "heat_level",
                    "stirring_requirement",
                    "seasoning_order",
                )
            },
        ),
        (
            "操作详情",
            {
                "fields": (
                    "key_points",
                    "doneness_indicator",
                    "image",
                )
            },
        ),
        (
            "状态",
            {
                "fields": (
                    "is_active",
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


class ProductionOrderAdmin(admin.ModelAdmin):
    list_display = [
        "order_number",
        "recipe",
        "planned_quantity",
        "actual_quantity",
        "operator",
        "workstation",
        "status",
        "created_at",
    ]
    list_filter = ["status", "workstation"]
    search_fields = [
        "order_number",
        "recipe__dish__name",
        "operator__username",
        "notes",
    ]
    readonly_fields = ["order_number", "created_at", "updated_at"]
    ordering = ["-created_at"]
    fieldsets = (
        (
            "基本信息",
            {
                "fields": (
                    "order_number",
                    "recipe",
                )
            },
        ),
        (
            "生产数量",
            {
                "fields": (
                    "planned_quantity",
                    "actual_quantity",
                )
            },
        ),
        (
            "计划时间",
            {
                "fields": (
                    "planned_start_time",
                    "planned_end_time",
                )
            },
        ),
        (
            "实际时间",
            {
                "fields": (
                    "actual_start_time",
                    "actual_end_time",
                )
            },
        ),
        (
            "人员与工位",
            {
                "fields": (
                    "operator",
                    "workstation",
                )
            },
        ),
        (
            "状态与备注",
            {
                "fields": (
                    "status",
                    "notes",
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


admin.site.register(Workstation, WorkstationAdmin)
admin.site.register(PreparationStep, PreparationStepAdmin)
admin.site.register(CookingStep, CookingStepAdmin)
admin.site.register(ProductionOrder, ProductionOrderAdmin)
