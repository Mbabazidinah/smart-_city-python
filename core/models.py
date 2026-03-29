from django.db import models

class District(models.Model):
    DISTRICT_CHOICES = [
        ('NYARUGENGE', 'Nyarugenge'),
        ('KICUKIRO', 'Kicukiro'),
        ('GASABO', 'Gasabo'),
    ]
    district_id = models.AutoField(primary_key=True, db_column='District_ID')
    d_name = models.CharField(max_length=20, choices=DISTRICT_CHOICES, db_column='D_NAME')

    class Meta:
        db_table = 'district'
        verbose_name = 'District'
        verbose_name_plural = 'Districts'

    def __str__(self):
        return self.get_d_name_display()


class Sector(models.Model):
    sector_id = models.AutoField(primary_key=True, db_column='Sector_ID')
    district = models.ForeignKey(District, on_delete=models.CASCADE, related_name='sectors', db_column='District_ID')
    s_name = models.CharField(max_length=100, db_column='S_NAME')

    class Meta:
        db_table = 'sector'
        verbose_name = 'Sector'
        verbose_name_plural = 'Sectors'

    def __str__(self):
        return f"{self.s_name} ({self.district})"


class Cell(models.Model):
    cell_id = models.AutoField(primary_key=True, db_column='Cell_ID')
    sector = models.ForeignKey(Sector, on_delete=models.CASCADE, related_name='cells', db_column='Sector_ID')
    c_name = models.CharField(max_length=100, db_column='C_NAME', null=True, blank=True)

    class Meta:
        db_table = 'cell'
        verbose_name = 'Cell'
        verbose_name_plural = 'Cells'

    def __str__(self):
        return f"{self.c_name} ({self.sector.s_name})"


class Household(models.Model):
    household_id = models.AutoField(primary_key=True, db_column='Household_ID')
    cell = models.ForeignKey(Cell, on_delete=models.CASCADE, related_name='households', db_column='Cell_ID')
    resident_name = models.CharField(max_length=100, db_column='Resident_Name', null=True, blank=True)
    contact = models.CharField(max_length=50, db_column='Contact', null=True, blank=True)

    class Meta:
        db_table = 'household'
        verbose_name = 'Household'
        verbose_name_plural = 'Households'

    def __str__(self):
        return f"{self.resident_name} – {self.cell}"


class WasteBin(models.Model):
    bin_id = models.AutoField(primary_key=True, db_column='Bin_ID')
    household = models.ForeignKey(Household, on_delete=models.CASCADE, related_name='bins', db_column='Household_ID')
    capacity = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column='Capacity')
    type = models.CharField(max_length=50, db_column='Type', null=True, blank=True)
    location = models.CharField(max_length=200, db_column='Location', null=True, blank=True)

    class Meta:
        db_table = 'wastebin'
        verbose_name = 'Waste Bin'
        verbose_name_plural = 'Waste Bins'

    def __str__(self):
        return f"Bin #{self.pk} [{self.type}] – {self.household.resident_name}"


class CollectionTruck(models.Model):
    truck_id = models.AutoField(primary_key=True, db_column='Truck_ID')
    plate_number = models.CharField(max_length=20, unique=True, db_column='Plate_Number', null=True, blank=True)
    driver_name = models.CharField(max_length=100, db_column='Driver_Name', null=True, blank=True)
    capacity = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column='Capacity')

    class Meta:
        db_table = 'collectiontruck'
        verbose_name = 'Collection Truck'
        verbose_name_plural = 'Collection Trucks'

    def __str__(self):
        return f"{self.plate_number} – {self.driver_name}"


class Route(models.Model):
    route_id = models.AutoField(primary_key=True, db_column='Route_ID')
    start_point = models.CharField(max_length=100, db_column='Start_Point', null=True, blank=True)
    end_point = models.CharField(max_length=100, db_column='End_Point', null=True, blank=True)
    schedule = models.DateField(null=True, blank=True, db_column='Schedule')

    class Meta:
        db_table = 'route'
        verbose_name = 'Route'
        verbose_name_plural = 'Routes'

    def __str__(self):
        return f"{self.start_point} → {self.end_point} ({self.schedule})"


class TruckRoute(models.Model):
    truckroute_id = models.AutoField(primary_key=True, db_column='TruckRoute_ID')
    truck = models.ForeignKey(CollectionTruck, on_delete=models.CASCADE, related_name='truck_routes', db_column='Truck_ID')
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='truck_routes', db_column='Route_ID')

    class Meta:
        db_table = 'truckroute'
        verbose_name = 'Truck Route'
        verbose_name_plural = 'Truck Routes'
        unique_together = ('truck', 'route')

    def __str__(self):
        return f"{self.truck.plate_number} – {self.route}"


class RecyclingCenter(models.Model):
    center_id = models.AutoField(primary_key=True, db_column='Center_ID')
    name = models.CharField(max_length=100, db_column='Name', null=True, blank=True)
    location = models.CharField(max_length=200, db_column='Location', null=True, blank=True)
    capacity = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column='Capacity')

    class Meta:
        db_table = 'recyclingcenter'
        verbose_name = 'Recycling Center'
        verbose_name_plural = 'Recycling Centers'

    def __str__(self):
        return str(self.name)


class WasteCollection(models.Model):
    collection_id = models.AutoField(primary_key=True, db_column='Collection_ID')
    bin = models.ForeignKey(WasteBin, on_delete=models.CASCADE, related_name='collections', db_column='Bin_ID')
    truck_route = models.ForeignKey(TruckRoute, on_delete=models.CASCADE, related_name='collections', db_column='TruckRoute_ID')
    center = models.ForeignKey(RecyclingCenter, on_delete=models.CASCADE, related_name='collections', db_column='Center_ID')
    collection_date = models.DateField(null=True, blank=True, db_column='Collection_Date')
    weight = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column='Weight')

    class Meta:
        db_table = 'wastecollection'
        verbose_name = 'Waste Collection'
        verbose_name_plural = 'Waste Collections'

    def __str__(self):
        return f"Collection #{self.pk} on {self.collection_date}"
