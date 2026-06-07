from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.db.models import Avg, Count
from django.views.generic import TemplateView, ListView, DetailView, CreateView, DeleteView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Project, ProjectReview, Technology
from .forms import ProjectCreateForm, ReviewForm, CustomUserCreationForm
from django.urls import reverse_lazy

User = get_user_model()

class Index(TemplateView):
    template_name = 'index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['projets'] = Project.objects.filter(p_state='PROD') \
            .select_related('type_p', 'author') \
            .prefetch_related('technology')[:3]
        return context
    
class RegisterView(CreateView):
    template_name = 'registration/register.html'
    success_url = reverse_lazy('login')
    form_class = CustomUserCreationForm

    def form_valid(self, form):
        user = form.save()
        user.save()
        messages.success(self.request,'Votre compte a bien été créé.', 'success')
        return redirect('login')

# public    
class ProfileView(ListView):
    model = User
    template_name = 'profil/user.html'
    context_object_name = 'profiles'

class ProfileDetailView(DetailView):
    model = User
    template_name = 'profil/detail_user.html'
    context_object_name = 'profile'
    slug_field = 'username' # On dit à Django de chercher dans le champ 'username'
    slug_url_kwarg = 'username' # Le nom dans ton path()

class ProjectListView(ListView): 
    model = Project
    paginate_by = 4
    template_name = 'projects/list.html'
    context_object_name = 'projets'

    def get_queryset(self):
        return Project.objects.filter(
            p_state='PROD'
        ).select_related('author', 'type_p') \
        .prefetch_related('technology')
    
class ProjectDetailView(DetailView):
    model = Project
    template_name = 'projects/detail.html'
    context_object_name = 'projet'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'

    def get_queryset(self):
        return Project.objects.filter(p_state='PROD').select_related('author', 'type_p').prefetch_related('technology').annotate(
            avg_rating=Avg('reviews__rating'),
            review_count=Count('reviews')
        )
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = ReviewForm()
        context['reviews'] = self.object.reviews.select_related('author').order_by('-created_at')
        return context

    '''def get_object(self, queryset=None):
        obj = super().get_object(queryset=queryset)
        obj.views += 1
        obj.save()
        return obj'''


# me / privé
class MyProfileView(LoginRequiredMixin, DetailView):
    model = User
    template_name = 'dashboard/my_profile.html'
    context_object_name = 'my_profile'

    def get_object(self, queryset=None):
        # On récupère l'user, on compte ses projets et on pré-charge les détails
        return User.objects.annotate(
            projects_count=Count('projects')
        ).prefetch_related('projects', 'projects__type_p').get(pk=self.request.user.pk)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # L'objet est déjà dans self.object grâce à DetailView
        user = self.object 
        
        # On passe les projets déjà pré-chargés au template
        context['projects'] = user.projects.all()
        
        # Pour les avis, on fait une seule requête propre
        context['total_reviews_count'] = ProjectReview.objects.filter(project__author=user).count()
        
        return context
    
class MyProfileDetailView(LoginRequiredMixin, DetailView):
    model = User
    template_name = 'dashboard/my_profile_detail.html'
    context_object_name = 'my_profile'

class MyProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    template_name = 'dashboard/my_profile_update.html'
    fields = ['first_name', 'last_name', 'bio', 'telephone', 'location', 'github', 'linkedin', 'cv']
    success_url = reverse_lazy('my_account')

    def get_object(self, queryset=None):
        # L'utilisateur ne peut modifier QUE son propre compte
        return self.request.user

class MyProfileDeleteView(LoginRequiredMixin, DeleteView):
    model = User
    template_name = 'dashboard/my_profile_confirm_delete.html'
    success_url = reverse_lazy('index') # On le renvoie à l'accueil après suppression

    def get_object(self, queryset=None):
        return self.request.user

class MyProjectCreateView(LoginRequiredMixin, CreateView):
    model = Project
    template_name = 'dashboard/create_my_project.html'
    form_class = ProjectCreateForm
    success_url = reverse_lazy('my_projects')

    def form_valid(self, form):
        # 1. Vérification de la limite des 5 projets
        if self.request.user.projects.count() >= 5:
            messages.error(
                self.request, 
                'Vous avez atteint la limite de 5 projets. Vous ne pouvez en publier que 5 pour le moment.'
            )
            return redirect('my_projects')
        
        # 2. On lie l'auteur sans sauvegarder en base tout de suite
        form.instance.author = self.request.user
        
        # 3. On sauvegarde le projet pour générer l'ID (nécessaire pour le ManyToMany)
        response = super().form_valid(form)
        
        # 4. Traitement des technologies (le champ tech_input)
        tech_data = form.cleaned_data.get('tech_input')
        if tech_data:
            # On découpe par virgule, on nettoie les espaces et on ignore les vides
            tech_names = [name.strip() for name in tech_data.split(',') if name.strip()]
            
            for name in tech_names:
                # .title() permet d'uniformiser : "django" -> "Django"
                # get_or_create : récupère la techno ou la crée si elle n'existe pas
                tech_obj, created = Technology.objects.get_or_create(name=name.title())
                
                # On ajoute la relation ManyToMany au projet qui vient d'être créé
                self.object.technology.add(tech_obj)
        
        messages.success(self.request, "Projet publié.", 'success')
        return response

class MyProjectListView(LoginRequiredMixin, ListView):
    model = Project
    paginate_by = 5
    template_name = 'dashboard/my_projects_list.html'
    context_object_name = 'projets'

    def get_queryset(self):
        return Project.objects.filter(
            author=self.request.user
        ).order_by('-created_at') \
            .select_related('type_p', 'author') \
            .prefetch_related('technology')

    # info supp
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        qs = self.get_queryset()
        context['pending_count'] = qs.filter(p_state='PEND').count()
        context['draft_count'] = qs.filter(p_state='DRFT').count()

        return context

class MyProjectDetailView(LoginRequiredMixin, DetailView):
    model = Project
    context_object_name = 'my_project'
    template_name = 'dashboard/my_project_detail.html'

class MyProjectUpdateView(LoginRequiredMixin, UpdateView):
    model = Project
    context_object_name = 'my_project'
    template_name_suffix = '_update_form'
    template_name = 'dashboard/project_update_form.html'
    success_url = reverse_lazy('my_projects')
    fields = ['name', 'content', 'type_p', 'p_state', 'technology', 'start_date', 'end_date', 'cover', 'demo', 'prod_url', 'github_url']
    
    def get_queryset(self):
        return Project.objects.filter(author=self.request.user)

class MyProjectDeleteView(LoginRequiredMixin, DeleteView):
    model = Project
    template_name = 'dashboard/project_confirm_delete.html'
    success_url = reverse_lazy('my_projects')

    def get_queryset(self):
        return Project.objects.filter(author=self.request.user)


def custom_404(request, exception=None):
    return render(request, '404.html', status=404)

@login_required
def add_review(request, slug):
    if request.method == 'POST':
        project = get_object_or_404(Project, slug=slug)
        form = ReviewForm(request.POST)

        # empecher le user de noter son projet
        if request.user == project.author:
            return JsonResponse({'status': 'error', 'message': 'Vous ne pouvez pas noter votre propre projet.'}, status=403)
        
        if form.is_valid():
            review, created = ProjectReview.objects.update_or_create(
                project=project, 
                author=request.user,
                defaults={
                    'rating': form.cleaned_data['rating'],
                    'comment': form.cleaned_data['comment']
                }
            )
            return JsonResponse({
                'status': 'success', 
                'message': 'Note enregistrée !',
                'rating': review.rating
            })
            
    return JsonResponse({'status': 'error', 'message': 'Formulaire invalide'}, status=400)
