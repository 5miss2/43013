from django.db import models
from recipes.models import Recipe


class Workstation(models.Model):
    TYPE_CHOICES = [
        ("preparation", "切配工位"),
        ("cooking", "烹饪工位"),
        ("packing", "包装工位"),
        ("general", "通用工位"),
    ]

    name = models.CharField(max_length=100, verbose_name="工位名称")
    code = models.CharField(
        max_length=50, unique=True, blank=True, null=True, verbose_name="工位编号"
    )
    type = models.CharField(
        max_length=20, choices=TYPE_CHOICES, default="general", verbose_name="工位类型"
    )
    location = models.CharField(
        max_length=200, blank=True, null=True, verbose_name="位置"
    )
    equipment = models.TextField(blank=True, null=True, verbose_name="设备信息")
    description = models.TextField(blank=True, null=True, verbose_name="描述")
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "生产工位"
        verbose_name_plural = "生产工位"
        ordering = ["code", "name"]

    def __str__(self):
        return f"{self.name} ({self.get_type_display()})"


class PreparationStep(models.Model):
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="preparation_steps",
        verbose_name="所属配方",
    )
    step_number = models.PositiveIntegerField(verbose_name="步骤序号")
    name = models.CharField(max_length=200, verbose_name="工序名称")
    description = models.TextField(verbose_name="工序描述")
    workstation = models.ForeignKey(
        Workstation,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="preparation_steps",
        verbose_name="指定工位",
    )
    estimated_time = models.IntegerField(
        default=5, verbose_name="预计时间(分钟)"
    )
    tools = models.TextField(blank=True, null=True, verbose_name="所需工具")
    key_points = models.TextField(blank=True, null=True, verbose_name="操作要点")
    image = models.ImageField(
        upload_to="preparation_steps/",
        blank=True,
        null=True,
        verbose_name="示意图",
    )
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "切配工序"
        verbose_name_plural = "切配工序"
        ordering = ["recipe", "step_number"]
        unique_together = ["recipe", "step_number"]

    def __str__(self):
        return f"步骤 {self.step_number}: {self.name}"


class PreparationRequirement(models.Model):
    CUT_TYPE_CHOICES = [
        ("slice", "切片"),
        ("strip", "切丝"),
        ("cube", "切丁"),
        ("mince", "切末"),
        ("wedge", "切块"),
        ("whole", "整只"),
        ("other", "其他"),
    ]

    preparation_step = models.ForeignKey(
        PreparationStep,
        on_delete=models.CASCADE,
        related_name="requirements",
        verbose_name="所属工序",
    )
    ingredient_name = models.CharField(max_length=200, verbose_name="原材料名称")
    cut_type = models.CharField(
        max_length=20,
        choices=CUT_TYPE_CHOICES,
        default="other",
        verbose_name="切制类型",
    )
    size_specification = models.CharField(
        max_length=100, blank=True, null=True, verbose_name="规格尺寸"
    )
    thickness = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="厚度要求"
    )
    shape_requirement = models.TextField(
        blank=True, null=True, verbose_name="形状要求"
    )
    notes = models.TextField(blank=True, null=True, verbose_name="其他要求")
    image = models.ImageField(
        upload_to="preparation_requirements/",
        blank=True,
        null=True,
        verbose_name="标准样图",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "切配要求"
        verbose_name_plural = "切配要求"
        ordering = ["id"]

    def __str__(self):
        return f"{self.ingredient_name} - {self.get_cut_type_display()}"


class CookingStep(models.Model):
    COOKING_METHOD_CHOICES = [
        ("fry", "炒"),
        ("deep_fry", "炸"),
        ("boil", "煮"),
        ("steam", "蒸"),
        ("braise", "炖"),
        ("bake", "烤"),
        ("stew", "焖"),
        ("saute", "煎"),
        ("other", "其他"),
    ]

    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="cooking_steps",
        verbose_name="所属配方",
    )
    step_number = models.PositiveIntegerField(verbose_name="步骤序号")
    name = models.CharField(max_length=200, verbose_name="工序名称")
    description = models.TextField(verbose_name="工序描述")
    cooking_method = models.CharField(
        max_length=20,
        choices=COOKING_METHOD_CHOICES,
        default="other",
        verbose_name="烹饪方法",
    )
    workstation = models.ForeignKey(
        Workstation,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="cooking_steps",
        verbose_name="指定工位",
    )
    estimated_time = models.IntegerField(
        default=5, verbose_name="预计时间(分钟)"
    )
    temperature = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="温度要求"
    )
    heat_level = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="火力要求"
    )
    stirring_requirement = models.TextField(
        blank=True, null=True, verbose_name="翻炒要求"
    )
    seasoning_order = models.TextField(
        blank=True, null=True, verbose_name="调味顺序"
    )
    key_points = models.TextField(blank=True, null=True, verbose_name="操作要点")
    doneness_indicator = models.TextField(
        blank=True, null=True, verbose_name="成熟判断"
    )
    image = models.ImageField(
        upload_to="cooking_steps/",
        blank=True,
        null=True,
        verbose_name="示意图",
    )
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "烹饪工序"
        verbose_name_plural = "烹饪工序"
        ordering = ["recipe", "step_number"]
        unique_together = ["recipe", "step_number"]

    def __str__(self):
        return f"步骤 {self.step_number}: {self.name}"


class ProductionOrder(models.Model):
    STATUS_CHOICES = [
        ("pending", "待生产"),
        ("in_progress", "生产中"),
        ("completed", "已完成"),
        ("cancelled", "已取消"),
    ]

    order_number = models.CharField(
        max_length=50, unique=True, verbose_name="生产单号"
    )
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.PROTECT,
        related_name="production_orders",
        verbose_name="生产配方",
    )
    planned_quantity = models.IntegerField(verbose_name="计划生产数量(份)")
    actual_quantity = models.IntegerField(
        default=0, verbose_name="实际生产数量(份)"
    )
    planned_start_time = models.DateTimeField(
        blank=True, null=True, verbose_name="计划开始时间"
    )
    planned_end_time = models.DateTimeField(
        blank=True, null=True, verbose_name="计划完成时间"
    )
    actual_start_time = models.DateTimeField(
        blank=True, null=True, verbose_name="实际开始时间"
    )
    actual_end_time = models.DateTimeField(
        blank=True, null=True, verbose_name="实际完成时间"
    )
    operator = models.ForeignKey(
        "auth.User",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="production_orders",
        verbose_name="操作人员",
    )
    workstation = models.ForeignKey(
        Workstation,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="production_orders",
        verbose_name="生产工位",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
        verbose_name="状态",
    )
    notes = models.TextField(blank=True, null=True, verbose_name="备注")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "生产工单"
        verbose_name_plural = "生产工单"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.order_number} - {self.recipe.dish.name}"

    def save(self, *args, **kwargs):
        if not self.order_number:
            from django.utils import timezone
            today = timezone.now().strftime("%Y%m%d")
            count = ProductionOrder.objects.filter(
                order_number__startswith=f"PO{today}"
            ).count()
            self.order_number = f"PO{today}{count + 1:04d}"
        super().save(*args, **kwargs)
