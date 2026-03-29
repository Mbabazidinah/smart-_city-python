from django.contrib import admin
from .models import (
    District, Sector, Cell, Household, WasteBin,
    CollectionTruck, Route, TruckRoute, RecyclingCenter, WasteCollection
)


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ('district_id', 'd_name')
    search_fields = ('d_name',)


@admin.register(Sector)
class SectorAdmin(admin.ModelAdmin):
    list_display = ('sector_id', 's_name', 'district')
    list_filter = ('district',)
    search_fields = ('s_name',)


@admin.register(Cell)
class CellAdmin(admin.ModelAdmin):
    list_display = ('cell_id', 'c_name', 'sector')
    list_filter = ('sector__district',)
    search_fields = ('c_name',)


@admin.register(Household)
class HouseholdAdmin(admin.ModelAdmin):
    list_display = ('household_id', 'resident_name', 'contact', 'cell')
    list_filter = ('cell__sector__district',)
    search_fields = ('resident_name', 'contact')


@admin.register(WasteBin)
class WasteBinAdmin(admin.ModelAdmin):
    list_display = ('bin_id', 'type', 'capacity', 'location', 'household')
    list_filter = ('type',)
    search_fields = ('location', 'type')


@admin.register(CollectionTruck)
class CollectionTruckAdmin(admin.ModelAdmin):
    list_display = ('truck_id', 'plate_number', 'driver_name', 'capacity')
    search_fields = ('plate_number', 'driver_name')


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ('route_id', 'start_point', 'end_point', 'schedule')
    list_filter = ('schedule',)


@admin.register(TruckRoute)
class TruckRouteAdmin(admin.ModelAdmin):
    list_display = ('truckroute_id', 'truck', 'route')
    list_filter = ('truck', 'route')


@admin.register(RecyclingCenter)
class RecyclingCenterAdmin(admin.ModelAdmin):
    list_display = ('center_id', 'name', 'location', 'capacity')
    search_fields = ('name', 'location')


@admin.register(WasteCollection)
class WasteCollectionAdmin(admin.ModelAdmin):
    list_display = ('collection_id', 'collection_date', 'weight', 'bin', 'truck_route', 'center')
    list_filter = ('collection_date', 'center')
    date_hierarchy = 'collection_date'
