from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import (
    Household, WasteBin, CollectionTruck, Route,
    TruckRoute, RecyclingCenter, WasteCollection, District, Sector, Cell
)


class CustomLoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Username',
            'autofocus': True
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Password'
        })
    )


class DistrictForm(forms.ModelForm):
    class Meta:
        model = District
        fields = ['d_name']
        widgets = {
            'd_name': forms.Select(attrs={'class': 'form-select'}),
        }


class SectorForm(forms.ModelForm):
    class Meta:
        model = Sector
        fields = ['district', 's_name']
        widgets = {
            'district': forms.Select(attrs={'class': 'form-select'}),
            's_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Sector name'}),
        }


class CellForm(forms.ModelForm):
    class Meta:
        model = Cell
        fields = ['sector', 'c_name']
        widgets = {
            'sector': forms.Select(attrs={'class': 'form-select'}),
            'c_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Cell name'}),
        }



class HouseholdForm(forms.ModelForm):
    class Meta:
        model = Household
        fields = ['cell', 'resident_name', 'contact']
        widgets = {
            'cell': forms.Select(attrs={'class': 'form-select'}),
            'resident_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full name'}),
            'contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone / email'}),
        }


class WasteBinForm(forms.ModelForm):
    class Meta:
        model = WasteBin
        fields = ['household', 'capacity', 'type', 'location']
        widgets = {
            'household': forms.Select(attrs={'class': 'form-select'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control'}),
            'type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Organic, Plastic'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
        }


class CollectionTruckForm(forms.ModelForm):
    class Meta:
        model = CollectionTruck
        fields = ['plate_number', 'driver_name', 'capacity']
        widgets = {
            'plate_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. RAC 001A'}),
            'driver_name': forms.TextInput(attrs={'class': 'form-control'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control'}),
        }
class RouteForm(forms.ModelForm):
    class Meta:
        model = Route
        fields = ['start_point', 'end_point', 'schedule']
        widgets = {
            'start_point': forms.TextInput(attrs={'class': 'form-control'}),
            'end_point': forms.TextInput(attrs={'class': 'form-control'}),
            'schedule': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class TruckRouteForm(forms.ModelForm):
    class Meta:
        model = TruckRoute
        fields = ['truck', 'route']
        widgets = {
            'truck': forms.Select(attrs={'class': 'form-select'}),
            'route': forms.Select(attrs={'class': 'form-select'}),
        }


class RecyclingCenterForm(forms.ModelForm):
    class Meta:
        model = RecyclingCenter
        fields = ['name', 'location', 'capacity']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class WasteCollectionForm(forms.ModelForm):
    class Meta:
        model = WasteCollection
        fields = ['bin', 'truck_route', 'center', 'collection_date', 'weight']
        widgets = {
            'bin': forms.Select(attrs={'class': 'form-select'}),
            'truck_route': forms.Select(attrs={'class': 'form-select'}),
            'center': forms.Select(attrs={'class': 'form-select'}),
            'collection_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'weight': forms.NumberInput(attrs={'class': 'form-control'}),
        }
