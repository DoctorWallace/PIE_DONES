from django import forms
from django.forms import inlineformset_factory
from .models import (
    Technique, Lab, LabUnit, Scenario, Allocation, Property, 
    Coverage, Synergy, Logistics, Weight, CalculationResult,
    HotCell, Cell, Resource, ProcessPlan, ProcessStep, SampleBatch,
    Changeover, Transport, SchedulingResult, SampleSchedule
)


class TechniqueForm(forms.ModelForm):
    class Meta:
        model = Technique
        fields = '__all__'
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
            'duration_hr': forms.NumberInput(attrs={'step': '0.1', 'min': '0'}),
            'setup_hr': forms.NumberInput(attrs={'step': '0.1', 'min': '0'}),
        }


class LabForm(forms.ModelForm):
    class Meta:
        model = Lab
        fields = '__all__'
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
            'hours_per_day': forms.NumberInput(attrs={'step': '0.5', 'min': '1', 'max': '24'}),
            'oee': forms.NumberInput(attrs={'step': '0.05', 'min': '0.1', 'max': '1.0'}),
            'base_risk': forms.NumberInput(attrs={'step': '0.01', 'min': '0', 'max': '1.0'}),
        }


class LabUnitForm(forms.ModelForm):
    class Meta:
        model = LabUnit
        fields = '__all__'
        widgets = {
            'machines': forms.NumberInput(attrs={'min': '0'}),
        }


class ScenarioForm(forms.ModelForm):
    class Meta:
        model = Scenario
        fields = '__all__'
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'ship_days_between_stages': forms.NumberInput(attrs={'step': '0.1', 'min': '0'}),
            'base_risk': forms.NumberInput(attrs={'step': '0.01', 'min': '0', 'max': '1.0'}),
        }


class AllocationForm(forms.ModelForm):
    class Meta:
        model = Allocation
        fields = '__all__'
        widgets = {
            'samples': forms.NumberInput(attrs={'min': '0'}),
        }


class PropertyForm(forms.ModelForm):
    class Meta:
        model = Property
        fields = '__all__'
        widgets = {
            'weight_vp': forms.NumberInput(attrs={'step': '0.01', 'min': '0', 'max': '1.0'}),
        }


class CoverageForm(forms.ModelForm):
    class Meta:
        model = Coverage
        fields = '__all__'
        widgets = {
            'coverage': forms.NumberInput(attrs={'step': '0.01', 'min': '0', 'max': '1.0'}),
        }


class SynergyForm(forms.ModelForm):
    class Meta:
        model = Synergy
        fields = '__all__'
        widgets = {
            's_value': forms.NumberInput(attrs={'step': '0.01', 'min': '0', 'max': '1.0'}),
        }


class LogisticsForm(forms.ModelForm):
    class Meta:
        model = Logistics
        fields = '__all__'
        widgets = {
            'ship_days': forms.NumberInput(attrs={'step': '0.1', 'min': '0'}),
            'docs_days': forms.NumberInput(attrs={'step': '0.1', 'min': '0'}),
            'customs': forms.NumberInput(attrs={'step': '0.1', 'min': '0'}),
            'risk_penalty': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
        }


class WeightForm(forms.ModelForm):
    class Meta:
        model = Weight
        fields = '__all__'
        widgets = {
            'w_info': forms.NumberInput(attrs={'step': '0.01', 'min': '0', 'max': '1.0'}),
            'w_time': forms.NumberInput(attrs={'step': '0.01', 'min': '0', 'max': '1.0'}),
            'w_cell': forms.NumberInput(attrs={'step': '0.01', 'min': '0', 'max': '1.0'}),
            'w_risk': forms.NumberInput(attrs={'step': '0.01', 'min': '0', 'max': '1.0'}),
            'n0': forms.NumberInput(attrs={'step': '0.1', 'min': '0'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        w_info = cleaned_data.get('w_info', 0)
        w_time = cleaned_data.get('w_time', 0)
        w_cell = cleaned_data.get('w_cell', 0)
        w_risk = cleaned_data.get('w_risk', 0)
        
        total = w_info + w_time + w_cell + w_risk
        if abs(total - 1.0) > 0.01:
            raise forms.ValidationError("La suma de los pesos debe ser igual a 1.0")
        
        return cleaned_data


class CalculationForm(forms.Form):
    scenario = forms.ModelChoiceField(
        queryset=Scenario.objects.all(),
        empty_label="Seleccionar escenario",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    weight_set = forms.ModelChoiceField(
        queryset=Weight.objects.all(),
        empty_label="Seleccionar conjunto de pesos",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    synergy_cap = forms.FloatField(
        initial=0.45,
        min_value=0.0,
        max_value=1.0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.05'})
    )


# FormSets para edición en lote
LabUnitFormSet = inlineformset_factory(
    Lab, LabUnit, 
    form=LabUnitForm,
    extra=1,
    can_delete=True
)

AllocationFormSet = inlineformset_factory(
    Scenario, Allocation,
    form=AllocationForm,
    extra=1,
    can_delete=True
)

CoverageFormSet = inlineformset_factory(
    Technique, Coverage,
    form=CoverageForm,
    extra=1,
    can_delete=True
)


# ===== FORMULARIOS PARA NUEVAS ENTIDADES =====

class HotCellForm(forms.ModelForm):
    class Meta:
        model = HotCell
        fields = '__all__'
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class CellForm(forms.ModelForm):
    class Meta:
        model = Cell
        fields = '__all__'
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
            'hours_per_day': forms.NumberInput(attrs={'step': '0.5', 'min': '1', 'max': '24'}),
            'oee': forms.NumberInput(attrs={'step': '0.05', 'min': '0.1', 'max': '1.0'}),
            'base_risk': forms.NumberInput(attrs={'step': '0.01', 'min': '0', 'max': '1.0'}),
        }


class ResourceForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = '__all__'
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
            'machines': forms.NumberInput(attrs={'min': '1'}),
        }


class ProcessPlanForm(forms.ModelForm):
    class Meta:
        model = ProcessPlan
        fields = '__all__'
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class ProcessStepForm(forms.ModelForm):
    class Meta:
        model = ProcessStep
        fields = '__all__'
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 2}),
            'order': forms.NumberInput(attrs={'min': '1'}),
            'alt_group': forms.NumberInput(attrs={'min': '1'}),
        }


class SampleBatchForm(forms.ModelForm):
    class Meta:
        model = SampleBatch
        fields = '__all__'
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
            'sample_count': forms.NumberInput(attrs={'min': '1'}),
            'due_date': forms.DateInput(attrs={'type': 'date'}),
        }


class ChangeoverForm(forms.ModelForm):
    class Meta:
        model = Changeover
        fields = '__all__'
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'setup_time_hours': forms.NumberInput(attrs={'step': '0.1', 'min': '0'}),
        }


class TransportForm(forms.ModelForm):
    class Meta:
        model = Transport
        fields = '__all__'
        widgets = {
            'time_hours': forms.NumberInput(attrs={'step': '0.1', 'min': '0'}),
            'risk_penalty': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
        }


class SchedulingForm(forms.Form):
    """Formulario para programación optimizada"""
    scenario = forms.ModelChoiceField(
        queryset=Scenario.objects.all(),
        empty_label="Seleccionar escenario",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    weight_set = forms.ModelChoiceField(
        queryset=Weight.objects.all(),
        empty_label="Seleccionar conjunto de pesos",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    sample_batches = forms.ModelMultipleChoiceField(
        queryset=SampleBatch.objects.filter(is_active=True),
        widget=forms.CheckboxSelectMultiple,
        help_text="Seleccionar lotes de muestras a programar"
    )
    optimization_mode = forms.ChoiceField(
        choices=[
            ('supervised', 'Supervisado (respeta rutas impuestas)'),
            ('suggested', 'Sugerido (optimiza rutas)'),
            ('mixed', 'Mixto (algunos pasos fijos, otros libres)'),
        ],
        widget=forms.RadioSelect,
        initial='suggested'
    )
    time_limit = forms.IntegerField(
        initial=60,
        min_value=10,
        max_value=300,
        widget=forms.NumberInput(attrs={'class': 'form-control'}),
        help_text="Límite de tiempo para el solver (segundos)"
    )


# FormSets para edición en lote
CellFormSet = inlineformset_factory(
    HotCell, Cell,
    form=CellForm,
    extra=1,
    can_delete=True
)

ResourceFormSet = inlineformset_factory(
    Cell, Resource,
    form=ResourceForm,
    extra=1,
    can_delete=True
)

ProcessStepFormSet = inlineformset_factory(
    ProcessPlan, ProcessStep,
    form=ProcessStepForm,
    extra=1,
    can_delete=True
)
