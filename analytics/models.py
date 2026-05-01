from django.db import models
from django.db.models import Sum, Avg
from dishes.models import Dish
from recipes.models import Recipe, RecipeIngredient
from production.models import ProductionOrder
from quality_control.models import QualityCheck


class YieldStatistics(models.Model):
    production_order = models.OneToOneField(
        ProductionOrder,
        on_delete=models.CASCADE,
        related_name="yield_stats",
        verbose_name="关联生产工单",
    )
    dish = models.ForeignKey(
        Dish,
        on_delete=models.PROTECT,
        related_name="yield_stats",
        verbose_name="菜品",
    )
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.PROTECT,
        related_name="yield_stats",
        verbose_name="配方",
    )
    planned_quantity = models.IntegerField(verbose_name="计划产量(份)")
    actual_quantity = models.IntegerField(verbose_name="实际产量(份)")
    theoretical_yield = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="理论出品率(%)"
    )
    actual_yield = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="实际出品率(%)"
    )
    yield_variance = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="出品率差异(%)"
    )
    raw_material_usage = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="原材料总用量(kg)"
    )
    finished_product_weight = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="成品总重量(kg)",
    )
    waste_weight = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="损耗重量(kg)",
    )
    waste_reason = models.TextField(
        blank=True, null=True, verbose_name="损耗原因分析"
    )
    notes = models.TextField(blank=True, null=True, verbose_name="备注")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "出品率统计"
        verbose_name_plural = "出品率统计"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.production_order.order_number} - 出品率统计"

    def calculate_yield(self):
        if self.planned_quantity > 0:
            self.actual_yield = (self.actual_quantity / self.planned_quantity) * 100
            self.yield_variance = self.actual_yield - self.theoretical_yield
        self.save()


class YieldDetail(models.Model):
    yield_statistics = models.ForeignKey(
        YieldStatistics,
        on_delete=models.CASCADE,
        related_name="details",
        verbose_name="所属出品率统计",
    )
    ingredient_name = models.CharField(max_length=200, verbose_name="原材料名称")
    planned_quantity = models.DecimalField(
        max_digits=10, decimal_places=3, verbose_name="计划用量"
    )
    actual_quantity = models.DecimalField(
        max_digits=10, decimal_places=3, verbose_name="实际用量"
    )
    unit = models.CharField(max_length=20, verbose_name="计量单位")
    usage_variance = models.DecimalField(
        max_digits=10, decimal_places=3, verbose_name="用量差异"
    )
    usage_variance_percent = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="用量差异率(%)"
    )
    notes = models.TextField(blank=True, null=True, verbose_name="备注")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "出品率明细"
        verbose_name_plural = "出品率明细"
        ordering = ["id"]

    def __str__(self):
        return f"{self.ingredient_name} - 用量差异"


class CostAnalysis(models.Model):
    dish = models.ForeignKey(
        Dish,
        on_delete=models.CASCADE,
        related_name="cost_analyses",
        verbose_name="菜品",
    )
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="cost_analyses",
        verbose_name="配方",
    )
    analysis_date = models.DateField(verbose_name="分析日期")
    version = models.CharField(max_length=20, default="1.0", verbose_name="版本号")
    total_material_cost = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="原材料总成本"
    )
    labor_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name="人工成本",
    )
    energy_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name="能源成本",
    )
    packaging_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name="包装成本",
    )
    overhead_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name="间接成本",
    )
    total_cost = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="总成本"
    )
    unit_cost = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="单位成本"
    )
    reference_price = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="参考售价"
    )
    gross_profit = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="毛利"
    )
    gross_profit_margin = models.DecimalField(
        max_digits=5, decimal_places=2, verbose_name="毛利率(%)"
    )
    cost_trend = models.TextField(
        blank=True, null=True, verbose_name="成本趋势分析"
    )
    cost_reduction_suggestions = models.TextField(
        blank=True, null=True, verbose_name="降本建议"
    )
    notes = models.TextField(blank=True, null=True, verbose_name="备注")
    is_active = models.BooleanField(default=True, verbose_name="是否有效")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "成本分析"
        verbose_name_plural = "成本分析"
        ordering = ["-analysis_date", "-created_at"]

    def __str__(self):
        return f"{self.dish.name} - 成本分析 v{self.version}"

    def calculate_costs(self):
        self.total_material_cost = sum(
            item.ingredient.unit_price * item.quantity
            for item in RecipeIngredient.objects.filter(recipe=self.recipe)
        )
        self.total_cost = (
            self.total_material_cost
            + self.labor_cost
            + self.energy_cost
            + self.packaging_cost
            + self.overhead_cost
        )
        if self.recipe.servings > 0:
            self.unit_cost = self.total_cost / self.recipe.servings
        if self.reference_price > 0:
            self.gross_profit = self.reference_price - self.unit_cost
            self.gross_profit_margin = (self.gross_profit / self.reference_price) * 100
        self.save()


class CostDetail(models.Model):
    COST_CATEGORY_CHOICES = [
        ("material", "原材料成本"),
        ("labor", "人工成本"),
        ("energy", "能源成本"),
        ("packaging", "包装成本"),
        ("overhead", "间接成本"),
    ]

    cost_analysis = models.ForeignKey(
        CostAnalysis,
        on_delete=models.CASCADE,
        related_name="cost_details",
        verbose_name="所属成本分析",
    )
    category = models.CharField(
        max_length=20,
        choices=COST_CATEGORY_CHOICES,
        default="material",
        verbose_name="成本类别",
    )
    item_name = models.CharField(max_length=200, verbose_name="成本项目名称")
    quantity = models.DecimalField(
        max_digits=10, decimal_places=3, verbose_name="数量"
    )
    unit = models.CharField(max_length=20, verbose_name="计量单位")
    unit_price = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="单价"
    )
    total_amount = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="金额"
    )
    cost_percentage = models.DecimalField(
        max_digits=5, decimal_places=2, verbose_name="占总成本比例(%)"
    )
    notes = models.TextField(blank=True, null=True, verbose_name="备注")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "成本明细"
        verbose_name_plural = "成本明细"
        ordering = ["category", "id"]

    def __str__(self):
        return f"{self.get_category_display()} - {self.item_name}"


class ProductionStatistics(models.Model):
    PERIOD_CHOICES = [
        ("daily", "日报"),
        ("weekly", "周报"),
        ("monthly", "月报"),
        ("quarterly", "季报"),
        ("yearly", "年报"),
    ]

    period_type = models.CharField(
        max_length=20,
        choices=PERIOD_CHOICES,
        default="daily",
        verbose_name="统计周期类型",
    )
    start_date = models.DateField(verbose_name="开始日期")
    end_date = models.DateField(verbose_name="结束日期")
    total_orders = models.IntegerField(default=0, verbose_name="总工单数")
    completed_orders = models.IntegerField(default=0, verbose_name="已完工单数")
    total_quantity = models.IntegerField(default=0, verbose_name="总生产数量(份)")
    average_yield = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="平均出品率(%)",
    )
    pass_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="合格率(%)",
    )
    total_material_cost = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
        verbose_name="原材料总成本",
    )
    total_production_cost = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
        verbose_name="生产总成本",
    )
    notes = models.TextField(blank=True, null=True, verbose_name="备注")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "生产统计报表"
        verbose_name_plural = "生产统计报表"
        ordering = ["-end_date", "-created_at"]
        unique_together = ["period_type", "start_date", "end_date"]

    def __str__(self):
        return f"{self.get_period_type_display()} - {self.start_date} 至 {self.end_date}"

    def calculate_statistics(self):
        from django.db.models import Count

        orders = ProductionOrder.objects.filter(
            created_at__date__gte=self.start_date,
            created_at__date__lte=self.end_date,
        )
        self.total_orders = orders.count()
        self.completed_orders = orders.filter(status="completed").count()
        self.total_quantity = orders.aggregate(
            total=Sum("actual_quantity")
        )["total"] or 0

        yield_stats = YieldStatistics.objects.filter(
            production_order__in=orders
        )
        if yield_stats.exists():
            self.average_yield = yield_stats.aggregate(
                avg=Avg("actual_yield")
            )["avg"]

        quality_checks = QualityCheck.objects.filter(
            created_at__date__gte=self.start_date,
            created_at__date__lte=self.end_date,
        )
        if quality_checks.exists():
            pass_count = quality_checks.filter(result="pass").count()
            total_count = quality_checks.exclude(result__isnull=True).count()
            if total_count > 0:
                self.pass_rate = (pass_count / total_count) * 100

        self.save()


class CostTrend(models.Model):
    dish = models.ForeignKey(
        Dish,
        on_delete=models.CASCADE,
        related_name="cost_trends",
        verbose_name="菜品",
    )
    trend_date = models.DateField(verbose_name="趋势日期")
    total_cost = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="总成本"
    )
    unit_cost = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="单位成本"
    )
    material_cost = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="原材料成本"
    )
    labor_cost = models.DecimalField(
        max_digits=12, decimal_places=2, default=0, verbose_name="人工成本"
    )
    gross_profit_margin = models.DecimalField(
        max_digits=5, decimal_places=2, verbose_name="毛利率(%)"
    )
    change_from_previous = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="较上期变化(%)",
    )
    notes = models.TextField(blank=True, null=True, verbose_name="备注")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "成本趋势"
        verbose_name_plural = "成本趋势"
        ordering = ["dish", "-trend_date"]
        unique_together = ["dish", "trend_date"]

    def __str__(self):
        return f"{self.dish.name} - {self.trend_date}"
