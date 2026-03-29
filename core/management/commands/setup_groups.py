"""
Management command: python manage.py setup_groups
Creates the four RBAC groups and a default admin user.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group, Permission
from django.contrib.contenttypes.models import ContentType
from core.models import (
    District, Sector, Cell, Household, WasteBin,
    CollectionTruck, Route, TruckRoute, RecyclingCenter, WasteCollection
)


def get_model_permissions(model, actions=('view', 'add', 'change', 'delete')):
    ct = ContentType.objects.get_for_model(model)
    return Permission.objects.filter(content_type=ct, codename__in=[
        f'{action}_{model._meta.model_name}' for action in actions
    ])


class Command(BaseCommand):
    help = 'Create RBAC groups and a default superuser (admin/admin123)'

    def handle(self, *args, **options):
        self.stdout.write('Setting up groups...')

        ALL_MODELS = [
            District, Sector, Cell, Household, WasteBin,
            CollectionTruck, Route, TruckRoute, RecyclingCenter, WasteCollection
        ]

        # ── Admin group ───────────────────────────────────────────────────────
        admin_group, _ = Group.objects.get_or_create(name='Admin')
        for model in ALL_MODELS:
            admin_group.permissions.add(*get_model_permissions(model))
        self.stdout.write('  [OK] Admin')

        # ── Operational Officer ────────────────────────────────────────────────
        officer_group, _ = Group.objects.get_or_create(name='Operational Officer')
        for model in [Household, WasteBin, WasteCollection]:
            officer_group.permissions.add(*get_model_permissions(model))
        # View-only on other tables
        for model in [District, Sector, Cell, CollectionTruck, Route, TruckRoute, RecyclingCenter]:
            officer_group.permissions.add(*get_model_permissions(model, ('view',)))
        self.stdout.write('  [OK] Operational Officer')

        # ── Data Manager ──────────────────────────────────────────────────────
        manager_group, _ = Group.objects.get_or_create(name='Data Manager')
        for model in [CollectionTruck, Route, TruckRoute, WasteCollection]:
            manager_group.permissions.add(*get_model_permissions(model))
        # No delete on RecyclingCenter
        manager_group.permissions.add(
            *get_model_permissions(RecyclingCenter, ('view', 'add', 'change'))
        )
        for model in [District, Sector, Cell, Household, WasteBin]:
            manager_group.permissions.add(*get_model_permissions(model, ('view',)))
        self.stdout.write('  [OK] Data Manager')

        # ── Analyst ───────────────────────────────────────────────────────────
        analyst_group, _ = Group.objects.get_or_create(name='Analyst')
        for model in ALL_MODELS:
            analyst_group.permissions.add(*get_model_permissions(model, ('view',)))
        self.stdout.write('  [OK] Analyst')

        # ── Default superuser ─────────────────────────────────────────────────
        if not User.objects.filter(username='admin').exists():
            u = User.objects.create_superuser(
                username='admin',
                email='admin@wastewise.rw',
                password='admin123'
            )
            self.stdout.write(f'  [OK] Superuser created: admin / admin123')
        else:
            self.stdout.write('  [--] Superuser "admin" already exists')

        # ── Sample role users ─────────────────────────────────────────────────
        samples = [
            ('officer', 'officer123', 'Operational Officer'),
            ('manager', 'manager123', 'Data Manager'),
            ('analyst', 'analyst123', 'Analyst'),
        ]
        for username, password, group_name in samples:
            if not User.objects.filter(username=username).exists():
                u = User.objects.create_user(username=username, password=password)
                u.groups.add(Group.objects.get(name=group_name))
                self.stdout.write(f'  [OK] User {username} / {password} -> {group_name}')
            else:
                self.stdout.write(f'  [--] User "{username}" already exists')

        self.stdout.write(self.style.SUCCESS('\\nAll groups and users set up successfully!'))
