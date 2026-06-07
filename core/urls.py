from django.urls import path, include
from . import views


# PROFILS PUBLICS
dev_patterns = [
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('all/', views.ProfileView.as_view(), name='all_profiles'),
    path('u/<str:username>/', views.ProfileDetailView.as_view(), name='profile_detail'),
]


# PROJETS PUBLICS
projects_patterns = [
    path('all/', views.ProjectListView.as_view(), name='all_projects'),
    path('p/<slug:slug>/', views.ProjectDetailView.as_view(), name='proj_detail'),
    path('p/<slug:slug>/review/', views.add_review, name='add_review'),
]


# DASHBOARD USER
user_patterns = [
    path('mon-compte/', views.MyProfileView.as_view(), name='my_account'),
    path('modifier-mon-compte/', views.MyProfileUpdateView.as_view(), name='my_profile_edit'),
    path('supprimer-mon-compte/', views.MyProfileDeleteView.as_view(), name='my_profile_delete'),

    path('mes-projets/', views.MyProjectListView.as_view(), name='my_projects'),
    path('publier-mon-projet/', views.MyProjectCreateView.as_view(), name='project_add'),

    path('mon-projet/p/<slug:slug>/', views.MyProjectDetailView.as_view(), name='my_project_detail'),
    path('mon-projet/p/<slug:slug>/edit/', views.MyProjectUpdateView.as_view(), name='my_project_update'),
    path('mon-projet/p/<slug:slug>/delete/', views.MyProjectDeleteView.as_view(), name='my_project_delete'),
]


# URLS PRINCIPALES
urlpatterns = [
    path('', views.Index.as_view(), name='index'),
    path('talents/', include(dev_patterns)),
    path('projets/', include(projects_patterns)),
    path('profile/', include(user_patterns)),
]