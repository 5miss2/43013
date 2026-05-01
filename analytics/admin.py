from django.contrib import admin
from .models import (
    YieldStatistics,
    YieldDetail,
    CostAnalysis,
    CostDetail,
    ProductionStatistics,
    CostTrend,
)


class YieldDetailInline(admin.TabularInline):
    model = YieldDetail
    extra = 0
    fields = [
        "ingredient_name",
        "planned_quantity",
        "actual_quantity",
        "unit",
        "usage_variance",
        "usage_variance_percent",
        "notes",
    ]
    readonly_fields = ["ingredient_name", "planned_quantity", "actual_quantity", "unit", "usage_variance", "usage_variance_percent"]


class YieldStatisticsAdmin(admin.ModelAdmin):
    list_display = [
        "production_order",
        "dish",
        "planned_quantity",
        "actual_quantity",
        "theoretical_yield",
        "actual_yield",
        "yield_variance",
        "created_at",
    ]
    list_filter = ["dish__category"]
    search_fields = [
        "production_order__order_number",
        "dish__name",
        "waste_reason",
        "notes",
    ]
    readonly_fields = ["created_at", "updated_at"]
    inlines = [YieldDetailInline]
    ordering = ["-created_at"]
    fieldsets = (
        (
            "基本信息",
            {
                "fields": (
                    "production_order",
                    "dish",
                    "recipe",
                )
            },
        ),
        (
            "产量信息",
            {
                "fields": (
                    "planned_quantity",
                    "actual_quantity",
                )
            },
        ),
        (
            "出品率信息",
            {
                "fields": (
                    "theoretical_yield",
                    "actual_yield",
                    "yield_variance",
                )
            },
        ),
        (
            "重量信息",
            {
                "fields": (
                    "raw_material_usage",
                    "finished_product_weight",
                    "waste_weight",
                )
            },
        ),
        (
            "分析信息",
            {
                "fields": (
                    "waste_reason",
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


class CostDetailInline(admin.TabularInline):
    model = CostDetail
    extra = 0
    fields = [
        "category",
        "item_name",
        "quantity",
        "unit",
        "unit_price",
        "total_amount",
        "cost_percentage",
        "notes",
    ]


class CostAnalysisAdmin(admin.ModelAdmin):
    list_display = [
        "dish",
        "analysis_date",
        "version",
        "total_material_cost",
        "total_cost",
        "unit_cost",
        "reference_price",
        "gross_profit",
        "gross_profit_margin",
        "is_active",
    ]
    list_filter = ["is_active", "dish__category"]
    search_fields = [
        "dish__name",
        "cost_trend",
        "cost_reduction_suggestions",
        "notes",
    ]
    readonly_fields = ["created_at", "updated_at"]
    inlines = [CostDetailInline]
    ordering = ["-analysis_date", "-created_at"]
    fieldsets = (
        (
            "基本信息",
            {
                "fields": (
                    "dish",
                    "recipe",
                    "analysis_date",
                    "version",
                )
            },
        ),
        (
            "成本信息",
            {
                "fields": (
                    "total_material_cost",
                    "labor_cost",
                    "energy_cost",
                    "packaging_cost",
                    "overhead_cost",
                    "total_cost",
                    "unit_cost",
                )
            },
        ),
        (
            "利润信息",
            {
                "fields": (
                    "reference_price",
                    "gross_profit",
                    "gross_profit_margin",
                )
            },
        ),
        (
            "分析信息",
            {
                "fields": (
                    "cost_trend",
                    "cost_reduction_suggestions",
                    "notes",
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


class ProductionStatisticsAdmin(admin.ModelAdmin):
    list_display = [
        "period_type",
        "start_date",
        "end_date",
        "total_orders",
        "completed_orders",
        "total_quantity",
        "average_yield",
        "pass_rate",
        "total_material_cost",
        "total_production_cost",
        "created_at",
    ]
    list_filter = ["period_type"]
    search_fields = ["notes"]
    readonly_fields = ["created_at", "updated_at"]
    ordering = ["-end_date", "-created_at"]
    fieldsets = (
        (
            "统计周期",
            {
                "fields": (
                    "period_type",
                    "start_date",
                    "end_date",
                )
            },
        ),
        (
            "生产数据",
            {
                "fields": (
                    "total_orders",
                    "completed_orders",
                    "total_quantity",
                )
            },
        ),
        (
            "质量数据",
            {
                "fields": (
                    "average_yield",
                    "pass_rate",
                )
            },
        ),
        (
            "成本数据",
            {
                "fields": (
                    "total_material_cost",
                    "total_production_cost",
                )
            },
        ),
        (
            "备注",
            {
                "fields": (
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


class CostTrendAdmin(admin.ModelAdmin):
    list_display = [
        "dish",
        "trend_date",
        "total_cost",
        "unit_cost",
        "material_cost",
        "labor_cost",
        "gross_profit_margin",
        "change_from_previous",
    ]
    list_filter = ["dish__category"]
    search_fields = ["dish__name", "notes"]
    readonly_fields = ["created_at", "updated_at"]
    ordering = ["dish", "-trend_date"]
    fieldsets = (
        (
            "基本信息",
            {
                "fields": (
                    "dish",
                    "trend_date",
                )
            },
        ),
        (
            "成本数据",
            {
                "fields": (
                    "total_cost",
                    "unit_cost",
                    "material_cost",
                    "labor_cost",
                )
            },
        ),
        (
            "利润数据",
            {
                "fields": (
                    "gross_profit_margin",
                    "change_from_previous",
                )
            },
        ),
        (
            "备注",
            {
                "fields": (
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


admin.site.register(YieldStatistics, YieldStatisticsAdmin)
admin.site.register(CostAnalysis, CostAnalysisAdmin)
admin.site.register(ProductionStatistics, ProductionStatisticsAdmin)
admin.site.register(CostTrend, CostTrendAdmin)
