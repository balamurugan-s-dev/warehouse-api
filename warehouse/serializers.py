from rest_framework import serializers

from .models import ActivityLog, OccupancySnapshot, Pallet, Shuttle, StorageLocation


class PalletSerializer(serializers.ModelSerializer):
    location_label = serializers.CharField(source="location.label", read_only=True)
    loaded_by_username = serializers.CharField(
        source="loaded_by.username", read_only=True, default=None
    )

    class Meta:
        model = Pallet
        fields = [
            "id",
            "pallet_number",
            "barcode",
            "item_name",
            "quantity",
            "location_label",
            "loaded_at",
            "loaded_by_username",
        ]


class StorageLocationSerializer(serializers.ModelSerializer):
    label = serializers.CharField(read_only=True)
    pallet = PalletSerializer(read_only=True)
    is_occupied = serializers.SerializerMethodField()

    class Meta:
        model = StorageLocation
        fields = ["id", "column", "row", "label", "is_transfer_point", "is_occupied", "pallet"]

    def get_is_occupied(self, obj):
        return hasattr(obj, "pallet") and obj.pallet is not None


class LoadPalletSerializer(serializers.Serializer):
    pallet_number = serializers.CharField(max_length=50)
    barcode = serializers.CharField(max_length=100)
    item_name = serializers.CharField(max_length=200)
    quantity = serializers.IntegerField(min_value=1)
    destination = serializers.CharField(max_length=5)

    def validate_pallet_number(self, value):
        if Pallet.objects.filter(pallet_number=value).exists():
            raise serializers.ValidationError(
                f"Pallet number '{value}' already exists."
            )
        return value

    def validate_barcode(self, value):
        if Pallet.objects.filter(barcode=value).exists():
            raise serializers.ValidationError(
                f"Barcode '{value}' already exists."
            )
        return value

    def validate_destination(self, value):
        value = value.upper().strip()
        if len(value) < 2 or len(value) > 2:
            raise serializers.ValidationError(
                "Destination must be a valid location code (e.g., B2, E5)."
            )
        col = value[0]
        try:
            row = int(value[1])
        except (ValueError, IndexError):
            raise serializers.ValidationError(
                "Destination must be a valid location code (e.g., B2, E5)."
            )
        if col not in "ABCDE":
            raise serializers.ValidationError(
                f"Column must be A-E, got '{col}'."
            )
        if row < 1 or row > 5:
            raise serializers.ValidationError(
                f"Row must be 1-5, got '{row}'."
            )
        if col == "A" and row == 1:
            raise serializers.ValidationError(
                "Cannot load to A1 (transfer point)."
            )
        try:
            location = StorageLocation.objects.get(column=col, row=row)
        except StorageLocation.DoesNotExist:
            raise serializers.ValidationError(
                f"Location {value} does not exist."
            )
        if hasattr(location, "pallet"):
            try:
                _ = location.pallet
                raise serializers.ValidationError(
                    f"Location {value} is already occupied."
                )
            except Pallet.DoesNotExist:
                pass
        return value


class UnloadPalletSerializer(serializers.Serializer):
    location = serializers.CharField(max_length=5)

    def validate_location(self, value):
        value = value.upper().strip()
        if len(value) < 2 or len(value) > 2:
            raise serializers.ValidationError(
                "Location must be a valid location code (e.g., B2, E5)."
            )
        col = value[0]
        try:
            row = int(value[1])
        except (ValueError, IndexError):
            raise serializers.ValidationError(
                "Location must be a valid location code (e.g., B2, E5)."
            )
        if col not in "ABCDE":
            raise serializers.ValidationError(
                f"Column must be A-E, got '{col}'."
            )
        if row < 1 or row > 5:
            raise serializers.ValidationError(
                f"Row must be 1-5, got '{row}'."
            )
        if col == "A" and row == 1:
            raise serializers.ValidationError(
                "Cannot unload from A1 (transfer point)."
            )
        try:
            location_obj = StorageLocation.objects.get(column=col, row=row)
        except StorageLocation.DoesNotExist:
            raise serializers.ValidationError(
                f"Location {value} does not exist."
            )
        try:
            _ = location_obj.pallet
        except Pallet.DoesNotExist:
            raise serializers.ValidationError(
                f"Location {value} is empty. Nothing to unload."
            )
        return value


class ShuttleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shuttle
        fields = ["id", "identifier", "status", "battery_percentage"]


class OccupancySnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = OccupancySnapshot
        fields = ["date", "occupied_count", "free_count"]


class ActivityLogSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True, default=None)

    class Meta:
        model = ActivityLog
        fields = [
            "id",
            "action",
            "pallet_number",
            "barcode",
            "item_name",
            "quantity",
            "location_label",
            "username",
            "timestamp",
        ]
