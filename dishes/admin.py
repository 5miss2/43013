from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count
from .models import DishCategory, Dish


class DishCategoryInline(admin.TabularInline):
    model = DishCategory
    fk_name = "parent"
    extra = 0
    fields = [
        "name",
        "code",
        "category_type",
        "sort_order",
        "is_active",
    ]
    readonly_fields = ["code"]
    verbose_name = "子分类"
    verbose_name_plural = "子分类列表"


class DishCategoryAdmin(admin.ModelAdmin):
    list_display = [
        "display_name",
        "code",
        "category_type",
        "level_display",
        "parent",
        "children_count_display",
        "dishes_count_display",
        "sort_order",
        "is_active",
        "is_featured",
        "created_at",
    ]
    list_filter = [
        "category_type",
        "level",
        "is_active",
        "is_featured",
        "is_leaf",
        ("parent", admin.RelatedOnlyFieldListFilter),
    ]
    search_fields = [
        "name",
        "code",
        "description",
        "seo_title",
        "seo_keywords",
        "seo_description",
    ]
    readonly_fields = [
        "code",
        "slug",
        "level",
        "children_count_display",
        "dishes_count_display",
        "created_at",
        "updated_at",
    ]
    list_display_links = ["display_name"]
    ordering = ["category_type", "sort_order", "name"]
    actions = [
        "activate_categories",
        "deactivate_categories",
        "mark_as_featured",
        "mark_as_leaf",
    ]
    inlines = [DishCategoryInline]
    save_on_top = True
    list_per_page = 50

    fieldsets = (
        (
            "基本信息",
            {
                "fields": (
                    "name",
                    "code",
                    "slug",
                    "category_type",
                    "parent",
                    "level",
                    "sort_order",
                )
            },
        ),
        (
            "展示信息",
            {
                "fields": (
                    "description",
                    "icon",
                    "image",
                )
            },
        ),
        (
            "状态设置",
            {
                "fields": (
                    "is_active",
                    "is_featured",
                    "is_leaf",
                )
            },
        ),
        (
            "SEO优化",
            {
                "fields": (
                    "seo_title",
                    "seo_keywords",
                    "seo_description",
                ),
                "classes": ("collapse",),
            },
        ),
        (
            "统计信息",
            {
                "fields": (
                    "children_count_display",
                    "dishes_count_display",
                ),
                "classes": ("collapse",),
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

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.select_related("parent").annotate(
            children_count=Count("children", distinct=True),
            dishes_count=Count("dishes", distinct=True),
        )

    def display_name(self, obj):
        indent = "&nbsp;&nbsp;&nbsp;&nbsp;" * (obj.level - 1)
        if obj.has_children():
            icon = "📁"
        else:
            icon = "📄"
        return format_html(f"{indent}{icon} {obj.name}")

    display_name.short_description = "分类名称"
    display_name.admin_order_field = "name"

    def level_display(self, obj):
        level_colors = {
            1: "badge-primary",
            2: "badge-success",
            3: "badge-info",
            4: "badge-warning",
            5: "badge-danger",
        }
        color_class = level_colors.get(obj.level, "badge-secondary")
        return format_html(
            f'<span class="badge {color_class}">第 {obj.level} 级</span>'
        )

    level_display.short_description = "层级"
    level_display.admin_order_field = "level"

    def children_count_display(self, obj):
        count = getattr(obj, "children_count", obj.get_children_count())
        if count > 0:
            return format_html(
                f'<span class="badge badge-success">{count} 个</span>'
            )
        return format_html('<span class="badge badge-secondary">0 个</span>')

    children_count_display.short_description = "子分类数"

    def dishes_count_display(self, obj):
        count = getattr(obj, "dishes_count", obj.get_dishes_count())
        if count > 0:
            return format_html(
                f'<span class="badge badge-info">{count} 道</span>'
            )
        return format_html('<span class="badge badge-secondary">0 道</span>')

    dishes_count_display.short_description = "菜品数"

    @admin.action(description="启用选中的分类")
    def activate_categories(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f"成功启用 {updated} 个分类")

    @admin.action(description="停用选中的分类")
    def deactivate_categories(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f"成功停用 {updated} 个分类")

    @admin.action(description="标记为推荐分类")
    def mark_as_featured(self, request, queryset):
        updated = queryset.update(is_featured=True)
        self.message_user(request, f"成功标记 {updated} 个分类为推荐")

    @admin.action(description="标记为叶子节点")
    def mark_as_leaf(self, request, queryset):
        updated = queryset.update(is_leaf=True)
        self.message_user(request, f"成功标记 {updated} 个分类为叶子节点")

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)

        if "parent" in form.base_fields:
            parent_field = form.base_fields["parent"]
            if obj:
                parent_field.queryset = parent_field.queryset.exclude(
                    id=obj.id
                ).exclude(children__id=obj.id)
            else:
                parent_field.queryset = parent_field.queryset.filter(is_leaf=False)

        return form


class DishAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "category",
        "difficulty_display",
        "estimated_time",
        "reference_price",
        "status_display",
        "created_at",
    ]
    list_filter = [
        "category",
        "difficulty",
        "status",
        "created_at",
    ]
    search_fields = [
        "name",
        "description",
        "category__name",
    ]
    readonly_fields = ["created_at", "updated_at"]
    ordering = ["-created_at"]
    list_display_links = ["name"]
    save_on_top = True
    list_per_page = 30
    autocomplete_fields = ["category"]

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

    def difficulty_display(self, obj):
        difficulty_colors = {
            "easy": "badge-success",
            "medium": "badge-warning",
            "hard": "badge-danger",
        }
        color_class = difficulty_colors.get(obj.difficulty, "badge-secondary")
        return format_html(
            f'<span class="badge {color_class}">{obj.get_difficulty_display()}</span>'
        )

    difficulty_display.short_description = "制作难度"
    difficulty_display.admin_order_field = "difficulty"

    def status_display(self, obj):
        status_colors = {
            "draft": "badge-secondary",
            "active": "badge-success",
            "inactive": "badge-danger",
        }
        color_class = status_colors.get(obj.status, "badge-secondary")
        return format_html(
            f'<span class="badge {color_class}">{obj.get_status_display()}</span>'
        )

    status_display.short_description = "状态"
    status_display.admin_order_field = "status"


admin.site.register(DishCategory, DishCategoryAdmin)
admin.site.register(Dish, DishAdmin)
