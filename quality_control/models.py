from django.db import models
from dishes.models import Dish
from production.models import ProductionOrder


class QualityStandardCategory(models.Model):
    name = models.CharField(max_length=100, verbose_name="分类名称")
    description = models.TextField(blank=True, null=True, verbose_name="分类描述")
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "品控标准分类"
        verbose_name_plural = "品控标准分类"
        ordering = ["name"]

    def __str__(self):
        return self.name


class QualityStandard(models.Model):
    dish = models.ForeignKey(
        Dish,
        on_delete=models.CASCADE,
        related_name="quality_standards",
        verbose_name="所属菜品",
    )
    category = models.ForeignKey(
        QualityStandardCategory,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="standards",
        verbose_name="标准分类",
    )
    version = models.CharField(max_length=20, default="1.0", verbose_name="版本号")
    name = models.CharField(max_length=200, verbose_name="标准名称")
    description = models.TextField(blank=True, null=True, verbose_name="标准描述")
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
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
        related_name="approved_standards",
        verbose_name="批准人",
    )

    class Meta:
        verbose_name = "品控标准"
        verbose_name_plural = "品控标准"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.dish.name} - {self.name} v{self.version}"


class QualityCheckItem(models.Model):
    CHECK_TYPE_CHOICES = [
        ("visual", "外观检查"),
        ("taste", "口味检查"),
        ("temperature", "温度检查"),
        ("weight", "重量检查"),
        ("texture", "口感检查"),
        ("hygiene", "卫生检查"),
        ("other", "其他检查"),
    ]

    JUDGMENT_TYPE_CHOICES = [
        ("pass_fail", "合格/不合格"),
        ("numeric", "数值范围"),
        ("score", "评分(1-10)"),
        ("text", "文字描述"),
    ]

    quality_standard = models.ForeignKey(
        QualityStandard,
        on_delete=models.CASCADE,
        related_name="check_items",
        verbose_name="所属标准",
    )
    item_number = models.PositiveIntegerField(verbose_name="项目序号")
    name = models.CharField(max_length=200, verbose_name="检查项目名称")
    check_type = models.CharField(
        max_length=20,
        choices=CHECK_TYPE_CHOICES,
        default="visual",
        verbose_name="检查类型",
    )
    judgment_type = models.CharField(
        max_length=20,
        choices=JUDGMENT_TYPE_CHOICES,
        default="pass_fail",
        verbose_name="判定方式",
    )
    standard_description = models.TextField(verbose_name="标准要求")
    min_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="最小值",
    )
    max_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="最大值",
    )
    unit = models.CharField(
        max_length=20, blank=True, null=True, verbose_name="单位"
    )
    is_required = models.BooleanField(default=True, verbose_name="是否必检")
    key_point = models.TextField(
        blank=True, null=True, verbose_name="检查要点"
    )
    image = models.ImageField(
        upload_to="quality_check_items/",
        blank=True,
        null=True,
        verbose_name="标准样图",
    )
    order = models.PositiveIntegerField(default=0, verbose_name="排序")

    class Meta:
        verbose_name = "品控检查项目"
        verbose_name_plural = "品控检查项目"
        ordering = ["quality_standard", "order", "item_number"]
        unique_together = ["quality_standard", "item_number"]

    def __str__(self):
        return f"{self.item_number}. {self.name}"


class QualityCheck(models.Model):
    STATUS_CHOICES = [
        ("pending", "待检查"),
        ("in_progress", "检查中"),
        ("completed", "已完成"),
        ("cancelled", "已取消"),
    ]

    RESULT_CHOICES = [
        ("pass", "合格"),
        ("fail", "不合格"),
        ("conditional", "有条件合格"),
    ]

    check_number = models.CharField(
        max_length=50, unique=True, verbose_name="检测单号"
    )
    production_order = models.ForeignKey(
        ProductionOrder,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="quality_checks",
        verbose_name="关联生产工单",
    )
    dish = models.ForeignKey(
        Dish,
        on_delete=models.PROTECT,
        related_name="quality_checks",
        verbose_name="检测菜品",
    )
    quality_standard = models.ForeignKey(
        QualityStandard,
        on_delete=models.PROTECT,
        related_name="checks",
        verbose_name="执行标准",
    )
    batch_number = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="批次号"
    )
    sample_quantity = models.IntegerField(default=1, verbose_name="抽样数量")
    check_time = models.DateTimeField(
        blank=True, null=True, verbose_name="检查时间"
    )
    checker = models.ForeignKey(
        "auth.User",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="quality_checks",
        verbose_name="检查人",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
        verbose_name="状态",
    )
    result = models.CharField(
        max_length=20,
        choices=RESULT_CHOICES,
        blank=True,
        null=True,
        verbose_name="检测结果",
    )
    overall_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="综合评分",
    )
    notes = models.TextField(blank=True, null=True, verbose_name="备注")
    corrective_action = models.TextField(
        blank=True, null=True, verbose_name="整改措施"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "品控检测记录"
        verbose_name_plural = "品控检测记录"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.check_number} - {self.dish.name}"

    def save(self, *args, **kwargs):
        if not self.check_number:
            from django.utils import timezone
            today = timezone.now().strftime("%Y%m%d")
            count = QualityCheck.objects.filter(
                check_number__startswith=f"QC{today}"
            ).count()
            self.check_number = f"QC{today}{count + 1:04d}"
        super().save(*args, **kwargs)


class QualityCheckResult(models.Model):
    quality_check = models.ForeignKey(
        QualityCheck,
        on_delete=models.CASCADE,
        related_name="results",
        verbose_name="所属检测",
    )
    check_item = models.ForeignKey(
        QualityCheckItem,
        on_delete=models.PROTECT,
        related_name="results",
        verbose_name="检查项目",
    )
    result_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="检测数值",
    )
    result_text = models.TextField(
        blank=True, null=True, verbose_name="检测描述"
    )
    is_pass = models.BooleanField(
        blank=True, null=True, verbose_name="是否合格"
    )
    score = models.IntegerField(
        blank=True, null=True, verbose_name="评分(1-10)"
    )
    notes = models.TextField(blank=True, null=True, verbose_name="备注")
    image = models.ImageField(
        upload_to="quality_check_results/",
        blank=True,
        null=True,
        verbose_name="检测图片",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "品控检测明细"
        verbose_name_plural = "品控检测明细"
        ordering = ["quality_check", "check_item__item_number"]
        unique_together = ["quality_check", "check_item"]

    def __str__(self):
        return f"{self.quality_check.check_number} - {self.check_item.name}"


class QualityIssue(models.Model):
    SEVERITY_CHOICES = [
        ("critical", "严重"),
        ("major", "主要"),
        ("minor", "次要"),
    ]

    STATUS_CHOICES = [
        ("open", "待处理"),
        ("in_progress", "处理中"),
        ("resolved", "已解决"),
        ("closed", "已关闭"),
    ]

    issue_number = models.CharField(
        max_length=50, unique=True, verbose_name="问题单号"
    )
    quality_check = models.ForeignKey(
        QualityCheck,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="issues",
        verbose_name="关联检测记录",
    )
    dish = models.ForeignKey(
        Dish,
        on_delete=models.PROTECT,
        related_name="quality_issues",
        verbose_name="问题菜品",
    )
    title = models.CharField(max_length=200, verbose_name="问题标题")
    description = models.TextField(verbose_name="问题描述")
    severity = models.CharField(
        max_length=20,
        choices=SEVERITY_CHOICES,
        default="minor",
        verbose_name="严重程度",
    )
    root_cause = models.TextField(
        blank=True, null=True, verbose_name="根本原因分析"
    )
    corrective_action = models.TextField(
        blank=True, null=True, verbose_name="纠正措施"
    )
    preventive_action = models.TextField(
        blank=True, null=True, verbose_name="预防措施"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="open",
        verbose_name="状态",
    )
    reported_by = models.ForeignKey(
        "auth.User",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="reported_issues",
        verbose_name="报告人",
    )
    assigned_to = models.ForeignKey(
        "auth.User",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="assigned_issues",
        verbose_name="负责人",
    )
    reported_at = models.DateTimeField(auto_now_add=True, verbose_name="报告时间")
    resolved_at = models.DateTimeField(
        blank=True, null=True, verbose_name="解决时间"
    )
    closed_at = models.DateTimeField(
        blank=True, null=True, verbose_name="关闭时间"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "品质问题记录"
        verbose_name_plural = "品质问题记录"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.issue_number} - {self.title}"

    def save(self, *args, **kwargs):
        if not self.issue_number:
            from django.utils import timezone
            today = timezone.now().strftime("%Y%m%d")
            count = QualityIssue.objects.filter(
                issue_number__startswith=f"QI{today}"
            ).count()
            self.issue_number = f"QI{today}{count + 1:04d}"
        super().save(*args, **kwargs)
