from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count
from django.http import JsonResponse
from django.utils import timezone

from .forms import (
    CustomLoginForm, HouseholdForm, WasteBinForm, CollectionTruckForm,
    RouteForm, TruckRouteForm, RecyclingCenterForm, WasteCollectionForm,
    DistrictForm, SectorForm, CellForm
)
from .models import (
    District, Sector, Cell, Household, WasteBin,
    CollectionTruck, Route, TruckRoute, RecyclingCenter, WasteCollection
)
from .decorators import (
    group_required, admin_or_manager_required,
    officer_required, analyst_required, get_user_role
)


# ─── PUBLIC VIEWS ──────────────────────────────────────────────────────────────

def landing(request):
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')
    return render(request, 'landing.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')
    form = CustomLoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f"Welcome back, {user.get_full_name() or user.username}!")
        return redirect('dashboard_redirect')
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out securely.")
    return redirect('landing')


# ─── DASHBOARD ROUTER ──────────────────────────────────────────────────────────

@login_required
def dashboard_redirect(request):
    role = get_user_role(request.user)
    role_map = {
        'Admin': 'admin_dashboard',
        'Data Manager': 'manager_dashboard',
        'Operational Officer': 'officer_dashboard',
        'Analyst': 'analyst_dashboard',
    }
    return redirect(role_map.get(role, 'analyst_dashboard'))


# ─── ADMIN DASHBOARD ───────────────────────────────────────────────────────────

@login_required
@group_required('Admin')
def admin_dashboard(request):
    stats = {
        'districts': District.objects.count(),
        'households': Household.objects.count(),
        'trucks': CollectionTruck.objects.count(),
        'centers': RecyclingCenter.objects.count(),
        'collections': WasteCollection.objects.count(),
        'total_weight': WasteCollection.objects.aggregate(t=Sum('weight'))['t'] or 0,
        'bins': WasteBin.objects.count(),
        'routes': Route.objects.count(),
    }
    recent_collections = WasteCollection.objects.select_related(
        'bin__household', 'center', 'truck_route__truck'
    ).order_by('-collection_date')[:10]

    waste_by_district = []
    for d in District.objects.all():
        total = WasteCollection.objects.filter(
            bin__household__cell__sector__district=d
        ).aggregate(t=Sum('weight'))['t'] or 0
        waste_by_district.append({'district': d.get_d_name_display(), 'total': float(total)})

    return render(request, 'dashboards/admin.html', {
        'stats': stats,
        'recent_collections': recent_collections,
        'waste_by_district': waste_by_district,
        'role': 'Admin',
    })


# ─── DATA MANAGER DASHBOARD ────────────────────────────────────────────────────

@login_required
@group_required('Admin', 'Data Manager')
def manager_dashboard(request):
    stats = {
        'trucks': CollectionTruck.objects.count(),
        'routes': Route.objects.count(),
        'truck_routes': TruckRoute.objects.count(),
        'centers': RecyclingCenter.objects.count(),
        'collections': WasteCollection.objects.count(),
        'total_weight': WasteCollection.objects.aggregate(t=Sum('weight'))['t'] or 0,
    }
    trucks = CollectionTruck.objects.all()
    centers = RecyclingCenter.objects.all()
    recent_collections = WasteCollection.objects.select_related(
        'center', 'truck_route__truck', 'truck_route__route'
    ).order_by('-collection_date')[:8]

    waste_by_district = []
    for d in District.objects.all():
        total = WasteCollection.objects.filter(
            bin__household__cell__sector__district=d
        ).aggregate(t=Sum('weight'))['t'] or 0
        waste_by_district.append({'district': d.get_d_name_display(), 'total': float(total)})

    return render(request, 'dashboards/manager.html', {
        'stats': stats,
        'trucks': trucks,
        'centers': centers,
        'recent_collections': recent_collections,
        'waste_by_district': waste_by_district,
        'role': 'Data Manager',
    })


# ─── OFFICER DASHBOARD ─────────────────────────────────────────────────────────

@login_required
@group_required('Admin', 'Operational Officer')
def officer_dashboard(request):
    recent_collections = WasteCollection.objects.select_related(
        'bin__household__cell__sector__district', 'center'
    ).order_by('-collection_date')[:10]

    collection_form = WasteCollectionForm()
    household_form = HouseholdForm()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add_collection':
            collection_form = WasteCollectionForm(request.POST)
            if collection_form.is_valid():
                collection_form.save()
                messages.success(request, "Waste collection recorded successfully!")
                return redirect('officer_dashboard')
        elif action == 'add_household':
            household_form = HouseholdForm(request.POST)
            if household_form.is_valid():
                household_form.save()
                messages.success(request, "Household added successfully!")
                return redirect('officer_dashboard')

    stats = {
        'households': Household.objects.count(),
        'bins': WasteBin.objects.count(),
        'collections_today': WasteCollection.objects.filter(
            collection_date=timezone.now().date()
        ).count(),
        'total_weight': WasteCollection.objects.aggregate(t=Sum('weight'))['t'] or 0,
    }

    return render(request, 'dashboards/officer.html', {
        'stats': stats,
        'recent_collections': recent_collections,
        'collection_form': collection_form,
        'household_form': household_form,
        'role': 'Operational Officer',
    })


# ─── ANALYST DASHBOARD ─────────────────────────────────────────────────────────

@login_required
@group_required('Admin', 'Analyst', 'Data Manager', 'Operational Officer')
def analyst_dashboard(request):
    waste_by_district = []
    for d in District.objects.all():
        total = WasteCollection.objects.filter(
            bin__household__cell__sector__district=d
        ).aggregate(t=Sum('weight'))['t'] or 0
        waste_by_district.append({'district': d.get_d_name_display(), 'total': float(total)})

    # Monthly trend (last 6 months)
    from datetime import timedelta
    today = timezone.now().date()
    monthly_data = []
    for i in range(5, -1, -1):
        month_start = (today.replace(day=1) - timedelta(days=i * 30))
        label = month_start.strftime('%b %Y')
        total = WasteCollection.objects.filter(
            collection_date__year=month_start.year,
            collection_date__month=month_start.month
        ).aggregate(t=Sum('weight'))['t'] or 0
        monthly_data.append({'month': label, 'total': float(total)})

    # Waste by type via bins
    type_data = WasteBin.objects.values('type').annotate(
        total=Sum('collections__weight')
    ).order_by('-total')
    type_data = [{'type': t['type'] or 'Unknown', 'total': float(t['total'] or 0)} for t in type_data]

    stats = {
        'total_collected': WasteCollection.objects.aggregate(t=Sum('weight'))['t'] or 0,
        'districts': District.objects.count(),
        'centers': RecyclingCenter.objects.count(),
        'households': Household.objects.count(),
    }

    return render(request, 'dashboards/analyst.html', {
        'stats': stats,
        'waste_by_district': waste_by_district,
        'monthly_data': monthly_data,
        'type_data': type_data,
        'role': 'Analyst',
    })


# ─── CRUD: DISTRICTS ───────────────────────────────────────────────────────────

@login_required
@group_required('Admin')
def district_list(request):
    districts = District.objects.all()
    return render(request, 'crud/district_list.html', {'districts': districts})

@login_required
@group_required('Admin')
def district_create(request):
    form = DistrictForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "District created!")
        return redirect('district_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Add District'})

@login_required
@group_required('Admin')
def district_update(request, pk):
    obj = get_object_or_404(District, pk=pk)
    form = DistrictForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, "District updated!")
        return redirect('district_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Edit District', 'obj': obj})

@login_required
@group_required('Admin')
def district_delete(request, pk):
    obj = get_object_or_404(District, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, "District deleted.")
        return redirect('district_list')
    return render(request, 'crud/confirm_delete.html', {'obj': obj, 'type': 'District'})


# ─── CRUD: SECTORS ─────────────────────────────────────────────────────────────

@login_required
@group_required('Admin')
def sector_list(request):
    sectors = Sector.objects.select_related('district').all()
    return render(request, 'crud/sector_list.html', {'sectors': sectors})

@login_required
@group_required('Admin')
def sector_create(request):
    form = SectorForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Sector created!")
        return redirect('sector_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Add Sector'})

@login_required
@group_required('Admin')
def sector_update(request, pk):
    obj = get_object_or_404(Sector, pk=pk)
    form = SectorForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, "Sector updated!")
        return redirect('sector_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Edit Sector', 'obj': obj})

@login_required
@group_required('Admin')
def sector_delete(request, pk):
    obj = get_object_or_404(Sector, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, "Sector deleted.")
        return redirect('sector_list')
    return render(request, 'crud/confirm_delete.html', {'obj': obj, 'type': 'Sector'})


# ─── CRUD: CELLS ───────────────────────────────────────────────────────────────

@login_required
@group_required('Admin')
def cell_list(request):
    cells = Cell.objects.select_related('sector__district').all()
    return render(request, 'crud/cell_list.html', {'cells': cells})

@login_required
@group_required('Admin')
def cell_create(request):
    form = CellForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Cell created!")
        return redirect('cell_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Add Cell'})

@login_required
@group_required('Admin')
def cell_update(request, pk):
    obj = get_object_or_404(Cell, pk=pk)
    form = CellForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, "Cell updated!")
        return redirect('cell_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Edit Cell', 'obj': obj})

@login_required
@group_required('Admin')
def cell_delete(request, pk):
    obj = get_object_or_404(Cell, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, "Cell deleted.")
        return redirect('cell_list')
    return render(request, 'crud/confirm_delete.html', {'obj': obj, 'type': 'Cell'})


# ─── CRUD: HOUSEHOLDS ──────────────────────────────────────────────────────────

@login_required
@officer_required
def household_list(request):
    households = Household.objects.select_related('cell__sector__district').all()
    return render(request, 'crud/household_list.html', {'households': households})


@login_required
@officer_required
def household_create(request):
    form = HouseholdForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Household created!")
        return redirect('household_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Add Household'})


@login_required
@officer_required
def household_update(request, pk):
    obj = get_object_or_404(Household, pk=pk)
    form = HouseholdForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, "Household updated!")
        return redirect('household_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Edit Household', 'obj': obj})


@login_required
@officer_required
def household_delete(request, pk):
    obj = get_object_or_404(Household, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, "Household deleted.")
        return redirect('household_list')
    return render(request, 'crud/confirm_delete.html', {'obj': obj, 'type': 'Household'})


# ─── CRUD: WASTE BINS ──────────────────────────────────────────────────────────

@login_required
@officer_required
def wastebin_list(request):
    bins = WasteBin.objects.select_related('household__cell__sector__district').all()
    return render(request, 'crud/wastebin_list.html', {'bins': bins})


@login_required
@officer_required
def wastebin_create(request):
    form = WasteBinForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Waste bin created!")
        return redirect('wastebin_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Add Waste Bin'})


@login_required
@officer_required
def wastebin_update(request, pk):
    obj = get_object_or_404(WasteBin, pk=pk)
    form = WasteBinForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, "Waste bin updated!")
        return redirect('wastebin_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Edit Waste Bin', 'obj': obj})


@login_required
@officer_required
def wastebin_delete(request, pk):
    obj = get_object_or_404(WasteBin, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, "Waste bin deleted.")
        return redirect('wastebin_list')
    return render(request, 'crud/confirm_delete.html', {'obj': obj, 'type': 'Waste Bin'})


# ─── CRUD: COLLECTION TRUCKS ───────────────────────────────────────────────────

@login_required
@admin_or_manager_required
def truck_list(request):
    trucks = CollectionTruck.objects.all()
    return render(request, 'crud/truck_list.html', {'trucks': trucks})


@login_required
@admin_or_manager_required
def truck_create(request):
    form = CollectionTruckForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Truck registered!")
        return redirect('truck_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Register Truck'})


@login_required
@admin_or_manager_required
def truck_update(request, pk):
    obj = get_object_or_404(CollectionTruck, pk=pk)
    form = CollectionTruckForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, "Truck updated!")
        return redirect('truck_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Edit Truck', 'obj': obj})


@login_required
@admin_or_manager_required
def truck_delete(request, pk):
    obj = get_object_or_404(CollectionTruck, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, "Truck removed.")
        return redirect('truck_list')
    return render(request, 'crud/confirm_delete.html', {'obj': obj, 'type': 'Truck'})


# ─── CRUD: ROUTES ──────────────────────────────────────────────────────────────

@login_required
@admin_or_manager_required
def route_list(request):
    routes = Route.objects.all()
    return render(request, 'crud/route_list.html', {'routes': routes})


@login_required
@admin_or_manager_required
def route_create(request):
    form = RouteForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Route created!")
        return redirect('route_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Create Route'})


@login_required
@admin_or_manager_required
def route_update(request, pk):
    obj = get_object_or_404(Route, pk=pk)
    form = RouteForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, "Route updated!")
        return redirect('route_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Edit Route', 'obj': obj})


@login_required
@admin_or_manager_required
def route_delete(request, pk):
    obj = get_object_or_404(Route, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, "Route deleted.")
        return redirect('route_list')
    return render(request, 'crud/confirm_delete.html', {'obj': obj, 'type': 'Route'})


# ─── CRUD: TRUCK ROUTES ────────────────────────────────────────────────────────

@login_required
@admin_or_manager_required
def truckroute_list(request):
    truckroutes = TruckRoute.objects.select_related('truck', 'route').all()
    return render(request, 'crud/truckroute_list.html', {'truckroutes': truckroutes})


@login_required
@admin_or_manager_required
def truckroute_create(request):
    form = TruckRouteForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Truck Route created!")
        return redirect('truckroute_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Create Truck Route'})


@login_required
@admin_or_manager_required
def truckroute_update(request, pk):
    obj = get_object_or_404(TruckRoute, pk=pk)
    form = TruckRouteForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, "Truck Route updated!")
        return redirect('truckroute_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Edit Truck Route', 'obj': obj})


@login_required
@admin_or_manager_required
def truckroute_delete(request, pk):
    obj = get_object_or_404(TruckRoute, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, "Truck Route deleted.")
        return redirect('truckroute_list')
    return render(request, 'crud/confirm_delete.html', {'obj': obj, 'type': 'Truck Route'})


# ─── CRUD: RECYCLING CENTERS ───────────────────────────────────────────────────

@login_required
@admin_or_manager_required
def center_list(request):
    centers = RecyclingCenter.objects.all()
    return render(request, 'crud/center_list.html', {'centers': centers})


@login_required
@admin_or_manager_required
def center_create(request):
    form = RecyclingCenterForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Recycling centre created!")
        return redirect('center_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Add Recycling Center'})


@login_required
@admin_or_manager_required
def center_update(request, pk):
    obj = get_object_or_404(RecyclingCenter, pk=pk)
    form = RecyclingCenterForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, "Recycling centre updated!")
        return redirect('center_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Edit Recycling Center', 'obj': obj})


@login_required
@group_required('Admin')  # Data Managers CANNOT delete recycling centers
def center_delete(request, pk):
    obj = get_object_or_404(RecyclingCenter, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, "Recycling centre removed.")
        return redirect('center_list')
    return render(request, 'crud/confirm_delete.html', {'obj': obj, 'type': 'Recycling Center'})


# ─── CRUD: WASTE COLLECTIONS ───────────────────────────────────────────────────

@login_required
@group_required('Admin', 'Operational Officer', 'Data Manager')
def collection_list(request):
    collections = WasteCollection.objects.select_related(
        'bin__household', 'truck_route__truck', 'truck_route__route', 'center'
    ).order_by('-collection_date')
    return render(request, 'crud/collection_list.html', {'collections': collections})


@login_required
@group_required('Admin', 'Operational Officer', 'Data Manager')
def collection_create(request):
    form = WasteCollectionForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Collection event recorded!")
        return redirect('collection_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Record New Collection'})


@login_required
@group_required('Admin', 'Operational Officer', 'Data Manager')
def collection_update(request, pk):
    obj = get_object_or_404(WasteCollection, pk=pk)
    form = WasteCollectionForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, "Collection updated!")
        return redirect('collection_list')
    return render(request, 'crud/household_form.html', {'form': form, 'title': 'Edit Collection', 'obj': obj})


@login_required
@group_required('Admin', 'Data Manager')
def collection_delete(request, pk):
    obj = get_object_or_404(WasteCollection, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, "Collection record deleted.")
        return redirect('collection_list')
    return render(request, 'crud/confirm_delete.html', {'obj': obj, 'type': 'Waste Collection'})
