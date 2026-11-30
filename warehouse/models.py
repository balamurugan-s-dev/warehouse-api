from django.conf import settings
from django.db import models


class StorageLocation(models.Model):
    column = models.CharField(max_length=1)  # A-E
    row = models.IntegerField()  # 1-5
    is_transfer_point = models.BooleanField(default=False)

    class Meta:
        unique_together = ("column", "row")
        ordering = ["column", "row"]

    @property
    def label(self):
        return f"{self.column}{self.row}"

    def __str__(self):
        return self.label


class Pallet(models.Model):
    pallet_number = models.CharField(max_length=50, unique=True)
    barcode = models.CharField(max_length=100, unique=True)
    item_name = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField()
    location = models.OneToOneField(
        StorageLocation,
        on_delete=models.CASCADE,
        related_name="pallet",
    )
    loaded_at = models.DateTimeField(auto_now_add=True)
    loaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="loaded_pallets",
    )

    class Meta:
        ordering = ["loaded_at"]

    def __str__(self):
        return f"{self.pallet_number} at {self.location.label}"


class Shuttle(models.Model):
    STATUS_CHOICES = [
        ("idle", "Idle"),
        ("moving", "Moving"),
        ("charging", "Charging"),
        ("error", "Error"),
    ]

    identifier = models.CharField(max_length=20, unique=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="idle")
    battery_percentage = models.IntegerField(default=100)

    def __str__(self):
        return f"{self.identifier} ({self.status})"


class OccupancySnapshot(models.Model):
    date = models.DateField(unique=True)
    occupied_count = models.IntegerField()
    free_count = models.IntegerField()

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.date}: {self.occupied_count} occupied, {self.free_count} free"


class ActivityLog(models.Model):
    ACTION_CHOICES = [
        ("load", "Load"),
        ("unload", "Unload"),
    ]

    action = models.CharField(max_length=10, choices=ACTION_CHOICES)
    pallet_number = models.CharField(max_length=50)
    barcode = models.CharField(max_length=100, blank=True, default="")
    item_name = models.CharField(max_length=200, blank=True, default="")
    quantity = models.PositiveIntegerField(default=0)
    location_label = models.CharField(max_length=5)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="activity_logs",
    )
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.action} {self.pallet_number} at {self.location_label}"
