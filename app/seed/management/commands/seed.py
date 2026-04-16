from datetime import date, timedelta
from decimal import Decimal

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone

from app.accounts.models import CustomUser, Role
from app.drivers.models import Driver
from app.operations.models import (
    Fueling,
    FuelType,
    Maintenance,
    MaintenanceType,
    Movement,
    MovementStatus,
)
from app.vehicles.models import Vehicle, VehicleStatus


class Command(BaseCommand):
    help = "Popula o banco com dados de teste"

    def handle(self, *args, **options):
        self.stdout.write("Criando dados de teste...")

        admin = CustomUser.objects.create_superuser(
            email="admin@frota.com", password="admin123", name="Administrador"
        )

        gestor = CustomUser.objects.create_user(
            email="gestor@frota.com", password="gestor123",
            name="Carlos Gestor", role=Role.GESTOR,
        )

        motorista_user_1 = CustomUser.objects.create_user(
            email="joao@frota.com", password="motorista123",
            name="Joao Silva", role=Role.MOTORISTA,
        )
        motorista_user_2 = CustomUser.objects.create_user(
            email="maria@frota.com", password="motorista123",
            name="Maria Santos", role=Role.MOTORISTA,
        )
        motorista_user_3 = CustomUser.objects.create_user(
            email="pedro@frota.com", password="motorista123",
            name="Pedro Oliveira", role=Role.MOTORISTA,
        )

        driver_1 = Driver.objects.create(
            user=motorista_user_1, name="Joao Silva",
            cpf="529.982.247-25",
            cnh_expiry=date.today() + timedelta(days=365),
            phone="11999990001",
        )
        driver_2 = Driver.objects.create(
            user=motorista_user_2, name="Maria Santos",
            cpf="418.281.990-02",
            cnh_expiry=date.today() + timedelta(days=15),
            phone="11999990002",
        )
        driver_3 = Driver.objects.create(
            user=motorista_user_3, name="Pedro Oliveira",
            cpf="752.443.120-40",
            cnh_expiry=date.today() + timedelta(days=180),
            phone="11999990003",
        )

        vehicle_1 = Vehicle.objects.create(
            plate="ABC-1234", model="Gol", brand="Volkswagen",
            year=2022, current_km=Decimal("55000.0"),
            status=VehicleStatus.AVAILABLE,
        )
        vehicle_2 = Vehicle.objects.create(
            plate="DEF-5678", model="Onix", brand="Chevrolet",
            year=2023, current_km=Decimal("32000.0"),
            status=VehicleStatus.AVAILABLE,
        )
        vehicle_3 = Vehicle.objects.create(
            plate="GHI9J01", model="HB20", brand="Hyundai",
            year=2024, current_km=Decimal("12000.0"),
            status=VehicleStatus.AVAILABLE,
        )
        vehicle_4 = Vehicle.objects.create(
            plate="JKL-2345", model="Strada", brand="Fiat",
            year=2021, current_km=Decimal("78000.0"),
            status=VehicleStatus.UNAVAILABLE,
        )
        vehicle_5 = Vehicle.objects.create(
            plate="MNO3P45", model="Hilux", brand="Toyota",
            year=2023, current_km=Decimal("45000.0"),
            status=VehicleStatus.IN_MAINTENANCE,
        )

        fake_photo = ContentFile(b"fake-photo-content", name="seed_photo.jpg")

        Movement.objects.create(
            driver=driver_1, vehicle=vehicle_1,
            destination="Sao Paulo",
            departure_km=Decimal("50000.0"),
            return_km=Decimal("50500.0"),
            departure_photo=fake_photo,
            return_photo=ContentFile(b"fake", name="return1.jpg"),
            departed_at=timezone.now() - timedelta(days=5),
            returned_at=timezone.now() - timedelta(days=4),
            status=MovementStatus.CLOSED,
        )

        Movement.objects.create(
            driver=driver_2, vehicle=vehicle_2,
            destination="Campinas",
            departure_km=Decimal("30000.0"),
            return_km=Decimal("30200.0"),
            departure_photo=ContentFile(b"fake", name="dep2.jpg"),
            return_photo=ContentFile(b"fake", name="return2.jpg"),
            departed_at=timezone.now() - timedelta(days=3),
            returned_at=timezone.now() - timedelta(days=2),
            status=MovementStatus.CLOSED,
        )

        Movement.objects.create(
            driver=driver_3, vehicle=vehicle_4,
            destination="Santos",
            departure_km=Decimal("78000.0"),
            departure_photo=ContentFile(b"fake", name="dep3.jpg"),
            departed_at=timezone.now() - timedelta(hours=6),
            status=MovementStatus.OPEN,
        )

        Fueling.objects.create(
            driver=driver_1, vehicle=vehicle_1,
            liters=Decimal("42.50"), fuel_price=Decimal("5.89"),
            total_cost=Decimal("250.33"), fuel_type=FuelType.GASOLINE,
        )

        Fueling.objects.create(
            driver=driver_2, vehicle=vehicle_2,
            liters=Decimal("38.00"), fuel_price=Decimal("4.29"),
            total_cost=Decimal("163.02"), fuel_type=FuelType.ETHANOL,
        )

        Maintenance.objects.create(
            vehicle=vehicle_5, registered_by=gestor,
            type=MaintenanceType.PREVENTIVE,
            description="Troca de oleo e filtros",
            cost=Decimal("450.00"),
            started_at=date.today() - timedelta(days=2),
        )

        self.stdout.write(self.style.SUCCESS("Dados de teste criados com sucesso!"))
        self.stdout.write("  Admin: admin@frota.com / admin123")
        self.stdout.write("  Gestor: gestor@frota.com / gestor123")
        self.stdout.write("  Motoristas: joao/maria/pedro@frota.com / motorista123")
