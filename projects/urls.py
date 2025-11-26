from django.urls import path
from . import views 

urlpatterns = [
    path('', views.ProjectListView.as_view(), name='project_list'),
    
    path('create/', views.ProjectCreateView.as_view(), name='project_create'),
    
    
    path('<int:pk>/edit/', views.ProjectUpdateView.as_view(), name='project_update'),
    
    path('<int:pk>/delete/', views.ProjectDeleteView.as_view(), name='project_delete'),
    
    path('search/', views.project_search_view, name='project_search'),
]