import os
import random
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User
from warehouse.models import ActivityLog, OccupancySnapshot, Pallet, Shuttle, StorageLocation

from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Seed demo data: users, warehouse locations, shuttle, sample pallets, and occupancy history."

    def handle(self, *args, **options):
        self.stdout.write("Seeding demo data...")

        # --- Create warehouse locations (5x5 grid) ---
        columns = ["A", "B", "C", "D", "E"]
        rows = [1, 2, 3, 4, 5]
        for col in columns:
            for row in rows:
                is_transfer = col == "A" and row == 1
                StorageLocation.objects.get_or_create(
                    column=col,
                    row=row,
                    defaults={"is_transfer_point": is_transfer},
                )
        self.stdout.write(self.style.SUCCESS("  ✓ 25 warehouse locations created"))

        # --- Create demo users ---
        admin_username = os.environ.get("EVAL_ADMIN_USERNAME")
        admin_password = os.environ.get("EVAL_ADMIN_PASSWORD")
        auditor_username = os.environ.get("EVAL_AUDITOR_USERNAME")
        auditor_password = os.environ.get("EVAL_AUDITOR_PASSWORD")
        tech_username = os.environ.get("EVAL_TECHNICIAN_USERNAME")
        tech_password = os.environ.get("EVAL_TECHNICIAN_PASSWORD")

        required_values = {
            "EVAL_ADMIN_USERNAME": admin_username,
            "EVAL_ADMIN_PASSWORD": admin_password,
            "EVAL_AUDITOR_USERNAME": auditor_username,
            "EVAL_AUDITOR_PASSWORD": auditor_password,
            "EVAL_TECHNICIAN_USERNAME": tech_username,
            "EVAL_TECHNICIAN_PASSWORD": tech_password,
        }
        missing = [name for name, value in required_values.items() if not value]
        if missing:
            raise CommandError("Missing environment values: " + ", ".join(missing))

        admin_user, created = User.objects.update_or_create(
            username=admin_username,
            defaults={
                "role": User.ROLE_ADMIN,
                "is_staff": True,
                "is_superuser": True,
                "email": f"{admin_username}@warehouse.local",
                "first_name": "Admin",
                "last_name": "User",
            },
        )
        admin_user.set_password(admin_password)
        admin_user.save()

        auditor_user, created = User.objects.update_or_create(
            username=auditor_username,
            defaults={
                "role": User.ROLE_AUDITOR,
                "is_staff": False,
                "email": f"{auditor_username}@warehouse.local",
                "first_name": "Auditor",
                "last_name": "User",
            },
        )
        auditor_user.set_password(auditor_password)
        auditor_user.save()

        tech_user, created = User.objects.update_or_create(
            username=tech_username,
            defaults={
                "role": User.ROLE_TECHNICIAN,
                "is_staff": False,
                "email": f"{tech_username}@warehouse.local",
                "first_name": "Technician",
                "last_name": "User",
            },
        )
        tech_user.set_password(tech_password)
        tech_user.save()

        self.stdout.write(self.style.SUCCESS("  ✓ Demo users created"))

        # --- Create shuttle ---
        Shuttle.objects.update_or_create(
            identifier="SH-001",
            defaults={
                "status": "idle",
                "battery_percentage": 85,
            },
        )
        self.stdout.write(self.style.SUCCESS("  ✓ Shuttle SH-001 created"))

        # --- Create sample pallets ---
        sample_pallets = [
            {"pallet_number": "PLT-001", "barcode": "BC-10001", "item_name": "Electronic Components", "quantity": 150, "location": "B2"},
            {"pallet_number": "PLT-002", "barcode": "BC-10002", "item_name": "Steel Bolts M8", "quantity": 500, "location": "B4"},
            {"pallet_number": "PLT-003", "barcode": "BC-10003", "item_name": "Copper Wire Spools", "quantity": 75, "location": "C1"},
            {"pallet_number": "PLT-004", "barcode": "BC-10004", "item_name": "Plastic Containers", "quantity": 200, "location": "C3"},
            {"pallet_number": "PLT-005", "barcode": "BC-10005", "item_name": "Rubber Gaskets", "quantity": 1000, "location": "D1"},
            {"pallet_number": "PLT-006", "barcode": "BC-10006", "item_name": "Aluminum Sheets", "quantity": 50, "location": "D3"},
            {"pallet_number": "PLT-007", "barcode": "BC-10007", "item_name": "LED Light Panels", "quantity": 120, "location": "D5"},
            {"pallet_number": "PLT-008", "barcode": "BC-10008", "item_name": "Packaging Tape Rolls", "quantity": 300, "location": "E2"},
            {"pallet_number": "PLT-009", "barcode": "BC-10009", "item_name": "Safety Helmets", "quantity": 80, "location": "E4"},
            {"pallet_number": "PLT-010", "barcode": "BC-10010", "item_name": "Hydraulic Hoses", "quantity": 45, "location": "A3"},
        ]

        # --- Create sample pallets (only if database has no pallets yet) ---
        if Pallet.objects.exists():
            self.stdout.write(self.style.SUCCESS("  ✓ Existing pallets preserved (skipping sample pallet seed)"))
        else:
            for pallet_data in sample_pallets:
                loc_code = pallet_data["location"]
                col = loc_code[0]
                row = int(loc_code[1])
                location = StorageLocation.objects.get(column=col, row=row) 

                pallet, created = Pallet.objects.get_or_create(
                    pallet_number=pallet_data["pallet_number"],
                    defaults={
                        "barcode": pallet_data["barcode"],
                        "item_name": pallet_data["item_name"],
                        "quantity": pallet_data["quantity"],
                        "location": location,
                        "loaded_by": tech_user,
                    },
                )

                if created:
                    ActivityLog.objects.get_or_create(
                        action="load",
                        pallet_number=pallet.pallet_number,
                        location_label=location.label,
                        defaults={
                            "barcode": pallet.barcode,
                            "item_name": pallet.item_name,
                            "quantity": pallet.quantity,
                            "user": tech_user,
                        },
                    )

            self.stdout.write(self.style.SUCCESS("  ✓ 10 sample pallets loaded"))

        # --- Create 7-day occupancy snapshots ---
        today = date.today()
        occupancy_values = [6, 7, 8, 9, 8, 10, 10]
        total_storage = 24  # 25 locations minus A1 transfer point

        for i in range(7):
            snap_date = today - timedelta(days=6 - i)
            occupied = occupancy_values[i]
            free = total_storage - occupied
            OccupancySnapshot.objects.update_or_create(
                date=snap_date,
                defaults={
                    "occupied_count": occupied,
                    "free_count": free,
                },
            )

        self.stdout.write(self.style.SUCCESS("  ✓ 7-day occupancy history created"))
        self.stdout.write(self.style.SUCCESS("Demo data seeding complete!"))
