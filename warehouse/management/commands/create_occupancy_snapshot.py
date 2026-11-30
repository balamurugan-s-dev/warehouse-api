from datetime import date

from django.core.management.base import BaseCommand

from warehouse.models import OccupancySnapshot, Pallet, StorageLocation


class Command(BaseCommand):
    help = "Take a snapshot of current warehouse occupancy for the daily chart."

    def handle(self, *args, **options):
        total_storage = StorageLocation.objects.filter(is_transfer_point=False).count()
        occupied = Pallet.objects.filter(location__is_transfer_point=False).count()
        free = total_storage - occupied

        snapshot, created = OccupancySnapshot.objects.update_or_create(
            date=date.today(),
            defaults={
                "occupied_count": occupied,
                "free_count": free,
            },
        )

        action = "Created" if created else "Updated"
        self.stdout.write(
            self.style.SUCCESS(
                f"{action} occupancy snapshot for {date.today()}: "
                f"{occupied} occupied, {free} free"
            )
        )
