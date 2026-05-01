from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class DishCategory(models.Model):
    CATEGORY_TYPE_CHOICES = [
        ("cuisine", "菜系分类"),
        ("ingredient", "食材分类"),
        ("cooking_method", "烹饪方式"),
        ("meal_type", "餐次类型"),
        ("price_range", "价格区间"),
        ("spicy_level", "辣度等级"),
        ("dietary", "饮食特色"),
        ("other", "其他分类"),
    ]

    LEVEL_LIMIT = 5

    name = models.CharField(max_length=100, verbose_name="分类名称")
    code = models.CharField(
        max_length=50,
        unique=True,
        blank=True,
        null=True,
        verbose_name="分类编码",
        help_text="用于系统识别和数据导入导出的唯一编码",
    )
    slug = models.SlugField(
        max_length=150,
        unique=True,
        blank=True,
        null=True,
        verbose_name="URL别名",
    )
    category_type = models.CharField(
        max_length=20,
        choices=CATEGORY_TYPE_CHOICES,
        default="cuisine",
        verbose_name="分类类型",
        help_text="用于区分不同维度的分类体系",
    )
    description = models.TextField(
        blank=True, null=True, verbose_name="分类描述", help_text="分类的详细说明"
    )
    icon = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name="分类图标",
        help_text="图标类名或图标代码",
    )
    image = models.ImageField(
        upload_to="categories/",
        blank=True,
        null=True,
        verbose_name="分类图片",
        help_text="分类的展示图片",
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="children",
        verbose_name="上级分类",
        help_text="创建多级分类时选择上级分类",
    )
    level = models.PositiveIntegerField(
        default=1,
        verbose_name="层级深度",
        help_text="分类所在的层级，根分类为1级",
    )
    sort_order = models.PositiveIntegerField(
        default=0,
        verbose_name="排序号",
        help_text="数字越小，排序越靠前",
    )
    is_leaf = models.BooleanField(
        default=False,
        verbose_name="是否为叶子节点",
        help_text="叶子节点不能再创建子分类",
    )
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    is_featured = models.BooleanField(
        default=False,
        verbose_name="是否推荐",
        help_text="推荐分类会优先显示",
    )
    seo_title = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name="SEO标题",
        help_text="用于搜索引擎优化的标题",
    )
    seo_keywords = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name="SEO关键词",
        help_text="用于搜索引擎优化的关键词，多个关键词用逗号分隔",
    )
    seo_description = models.TextField(
        blank=True,
        null=True,
        verbose_name="SEO描述",
        help_text="用于搜索引擎优化的描述",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "菜品分类"
        verbose_name_plural = "菜品分类"
        ordering = ["category_type", "sort_order", "name"]
        unique_together = ["parent", "name"]

    def __str__(self):
        return self.get_full_path()

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = self._generate_code()

        if not self.slug and self.name:
            base_slug = slugify(self.name, allow_unicode=True)
            self.slug = self._generate_unique_slug(base_slug)

        original_level = self.level
        self._calculate_level()

        is_new = self.pk is None

        super().save(*args, **kwargs)

        if not is_new and original_level != self.level:
            self._update_children_level()

    def _generate_code(self):
        from django.utils import timezone

        today = timezone.now().strftime("%Y%m%d")
        prefix = self._get_category_type_prefix()
        count = DishCategory.objects.filter(
            category_type=self.category_type
        ).count()
        return f"{prefix}{today}{count + 1:04d}"

    def _get_category_type_prefix(self):
        prefix_map = {
            "cuisine": "CU",
            "ingredient": "IN",
            "cooking_method": "CM",
            "meal_type": "MT",
            "price_range": "PR",
            "spicy_level": "SL",
            "dietary": "DT",
            "other": "OT",
        }
        return prefix_map.get(self.category_type, "OT")

    def _generate_unique_slug(self, base_slug):
        slug = base_slug
        counter = 1
        while DishCategory.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        return slug

    def _calculate_level(self):
        if self.parent is None:
            self.level = 1
        else:
            self.level = min(self.parent.level + 1, self.LEVEL_LIMIT)

    def _update_children_level(self):
        children = self.children.all()
        for child in children:
            child.level = self.level + 1
            child.save(update_fields=["level"])

    def get_full_path(self):
        path = [self.name]
        parent = self.parent
        while parent is not None:
            path.insert(0, parent.name)
            parent = parent.parent
        return " / ".join(path)

    def get_full_path_with_code(self):
        path = [f"{self.name}({self.code})"]
        parent = self.parent
        while parent is not None:
            path.insert(0, f"{parent.name}({parent.code})")
            parent = parent.parent
        return " / ".join(path)

    def get_all_parents(self):
        parents = []
        parent = self.parent
        while parent is not None:
            parents.insert(0, parent)
            parent = parent.parent
        return parents

    def get_all_children(self, include_self=False):
        children = []
        if include_self:
            children.append(self)

        def collect_children(category):
            for child in category.children.filter(is_active=True):
                children.append(child)
                collect_children(child)

        collect_children(self)
        return children

    def get_children_count(self):
        return self.children.filter(is_active=True).count()

    def get_dishes_count(self, include_children=False):
        if include_children:
            all_categories = self.get_all_children(include_self=True)
            from dishes.models import Dish

            return Dish.objects.filter(category__in=all_categories, status="active").count()
        else:
            return self.dishes.filter(status="active").count()

    def has_children(self):
        return self.children.filter(is_active=True).exists()

    def has_dishes(self):
        return self.dishes.filter(status="active").exists()

    def is_root(self):
        return self.parent is None

    def can_have_children(self):
        return not self.is_leaf and self.level < self.LEVEL_LIMIT

    def get_breadcrumbs(self):
        breadcrumbs = []
        current = self
        while current is not None:
            breadcrumbs.insert(0, {"id": current.id, "name": current.name})
            current = current.parent
        return breadcrumbs

    def get_siblings(self):
        if self.parent:
            return DishCategory.objects.filter(
                parent=self.parent, is_active=True
            ).exclude(pk=self.pk)
        return DishCategory.objects.filter(parent__isnull=True, is_active=True).exclude(
            pk=self.pk
        )

    @classmethod
    def get_root_categories(cls, category_type=None):
        queryset = cls.objects.filter(parent__isnull=True, is_active=True)
        if category_type:
            queryset = queryset.filter(category_type=category_type)
        return queryset.order_by("sort_order", "name")

    @classmethod
    def get_category_tree(cls, category_type=None, max_level=None):
        if max_level is None:
            max_level = cls.LEVEL_LIMIT

        def build_tree(parent_id=None, current_level=1):
            if current_level > max_level:
                return []

            queryset = cls.objects.filter(is_active=True)
            if parent_id is None:
                queryset = queryset.filter(parent__isnull=True)
            else:
                queryset = queryset.filter(parent_id=parent_id)

            if category_type:
                queryset = queryset.filter(category_type=category_type)

            queryset = queryset.order_by("sort_order", "name")

            tree = []
            for category in queryset:
                node = {
                    "id": category.id,
                    "name": category.name,
                    "code": category.code,
                    "level": category.level,
                    "category_type": category.category_type,
                    "is_leaf": category.is_leaf,
                    "sort_order": category.sort_order,
                    "children": build_tree(category.id, current_level + 1),
                }
                tree.append(node)
            return tree

        return build_tree()

    @classmethod
    def get_flat_category_list(cls, category_type=None, indent_char="  "):
        tree = cls.get_category_tree(category_type=category_type)
        flat_list = []

        def flatten(nodes, level=0):
            for node in nodes:
                indent = indent_char * (level - 1) if level > 0 else ""
                display_name = f"{indent}{node['name']}" if indent else node["name"]
                flat_list.append(
                    {
                        "id": node["id"],
                        "name": node["name"],
                        "display_name": display_name,
                        "code": node["code"],
                        "level": node["level"],
                        "category_type": node["category_type"],
                    }
                )
                flatten(node["children"], level + 1)

        flatten(tree)
        return flat_list


class Dish(models.Model):
    DIFFICULTY_CHOICES = [
        ("easy", "简单"),
        ("medium", "中等"),
        ("hard", "困难"),
    ]

    STATUS_CHOICES = [
        ("draft", "草稿"),
        ("active", "启用"),
        ("inactive", "停用"),
    ]

    name = models.CharField(max_length=200, verbose_name="菜品名称")
    category = models.ForeignKey(
        DishCategory,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="dishes",
        verbose_name="菜品分类",
    )
    description = models.TextField(blank=True, null=True, verbose_name="菜品描述")
    image = models.ImageField(
        upload_to="dishes/", blank=True, null=True, verbose_name="菜品图片"
    )
    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        default="medium",
        verbose_name="制作难度",
    )
    estimated_time = models.IntegerField(
        default=30, verbose_name="预计制作时间(分钟)"
    )
    reference_price = models.DecimalField(
        max_digits=10, decimal_places=2, default=0.00, verbose_name="参考售价"
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="draft", verbose_name="状态"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "菜品信息"
        verbose_name_plural = "菜品信息"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name
