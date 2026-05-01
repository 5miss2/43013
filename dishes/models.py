from django.db import models
from django.utils import timezone


class DishCategory(models.Model):
    name = models.CharField(max_length=100, verbose_name="分类名称")
    description = models.TextField(blank=True, null=True, verbose_name="分类描述")
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="children",
        verbose_name="上级分类",
    )
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "菜品分类"
        verbose_name_plural = "菜品分类"
        ordering = ["name"]

    def __str__(self):
        return self.name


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
