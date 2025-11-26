from django.shortcuts import render
from django.views.generic.edit import CreateView, UpdateView, DeleteView 
from django.views.generic import ListView 
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin 
from .models import Project
from .forms import ProjectCreateForm
from datetime import datetime, date 
from django.db.models import Q 


class ProjectCreateView(LoginRequiredMixin, CreateView):
    model = Project
    form_class = ProjectCreateForm
    template_name = 'projects/project_form.html' 
    success_url = reverse_lazy('project_list') 
    
    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class ProjectListView(ListView):
    model = Project
    template_name = 'projects/project_list.html'
    context_object_name = 'all_projects' 
    queryset = Project.objects.all().order_by('-created_at') 


class ProjectUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Project
    form_class = ProjectCreateForm
    template_name = 'projects/project_form.html' 
    success_url = reverse_lazy('project_list')
    
    def test_func(self):
        project = self.get_object()
        return self.request.user == project.owner



class ProjectDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Project
    template_name = 'projects/project_confirm_delete.html' 
    success_url = reverse_lazy('project_list')
    
    def test_func(self):
        project = self.get_object()
        return self.request.user == project.owner


def project_search_view(request):
    start_date_str = request.GET.get('start_date')
    end_date_str = request.GET.get('end_date')
    
    all_projects = Project.objects.all().order_by('-created_at')
    
    if start_date_str and end_date_str:
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()

            all_projects = all_projects.filter(
                start_date__lte=end_date, 
                end_date__gte=start_date 
            )
        except ValueError:
            pass 
            
    context = {
        'all_projects': all_projects,
        'search_mode': True, 
        'start_date_str': start_date_str,
        'end_date_str': end_date_str,
    }
    return render(request, 'projects/project_list.html', context)