from django.contrib import admin
from .models import (
    Technique, Lab, LabUnit, Scenario, Allocation, Property, 
    Coverage, Synergy, Logistics, Weight, CalculationResult
)


@admin.register(Technique)
class TechniqueAdmin(admin.ModelAdmin):
    list_display = ['tech_id', 'name', 'category', 'stage', 'planned_duration_hr', 'requires_hotcell', 'setup_time_hr']
    list_filter = ['category', 'stage', 'requires_hotcell']
    search_fields = ['tech_id', 'name']
    ordering = ['stage', 'tech_id']


@admin.register(Lab)
class LabAdmin(admin.ModelAdmin):
    list_display = ['name', 'type', 'working_hours_per_day', 'oee', 'base_risk', 'is_hotcell']
    list_filter = ['type', 'is_hotcell']
    search_fields = ['name', 'notes']
    ordering = ['name']


@admin.register(LabUnit)
class LabUnitAdmin(admin.ModelAdmin):
    list_display = ['lab', 'technique', 'machines', 'efficiency']
    list_filter = ['lab__type', 'technique__category']
    search_fields = ['lab__name', 'technique__tech_id']
    ordering = ['lab', 'technique']


@admin.register(Scenario)
class ScenarioAdmin(admin.ModelAdmin):
    list_display = ['name', 'working_hours_per_day', 'oee', 'base_risk', 'logistics_profile']
    search_fields = ['name', 'description']
    ordering = ['name']


@admin.register(Allocation)
class AllocationAdmin(admin.ModelAdmin):
    list_display = ['scenario', 'lab', 'technique', 'samples']
    list_filter = ['scenario', 'lab__type', 'technique__category']
    search_fields = ['scenario__name', 'lab__name', 'technique__tech_id']
    ordering = ['scenario', 'lab', 'technique']


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ['prop_id', 'name', 'weight_vp', 'include']
    list_filter = ['include']
    search_fields = ['prop_id', 'name']
    ordering = ['prop_id']


@admin.register(Coverage)
class CoverageAdmin(admin.ModelAdmin):
    list_display = ['technique', 'property', 'coverage']
    list_filter = ['technique__category', 'property__include']
    search_fields = ['technique__tech_id', 'property__prop_id']
    ordering = ['technique', 'property']


@admin.register(Synergy)
class SynergyAdmin(admin.ModelAdmin):
    list_display = ['tech1', 'tech2', 's_value']
    list_filter = ['tech1__category', 'tech2__category']
    search_fields = ['tech1__tech_id', 'tech2__tech_id']
    ordering = ['tech1', 'tech2']


@admin.register(Logistics)
class LogisticsAdmin(admin.ModelAdmin):
    list_display = ['scenario', 'origen', 'destino', 'ship_days', 'docs_days', 'customs']
    list_filter = ['scenario']
    search_fields = ['scenario__name', 'origen__name', 'destino__name']
    ordering = ['scenario', 'origen', 'destino']


@admin.register(Weight)
class WeightAdmin(admin.ModelAdmin):
    list_display = ['name', 'w_info', 'w_time', 'w_cell', 'w_risk', 'n0']
    search_fields = ['name']
    ordering = ['name']


@admin.register(CalculationResult)
class CalculationResultAdmin(admin.ModelAdmin):
    list_display = ['scenario', 'weight_set', 'makespan_days', 'utility', 'created_at']
    list_filter = ['scenario', 'weight_set', 'created_at']
    search_fields = ['scenario__name', 'weight_set__name']
    ordering = ['-created_at']
    readonly_fields = ['created_at']
