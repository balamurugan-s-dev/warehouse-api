from django.contrib import admin

from .models import ActivityLog, OccupancySnapshot, Pallet, Shuttle, StorageLocation


@admin.register(StorageLocation)
class StorageLocationAdmin(admin.ModelAdmin):
    list_display = ("label", "column", "row", "is_transfer_point")
    list_filter = ("is_transfer_point", "column")


@admin.register(Pallet)
class PalletAdmin(admin.ModelAdmin):
    list_display = ("pallet_number", "barcode", "item_name", "quantity", "location", "loaded_at", "loaded_by")
    list_filter = ("loaded_at",)
    search_fields = ("pallet_number", "barcode", "item_name")


@admin.register(Shuttle)
class ShuttleAdmin(admin.ModelAdmin):
    list_display = ("identifier", "status", "battery_percentage")


@admin.register(OccupancySnapshot)
class OccupancySnapshotAdmin(admin.ModelAdmin):
    list_display = ("date", "occupied_count", "free_count")
    ordering = ("-date",)


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("action", "pallet_number", "location_label", "user", "timestamp")
    list_filter = ("action", "timestamp")
    search_fields = ("pallet_number",)
