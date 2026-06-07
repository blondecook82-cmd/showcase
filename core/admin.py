from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Project, ProjectReview, Technology, TypeOfProject


# -------------------------
# REVIEWS INLINE
# -------------------------
class ProjectReviewInline(admin.TabularInline):
    model = ProjectReview
    extra = 0
    autocomplete_fields = ['author']
    fields = ('author', 'rating', 'comment', 'created_at')
    readonly_fields = ('created_at',)


# -------------------------
# PROJECT INLINE
# -------------------------
class ProjectInline(admin.TabularInline):
    model = Project
    extra = 0
    fields = ('name', 'p_state', 'created_at')
    readonly_fields = ('created_at',)
    show_change_link = True


# -------------------------
# USER ADMIN
# -------------------------
@admin.register(User)
class CustomUserAdmin(UserAdmin):

    list_display = (
        'username',
        'email',
        'location',
        'telephone',
        'is_staff',
        'date_joined'
    )

    search_fields = ('username', 'email', 'location')
    list_filter = ('is_staff', 'is_active', 'location')

    inlines = [ProjectInline]

    fieldsets = UserAdmin.fieldsets + (
        ("Profil développeur", {
            "fields": (
                'bio',
                'location',
                'telephone',
                'github',
                'linkedin',
                'cv',
            )
        }),
    )


# -------------------------
# PROJECT ADMIN
# -------------------------
@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'author',
        'type_p',
        'p_state',
        'start_date',
        'created_at'
    )

    list_filter = ('p_state', 'type_p', 'technology')

    search_fields = (
        'name',
        'summary',
        'author__username'
    )

    autocomplete_fields = ('author', 'type_p')

    filter_horizontal = ('technology',)

    readonly_fields = ('created_at', 'updated_at', 'slug')

    inlines = [ProjectReviewInline]

    fieldsets = (
        ("Informations principales", {
            "fields": (
                'name',
                'summary',
                'content',
                'author',
                'type_p',
                'technology'
            )
        }),

        ("Médias", {
            "fields": (
                'cover',
                'demo'
            )
        }),

        ("Liens du projet", {
            "fields": (
                'prod_url',
                'github_url'
            )
        }),

        ("Dates", {
            "fields": (
                'start_date',
                'end_date'
            )
        }),

        ("Statut", {
            "fields": (
                'p_state',
                'slug',
                'created_at',
                'updated_at'
            )
        }),
    )


# -------------------------
# REVIEW ADMIN
# -------------------------
@admin.register(ProjectReview)
class ProjectReviewAdmin(admin.ModelAdmin):

    list_display = (
        'project',
        'author',
        'rating',
        'created_at'
    )

    list_filter = ('rating',)

    search_fields = (
        'project__name',
        'author__username'
    )

    autocomplete_fields = ('project', 'author')


# -------------------------
# TECHNOLOGY ADMIN
# -------------------------
@admin.register(Technology)
class TechnologyAdmin(admin.ModelAdmin):

    list_display = ('name', 'created_at')
    search_fields = ('name',)


# -------------------------
# TYPE PROJECT ADMIN
# -------------------------
@admin.register(TypeOfProject)
class TypeOfProjectAdmin(admin.ModelAdmin):

    list_display = ('name', 'created_at')
    search_fields = ('name',)