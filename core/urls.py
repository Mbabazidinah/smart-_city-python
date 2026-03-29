from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('', views.landing, name='landing'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard router
    path('dashboard/', views.dashboard_redirect, name='dashboard_redirect'),

    # Role dashboards
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/manager/', views.manager_dashboard, name='manager_dashboard'),
    path('dashboard/officer/', views.officer_dashboard, name='officer_dashboard'),
    # Districts
    path('districts/', views.district_list, name='district_list'),
    path('districts/new/', views.district_create, name='district_create'),
    path('districts/<int:pk>/edit/', views.district_update, name='district_update'),
    path('districts/<int:pk>/delete/', views.district_delete, name='district_delete'),

    # Sectors
    path('sectors/', views.sector_list, name='sector_list'),
    path('sectors/new/', views.sector_create, name='sector_create'),
    path('sectors/<int:pk>/edit/', views.sector_update, name='sector_update'),
    path('sectors/<int:pk>/delete/', views.sector_delete, name='sector_delete'),

    # Cells
    path('cells/', views.cell_list, name='cell_list'),
    path('cells/new/', views.cell_create, name='cell_create'),
    path('cells/<int:pk>/edit/', views.cell_update, name='cell_update'),
    path('cells/<int:pk>/delete/', views.cell_delete, name='cell_delete'),

    # Households
    path('households/', views.household_list, name='household_list'),
    path('households/new/', views.household_create, name='household_create'),
    path('households/<int:pk>/edit/', views.household_update, name='household_update'),
    path('households/<int:pk>/delete/', views.household_delete, name='household_delete'),

    # Waste Bins
    path('bins/', views.wastebin_list, name='wastebin_list'),
    path('bins/new/', views.wastebin_create, name='wastebin_create'),
    path('bins/<int:pk>/edit/', views.wastebin_update, name='wastebin_update'),
    path('bins/<int:pk>/delete/', views.wastebin_delete, name='wastebin_delete'),

    # Trucks
    path('trucks/', views.truck_list, name='truck_list'),
    path('trucks/new/', views.truck_create, name='truck_create'),
    path('trucks/<int:pk>/edit/', views.truck_update, name='truck_update'),
    path('trucks/<int:pk>/delete/', views.truck_delete, name='truck_delete'),

    # Routes
    path('routes/', views.route_list, name='route_list'),
    path('routes/new/', views.route_create, name='route_create'),
    path('routes/<int:pk>/edit/', views.route_update, name='route_update'),
    path('routes/<int:pk>/delete/', views.route_delete, name='route_delete'),

    # Truck Routes
    path('truckroutes/', views.truckroute_list, name='truckroute_list'),
    path('truckroutes/new/', views.truckroute_create, name='truckroute_create'),
    path('truckroutes/<int:pk>/edit/', views.truckroute_update, name='truckroute_update'),
    path('truckroutes/<int:pk>/delete/', views.truckroute_delete, name='truckroute_delete'),

    # Recycling Centers
    path('centers/', views.center_list, name='center_list'),
    path('centers/new/', views.center_create, name='center_create'),
    path('centers/<int:pk>/edit/', views.center_update, name='center_update'),
    path('centers/<int:pk>/delete/', views.center_delete, name='center_delete'),

    # Waste Collections
    path('collections/', views.collection_list, name='collection_list'),
    path('collections/new/', views.collection_create, name='collection_create'),
    path('collections/<int:pk>/edit/', views.collection_update, name='collection_update'),
    path('collections/<int:pk>/delete/', views.collection_delete, name='collection_delete'),
]
