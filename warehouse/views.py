from datetime import date, timedelta

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ActivityLog, OccupancySnapshot, Pallet, Shuttle, StorageLocation
from .permissions import IsAdminOrAuditor, IsAdminOrTechnician
from .serializers import (
    LoadPalletSerializer,
    OccupancySnapshotSerializer,
    PalletSerializer,
    ShuttleSerializer,
    StorageLocationSerializer,
    UnloadPalletSerializer,
)


class WarehouseMapView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        locations = StorageLocation.objects.select_related("pallet", "pallet__loaded_by").all()
        serializer = StorageLocationSerializer(locations, many=True)
        return Response(serializer.data)


class LoadPalletView(APIView):
    permission_classes = [IsAdminOrTechnician]

    def post(self, request):
        serializer = LoadPalletSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        dest_code = serializer.validated_data["destination"].upper()
        col = dest_code[0]
        row = int(dest_code[1])
        location = StorageLocation.objects.get(column=col, row=row)

        pallet = Pallet.objects.create(
            pallet_number=serializer.validated_data["pallet_number"],
            barcode=serializer.validated_data["barcode"],
            item_name=serializer.validated_data["item_name"],
            quantity=serializer.validated_data["quantity"],
            location=location,
            loaded_by=request.user,
        )

        ActivityLog.objects.create(
            action="load",
            pallet_number=pallet.pallet_number,
            barcode=pallet.barcode,
            item_name=pallet.item_name,
            quantity=pallet.quantity,
            location_label=location.label,
            user=request.user,
        )

        return Response(
            {
                "detail": f"Pallet {pallet.pallet_number} loaded at {location.label}.",
                "pallet": PalletSerializer(pallet).data,
            },
            status=status.HTTP_201_CREATED,
        )


class UnloadPalletView(APIView):
    permission_classes = [IsAdminOrTechnician]

    def post(self, request):
        serializer = UnloadPalletSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        loc_code = serializer.validated_data["location"].upper()
        col = loc_code[0]
        row = int(loc_code[1])
        location = StorageLocation.objects.get(column=col, row=row)
        pallet = location.pallet

        pallet_data = PalletSerializer(pallet).data

        ActivityLog.objects.create(
            action="unload",
            pallet_number=pallet.pallet_number,
            barcode=pallet.barcode,
            item_name=pallet.item_name,
            quantity=pallet.quantity,
            location_label=location.label,
            user=request.user,
        )

        pallet.delete()

        return Response(
            {
                "detail": f"Pallet unloaded from {location.label} to A1 and removed from stock.",
                "pallet": pallet_data,
            },
            status=status.HTTP_200_OK,
        )


class PalletDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, location):
        location = location.upper().strip()
        if len(location) != 2:
            return Response(
                {"detail": "Invalid location format. Use format like B2, E5."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        col = location[0]
        try:
            row = int(location[1])
        except (ValueError, IndexError):
            return Response(
                {"detail": "Invalid location format. Use format like B2, E5."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if col not in "ABCDE" or row < 1 or row > 5:
            return Response(
                {"detail": f"Location {location} is not valid. Columns A-E, Rows 1-5."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            loc_obj = StorageLocation.objects.get(column=col, row=row)
        except StorageLocation.DoesNotExist:
            return Response(
                {"detail": f"Location {location} does not exist."},
                status=status.HTTP_404_NOT_FOUND,
            )

        try:
            pallet = loc_obj.pallet
        except Pallet.DoesNotExist:
            return Response(
                {
                    "location": location,
                    "is_occupied": False,
                    "is_transfer_point": loc_obj.is_transfer_point,
                    "pallet": None,
                },
                status=status.HTTP_200_OK,
            )

        return Response(
            {
                "location": location,
                "is_occupied": True,
                "is_transfer_point": loc_obj.is_transfer_point,
                "pallet": PalletSerializer(pallet).data,
            },
            status=status.HTTP_200_OK,
        )


class ShuttleStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        shuttles = Shuttle.objects.all()
        if not shuttles.exists():
            return Response(
                {"detail": "No shuttle found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = ShuttleSerializer(shuttles.first())
        return Response(serializer.data)


class DashboardView(APIView):
    permission_classes = [IsAdminOrAuditor]

    def get(self, request):
        total_storage = StorageLocation.objects.filter(is_transfer_point=False).count()
        occupied = Pallet.objects.filter(location__is_transfer_point=False).count()
        free = total_storage - occupied

        # seven_days_ago = date.today() - timedelta(days=7)
        # snapshots = OccupancySnapshot.objects.filter(date__gte=seven_days_ago).order_by("date")
        today = date.today()
        first_day = today - timedelta(days=6)
        
        snapshots = OccupancySnapshot.objects.filter(
            date__range=(first_day, today)
        ).order_by("date")
        history = [
            {
                "date": snap.date.isoformat(),
                "occupied": snap.occupied_count,
                "free": snap.free_count,
            }
            for snap in snapshots
        ]

        return Response(
            {
                "current": {
                    "total": total_storage,
                    "total_storage_locations": total_storage,
                    "occupied": occupied,
                    "free": free,
                },
                "history": history,
            }
        )
