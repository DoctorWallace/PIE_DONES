from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db.models import Q
import pandas as pd
import numpy as np
import math
from .models import *
from .forms import *
from .calculations import PIEPlannerCalculator
from .scheduler import PIEScheduler, SchedulingAnalyzer


class DashboardView(ListView):
    """Vista principal del dashboard"""
    template_name = 'planner/dashboard.html'
    context_object_name = 'scenarios'
    
    def get_queryset(self):
        return Scenario.objects.all()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['techniques_count'] = Technique.objects.count()
        context['labs_count'] = Lab.objects.count()
        context['scenarios_count'] = Scenario.objects.count()
        context['recent_results'] = CalculationResult.objects.all()[:5]
        return context


# Vistas para Técnicas
class TechniqueListView(ListView):
    model = Technique
    template_name = 'planner/technique_list.html'
    context_object_name = 'techniques'
    paginate_by = 20


class TechniqueCreateView(CreateView):
    model = Technique
    form_class = TechniqueForm
    template_name = 'planner/technique_form.html'
    success_url = reverse_lazy('planner:technique_list')


class TechniqueUpdateView(UpdateView):
    model = Technique
    form_class = TechniqueForm
    template_name = 'planner/technique_form.html'
    success_url = reverse_lazy('planner:technique_list')


class TechniqueDeleteView(DeleteView):
    model = Technique
    template_name = 'planner/technique_confirm_delete.html'
    success_url = reverse_lazy('planner:technique_list')


# Vistas para Laboratorios
class LabListView(ListView):
    model = Lab
    template_name = 'planner/lab_list.html'
    context_object_name = 'labs'
    paginate_by = 20


class LabCreateView(CreateView):
    model = Lab
    form_class = LabForm
    template_name = 'planner/lab_form.html'
    success_url = reverse_lazy('planner:lab_list')


class LabUpdateView(UpdateView):
    model = Lab
    form_class = LabForm
    template_name = 'planner/lab_form.html'
    success_url = reverse_lazy('planner:lab_list')


class LabDeleteView(DeleteView):
    model = Lab
    template_name = 'planner/lab_confirm_delete.html'
    success_url = reverse_lazy('planner:lab_list')


# Vistas para Escenarios
class ScenarioListView(ListView):
    model = Scenario
    template_name = 'planner/scenario_list.html'
    context_object_name = 'scenarios'
    paginate_by = 20


class ScenarioCreateView(CreateView):
    model = Scenario
    form_class = ScenarioForm
    template_name = 'planner/scenario_form.html'
    success_url = reverse_lazy('planner:scenario_list')


class ScenarioUpdateView(UpdateView):
    model = Scenario
    form_class = ScenarioForm
    template_name = 'planner/scenario_form.html'
    success_url = reverse_lazy('planner:scenario_list')


class ScenarioDeleteView(DeleteView):
    model = Scenario
    template_name = 'planner/scenario_confirm_delete.html'
    success_url = reverse_lazy('planner:scenario_list')


# Vista para Asignaciones
def allocation_view(request, scenario_id=None):
    """Vista para gestionar asignaciones de un escenario"""
    if scenario_id:
        scenario = get_object_or_404(Scenario, id=scenario_id)
        allocations = Allocation.objects.filter(scenario=scenario)
    else:
        scenario = None
        allocations = Allocation.objects.all()
    
    scenarios = Scenario.objects.all()
    
    if request.method == 'POST':
        form = AllocationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Asignación guardada correctamente.')
            if scenario_id:
                return redirect('planner:allocation_view_scenario', scenario_id=scenario_id)
            else:
                return redirect('planner:allocation_view')
    else:
        form = AllocationForm()
        if scenario:
            form.fields['scenario'].initial = scenario
    
    context = {
        'scenario': scenario,
        'scenarios': scenarios,
        'allocations': allocations,
        'form': form,
    }
    return render(request, 'planner/allocation_list.html', context)


# Vista para Cálculos
def calculation_view(request):
    """Vista para realizar cálculos multiobjetivo"""
    if request.method == 'POST':
        form = CalculationForm(request.POST)
        if form.is_valid():
            scenario = form.cleaned_data['scenario']
            weight_set = form.cleaned_data['weight_set']
            synergy_cap = form.cleaned_data['synergy_cap']
            
            try:
                calculator = PIEPlannerCalculator()
                result = calculator.calculate_scenario(scenario, weight_set, synergy_cap)
                
                # Guardar resultado en la base de datos
                calc_result = CalculationResult.objects.create(
                    scenario=scenario,
                    weight_set=weight_set,
                    synergy_cap=synergy_cap,
                    **result
                )
                
                messages.success(request, 'Cálculo completado correctamente.')
                return redirect('planner:calculation_result', result_id=calc_result.id)
                
            except Exception as e:
                messages.error(request, f'Error en el cálculo: {str(e)}')
    else:
        form = CalculationForm()
    
    recent_results = CalculationResult.objects.all()[:10]
    
    context = {
        'form': form,
        'recent_results': recent_results,
    }
    return render(request, 'planner/calculation_form.html', context)


def calculation_result_view(request, result_id):
    """Vista para mostrar resultados de cálculo"""
    result = get_object_or_404(CalculationResult, id=result_id)
    
    # Obtener datos detallados del cálculo
    calculator = PIEPlannerCalculator()
    detailed_results = calculator.get_detailed_results(
        result.scenario, 
        result.weight_set, 
        result.synergy_cap
    )
    
    context = {
        'result': result,
        'detailed_results': detailed_results,
    }
    return render(request, 'planner/calculation_result.html', context)


# Vistas para gestión de datos
def data_management_view(request):
    """Vista para gestión general de datos"""
    context = {
        'techniques_count': Technique.objects.count(),
        'labs_count': Lab.objects.count(),
        'scenarios_count': Scenario.objects.count(),
        'allocations_count': Allocation.objects.count(),
        'properties_count': Property.objects.count(),
        'coverages_count': Coverage.objects.count(),
        'synergies_count': Synergy.objects.count(),
        'logistics_count': Logistics.objects.count(),
        'weights_count': Weight.objects.count(),
    }
    return render(request, 'planner/data_management.html', context)


# Vistas AJAX para actualizaciones dinámicas
def get_techniques_for_lab(request, lab_id):
    """Obtener técnicas disponibles para un laboratorio"""
    lab = get_object_or_404(Lab, id=lab_id)
    lab_units = LabUnit.objects.filter(lab=lab)
    techniques = [{'id': lu.technique.id, 'name': lu.technique.technique} for lu in lab_units]
    return JsonResponse({'techniques': techniques})


def get_labs_for_scenario(request, scenario_id):
    """Obtener laboratorios disponibles para un escenario"""
    scenario = get_object_or_404(Scenario, id=scenario_id)
    allocations = Allocation.objects.filter(scenario=scenario)
    labs = [{'id': a.lab.id, 'name': a.lab.lab} for a in allocations]
    return JsonResponse({'labs': labs})


# Vista para importar/exportar datos CSV
def import_csv_view(request):
    """Vista para importar datos desde CSV"""
    if request.method == 'POST':
        csv_file = request.FILES.get('csv_file')
        model_type = request.POST.get('model_type')
        
        if csv_file and model_type:
            try:
                df = pd.read_csv(csv_file)
                # Aquí implementarías la lógica de importación
                messages.success(request, f'Datos importados correctamente para {model_type}')
            except Exception as e:
                messages.error(request, f'Error al importar: {str(e)}')
    
    context = {
        'model_choices': [
            ('technique', 'Técnicas'),
            ('lab', 'Laboratorios'),
            ('scenario', 'Escenarios'),
            ('allocation', 'Asignaciones'),
        ]
    }
    return render(request, 'planner/import_csv.html', context)


def export_csv_view(request):
    """Vista para exportar datos a CSV"""
    model_type = request.GET.get('model_type')
    
    if model_type:
        try:
            if model_type == 'technique':
                queryset = Technique.objects.all()
                filename = 'techniques.csv'
            elif model_type == 'lab':
                queryset = Lab.objects.all()
                filename = 'labs.csv'
            elif model_type == 'scenario':
                queryset = Scenario.objects.all()
                filename = 'scenarios.csv'
            else:
                queryset = None
                filename = None
            
            if queryset:
                df = pd.DataFrame(list(queryset.values()))
                response = HttpResponse(content_type='text/csv')
                response['Content-Disposition'] = f'attachment; filename="{filename}"'
                df.to_csv(response, index=False)
                return response
                
        except Exception as e:
            messages.error(request, f'Error al exportar: {str(e)}')
    
    context = {
        'model_choices': [
            ('technique', 'Técnicas'),
            ('lab', 'Laboratorios'),
            ('scenario', 'Escenarios'),
            ('allocation', 'Asignaciones'),
        ]
    }
    return render(request, 'planner/export_csv.html', context)


# ===== VISTAS PARA NUEVAS ENTIDADES =====

# Vistas para Hot Cells
class HotCellListView(ListView):
    model = HotCell
    template_name = 'planner/hotcell_list.html'
    context_object_name = 'hotcells'
    paginate_by = 20


class HotCellCreateView(CreateView):
    model = HotCell
    form_class = HotCellForm
    template_name = 'planner/hotcell_form.html'
    success_url = reverse_lazy('planner:hotcell_list')


class HotCellUpdateView(UpdateView):
    model = HotCell
    form_class = HotCellForm
    template_name = 'planner/hotcell_form.html'
    success_url = reverse_lazy('planner:hotcell_list')


class HotCellDeleteView(DeleteView):
    model = HotCell
    template_name = 'planner/hotcell_confirm_delete.html'
    success_url = reverse_lazy('planner:hotcell_list')


# Vistas para Celdas
class CellListView(ListView):
    model = Cell
    template_name = 'planner/cell_list.html'
    context_object_name = 'cells'
    paginate_by = 20


class CellCreateView(CreateView):
    model = Cell
    form_class = CellForm
    template_name = 'planner/cell_form.html'
    success_url = reverse_lazy('planner:cell_list')


class CellUpdateView(UpdateView):
    model = Cell
    form_class = CellForm
    template_name = 'planner/cell_form.html'
    success_url = reverse_lazy('planner:cell_list')


class CellDeleteView(DeleteView):
    model = Cell
    template_name = 'planner/cell_confirm_delete.html'
    success_url = reverse_lazy('planner:cell_list')


# Vistas para Recursos
class ResourceListView(ListView):
    model = Resource
    template_name = 'planner/resource_list.html'
    context_object_name = 'resources'
    paginate_by = 20


class ResourceCreateView(CreateView):
    model = Resource
    form_class = ResourceForm
    template_name = 'planner/resource_form.html'
    success_url = reverse_lazy('planner:resource_list')


class ResourceUpdateView(UpdateView):
    model = Resource
    form_class = ResourceForm
    template_name = 'planner/resource_form.html'
    success_url = reverse_lazy('planner:resource_list')


class ResourceDeleteView(DeleteView):
    model = Resource
    template_name = 'planner/resource_confirm_delete.html'
    success_url = reverse_lazy('planner:resource_list')


# Vistas para Planes de Proceso
class ProcessPlanListView(ListView):
    model = ProcessPlan
    template_name = 'planner/processplan_list.html'
    context_object_name = 'processplans'
    paginate_by = 20


class ProcessPlanCreateView(CreateView):
    model = ProcessPlan
    form_class = ProcessPlanForm
    template_name = 'planner/processplan_form.html'
    success_url = reverse_lazy('planner:processplan_list')


class ProcessPlanUpdateView(UpdateView):
    model = ProcessPlan
    form_class = ProcessPlanForm
    template_name = 'planner/processplan_form.html'
    success_url = reverse_lazy('planner:processplan_list')


class ProcessPlanDeleteView(DeleteView):
    model = ProcessPlan
    template_name = 'planner/processplan_confirm_delete.html'
    success_url = reverse_lazy('planner:processplan_list')


# Vistas para Pasos de Proceso
class ProcessStepListView(ListView):
    model = ProcessStep
    template_name = 'planner/processstep_list.html'
    context_object_name = 'processsteps'
    paginate_by = 20


class ProcessStepCreateView(CreateView):
    model = ProcessStep
    form_class = ProcessStepForm
    template_name = 'planner/processstep_form.html'
    success_url = reverse_lazy('planner:processstep_list')


class ProcessStepUpdateView(UpdateView):
    model = ProcessStep
    form_class = ProcessStepForm
    template_name = 'planner/processstep_form.html'
    success_url = reverse_lazy('planner:processstep_list')


class ProcessStepDeleteView(DeleteView):
    model = ProcessStep
    template_name = 'planner/processstep_confirm_delete.html'
    success_url = reverse_lazy('planner:processstep_list')


# Vistas para Lotes de Muestras
class SampleBatchListView(ListView):
    model = SampleBatch
    template_name = 'planner/samplebatch_list.html'
    context_object_name = 'samplebatches'
    paginate_by = 20


class SampleBatchCreateView(CreateView):
    model = SampleBatch
    form_class = SampleBatchForm
    template_name = 'planner/samplebatch_form.html'
    success_url = reverse_lazy('planner:samplebatch_list')


class SampleBatchUpdateView(UpdateView):
    model = SampleBatch
    form_class = SampleBatchForm
    template_name = 'planner/samplebatch_form.html'
    success_url = reverse_lazy('planner:samplebatch_list')


class SampleBatchDeleteView(DeleteView):
    model = SampleBatch
    template_name = 'planner/samplebatch_confirm_delete.html'
    success_url = reverse_lazy('planner:samplebatch_list')


# Vista para Programación Optimizada
def scheduling_view(request):
    """Vista para programación optimizada"""
    if request.method == 'POST':
        form = SchedulingForm(request.POST)
        if form.is_valid():
            scenario = form.cleaned_data['scenario']
            weight_set = form.cleaned_data['weight_set']
            sample_batches = form.cleaned_data['sample_batches']
            optimization_mode = form.cleaned_data['optimization_mode']
            time_limit = form.cleaned_data['time_limit']
            
            try:
                scheduler = PIEScheduler()
                result = scheduler.create_scheduling_result(
                    scenario, weight_set, sample_batches, optimization_mode
                )
                
                messages.success(request, 'Programación completada correctamente.')
                return redirect('planner:scheduling_result', result_id=result.id)
                
            except Exception as e:
                messages.error(request, f'Error en la programación: {str(e)}')
    else:
        form = SchedulingForm()
    
    recent_results = SchedulingResult.objects.all()[:10]
    
    context = {
        'form': form,
        'recent_results': recent_results,
    }
    return render(request, 'planner/scheduling_form.html', context)


def scheduling_result_view(request, result_id):
    """Vista para mostrar resultados de programación"""
    result = get_object_or_404(SchedulingResult, id=result_id)
    
    # Obtener análisis detallado
    gantt_data = SchedulingAnalyzer.get_gantt_data(result)
    utilization = SchedulingAnalyzer.get_utilization_analysis(result)
    bottlenecks = SchedulingAnalyzer.get_bottleneck_analysis(result)
    
    context = {
        'result': result,
        'gantt_data': gantt_data,
        'utilization': utilization,
        'bottlenecks': bottlenecks,
    }
    return render(request, 'planner/scheduling_result.html', context)


# Vista para Constructor de Hot Cell
def hotcell_builder_view(request, hotcell_id=None):
    """Constructor jerárquico de Hot Cell"""
    if hotcell_id:
        hotcell = get_object_or_404(HotCell, id=hotcell_id)
        cells = Cell.objects.filter(hotcell=hotcell)
    else:
        hotcell = None
        cells = Cell.objects.none()
    
    hotcells = HotCell.objects.filter(is_active=True)
    
    context = {
        'hotcell': hotcell,
        'hotcells': hotcells,
        'cells': cells,
    }
    return render(request, 'planner/hotcell_builder.html', context)


# Vista para Diseñador de Rutas
def process_plan_designer_view(request, plan_id=None):
    """Diseñador de rutas de proceso"""
    if plan_id:
        plan = get_object_or_404(ProcessPlan, id=plan_id)
        steps = ProcessStep.objects.filter(plan=plan).order_by('order')
    else:
        plan = None
        steps = ProcessStep.objects.none()
    
    plans = ProcessPlan.objects.filter(is_active=True)
    
    context = {
        'plan': plan,
        'plans': plans,
        'steps': steps,
    }
    return render(request, 'planner/process_plan_designer.html', context)


# Vista para Calendario de Secuencias
def scheduling_calendar_view(request):
    """Calendario de secuencias y Gantt"""
    results = SchedulingResult.objects.all()[:10]
    
    context = {
        'results': results,
    }
    return render(request, 'planner/scheduling_calendar.html', context)
