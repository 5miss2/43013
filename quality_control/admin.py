from django.contrib import admin
from .models import (
    QualityStandardCategory,
    QualityStandard,
    QualityCheckItem,
    QualityCheck,
    QualityCheckResult,
    QualityIssue,
)


class QualityStandardCategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "is_active", "created_at"]
    list_filter = ["is_active"]
    search_fields = ["name", "description"]
    ordering = ["name"]


class QualityCheckItemInline(admin.TabularInline):
    model = QualityCheckItem
    extra = 1
    fields = [
        "item_number",
        "name",
        "check_type",
        "judgment_type",
        "standard_description",
        "min_value",
        "max_value",
        "unit",
        "is_required",
        "order",
    ]
    ordering = ["order", "item_number"]


class QualityStandardAdmin(admin.ModelAdmin):
    list_display = [
        "dish",
        "name",
        "version",
        "category",
        "is_active",
        "created_at",
    ]
    list_filter = ["is_active", "category", "dish__category"]
    search_fields = [
        "dish__name",
        "name",
        "description",
    ]
    readonly_fields = ["created_at", "updated_at", "approved_at"]
    inlines = [QualityCheckItemInline]
    ordering = ["-created_at"]
    fieldsets = (
        (
            "基本信息",
            {
                "fields": (
                    "dish",
                    "category",
                    "version",
                    "name",
                    "description",
                )
            },
        ),
        (
            "审批信息",
            {
                "fields": (
                    "is_active",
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


class QualityCheckResultInline(admin.TabularInline):
    model = QualityCheckResult
    extra = 0
    fields = [
        "check_item",
        "result_value",
        "result_text",
        "is_pass",
        "score",
        "notes",
    ]
    readonly_fields = ["check_item"]


class QualityCheckAdmin(admin.ModelAdmin):
    list_display = [
        "check_number",
        "dish",
        "production_order",
        "batch_number",
        "checker",
        "status",
        "result",
        "overall_score",
        "created_at",
    ]
    list_filter = ["status", "result", "dish__category"]
    search_fields = [
        "check_number",
        "dish__name",
        "batch_number",
        "checker__username",
        "notes",
    ]
    readonly_fields = ["check_number", "created_at", "updated_at"]
    inlines = [QualityCheckResultInline]
    ordering = ["-created_at"]
    fieldsets = (
        (
            "基本信息",
            {
                "fields": (
                    "check_number",
                    "dish",
                    "production_order",
                    "quality_standard",
                    "batch_number",
                    "sample_quantity",
                )
            },
        ),
        (
            "检查信息",
            {
                "fields": (
                    "check_time",
                    "checker",
                )
            },
        ),
        (
            "结果信息",
            {
                "fields": (
                    "status",
                    "result",
                    "overall_score",
                )
            },
        ),
        (
            "处理信息",
            {
                "fields": (
                    "notes",
                    "corrective_action",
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


class QualityIssueAdmin(admin.ModelAdmin):
    list_display = [
        "issue_number",
        "dish",
        "title",
        "severity",
        "status",
        "reported_by",
        "assigned_to",
        "reported_at",
    ]
    list_filter = ["severity", "status", "dish__category"]
    search_fields = [
        "issue_number",
        "dish__name",
        "title",
        "description",
        "reported_by__username",
        "assigned_to__username",
    ]
    readonly_fields = ["issue_number", "reported_at", "created_at", "updated_at"]
    ordering = ["-created_at"]
    fieldsets = (
        (
            "基本信息",
            {
                "fields": (
                    "issue_number",
                    "quality_check",
                    "dish",
                    "title",
                    "description",
                )
            },
        ),
        (
            "严重程度",
            {
                "fields": (
                    "severity",
                )
            },
        ),
        (
            "分析与措施",
            {
                "fields": (
                    "root_cause",
                    "corrective_action",
                    "preventive_action",
                )
            },
        ),
        (
            "处理状态",
            {
                "fields": (
                    "status",
                )
            },
        ),
        (
            "人员信息",
            {
                "fields": (
                    "reported_by",
                    "assigned_to",
                )
            },
        ),
        (
            "时间信息",
            {
                "fields": (
                    "reported_at",
                    "resolved_at",
                    "closed_at",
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


admin.site.register(QualityStandardCategory, QualityStandardCategoryAdmin)
admin.site.register(QualityStandard, QualityStandardAdmin)
admin.site.register(QualityCheck, QualityCheckAdmin)
admin.site.register(QualityIssue, QualityIssueAdmin)
