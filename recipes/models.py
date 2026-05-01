from django.db import models
from dishes.models import Dish


class IngredientCategory(models.Model):
    name = models.CharField(max_length=100, verbose_name="分类名称")
    description = models.TextField(blank=True, null=True, verbose_name="分类描述")
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "原材料分类"
        verbose_name_plural = "原材料分类"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Ingredient(models.Model):
    UNIT_CHOICES = [
        ("kg", "千克"),
        ("g", "克"),
        ("l", "升"),
        ("ml", "毫升"),
        ("pcs", "个/件"),
        ("pack", "包"),
        ("box", "盒"),
        ("bottle", "瓶"),
    ]

    name = models.CharField(max_length=200, verbose_name="原材料名称")
    category = models.ForeignKey(
        IngredientCategory,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="ingredients",
        verbose_name="原材料分类",
    )
    unit = models.CharField(
        max_length=20, choices=UNIT_CHOICES, default="kg", verbose_name="计量单位"
    )
    unit_price = models.DecimalField(
        max_digits=10, decimal_places=2, default=0.00, verbose_name="单价"
    )
    supplier = models.CharField(
        max_length=200, blank=True, null=True, verbose_name="供应商"
    )
    description = models.TextField(blank=True, null=True, verbose_name="描述")
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "原材料信息"
        verbose_name_plural = "原材料信息"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.unit})"


class Recipe(models.Model):
    STATUS_CHOICES = [
        ("draft", "草稿"),
        ("approved", "已批准"),
        ("obsolete", "已废弃"),
    ]

    dish = models.OneToOneField(
        Dish,
        on_delete=models.CASCADE,
        related_name="recipe",
        verbose_name="所属菜品",
    )
    version = models.CharField(max_length=20, default="1.0", verbose_name="版本号")
    description = models.TextField(blank=True, null=True, verbose_name="配方描述")
    preparation_time = models.IntegerField(
        default=15, verbose_name="备料时间(分钟)"
    )
    cooking_time = models.IntegerField(default=20, verbose_name="烹饪时间(分钟)")
    servings = models.IntegerField(default=1, verbose_name="份量(人份)")
    notes = models.TextField(blank=True, null=True, verbose_name="注意事项")
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="draft", verbose_name="状态"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    approved_at = models.DateTimeField(
        blank=True, null=True, verbose_name="批准时间"
    )
    approved_by = models.ForeignKey(
        "auth.User",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="approved_recipes",
        verbose_name="批准人",
    )

    class Meta:
        verbose_name = "菜品配方"
        verbose_name_plural = "菜品配方"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.dish.name} - 配方 v{self.version}"

    def calculate_total_cost(self):
        total = 0
        for item in self.ingredients.all():
            total += item.calculate_cost()
        return total


class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="ingredients",
        verbose_name="所属配方",
    )
    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.CASCADE,
        related_name="recipe_items",
        verbose_name="原材料",
    )
    quantity = models.DecimalField(
        max_digits=10, decimal_places=3, verbose_name="投料数量"
    )
    unit = models.CharField(max_length=20, verbose_name="计量单位")
    tolerance_min = models.DecimalField(
        max_digits=10,
        decimal_places=3,
        blank=True,
        null=True,
        verbose_name="允许误差下限",
    )
    tolerance_max = models.DecimalField(
        max_digits=10,
        decimal_places=3,
        blank=True,
        null=True,
        verbose_name="允许误差上限",
    )
    preparation_notes = models.TextField(
        blank=True, null=True, verbose_name="处理要求"
    )
    order = models.PositiveIntegerField(default=0, verbose_name="排序")

    class Meta:
        verbose_name = "配方投料明细"
        verbose_name_plural = "配方投料明细"
        ordering = ["order", "id"]
        unique_together = ["recipe", "ingredient"]

    def __str__(self):
        return f"{self.ingredient.name}: {self.quantity} {self.unit}"

    def calculate_cost(self):
        return self.quantity * self.ingredient.unit_price
