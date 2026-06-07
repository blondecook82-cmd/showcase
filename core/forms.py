from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth.forms import UserCreationForm as BaseUserCreationForm
from django.contrib.auth import get_user_model
from .models import Project, ProjectReview
from django.contrib.auth import get_user_model

User = get_user_model()

class CustomUserCreationForm(BaseUserCreationForm):
    class Meta:
        model = User
        fields = ("username", "email", "telephone", "bio", "password1", "password2")

class ProjectCreateForm(forms.ModelForm):
    # 1. On déclare le champ de saisie texte ICI (en dehors de Meta)
    tech_input = forms.CharField(
        label="Technologies utilisées",
        required=True,
        widget=forms.TextInput(attrs={
            "class": "w-full border border-gray-300 rounded-lg p-3 focus:ring-2 focus:ring-[#b4a503] outline-none",
            "placeholder": "Ex: Django, React, Tailwind CSS (séparez par des virgules)"
        }),
        help_text="Séparez les technologies par des virgules."
    )

    class Meta:
        model = Project
        # 2. On liste les champs, mais on exclut 'technology' car on utilise 'tech_input'
        fields = [
            'name', 'type_p', 'tech_input', 'summary', 'content', 
            'start_date', 'end_date', 'cover', 'demo', 
            'prod_url', 'github_url'
        ]

        # 3. Les widgets pour les autres champs uniquement
        widgets = {
            "type_p": forms.Select(attrs={
                "class": "w-full border border-gray-300 rounded-lg p-2"
            }),
            "name": forms.TextInput(attrs={
                "class": "w-full border border-gray-300 rounded-lg p-2"
            }),
            "summary": forms.TextInput(attrs={
                "class": "w-full border border-gray-300 rounded-lg p-2"
            }),
            "content": forms.Textarea(attrs={
                "class": "w-full border border-gray-300 rounded-lg p-2",
                "rows": 6
            }),
            "start_date": forms.DateInput(attrs={
                "type": "date",
                "class": "w-full border border-gray-300 rounded-lg p-2"
            }),
            "end_date": forms.DateInput(attrs={
                "type": "date",
                "class": "w-full border border-gray-300 rounded-lg p-2"
            }),
            "prod_url": forms.URLInput(attrs={
                "class": "w-full border border-gray-300 rounded-lg p-2",
                "placeholder": "https://..."
            }),
            "github_url": forms.URLInput(attrs={
                "class": "w-full border border-gray-300 rounded-lg p-2",
                "placeholder": "https://github.com/..."
            }),
            "cover": forms.FileInput(attrs={"class": "w-full"}),
            "demo": forms.FileInput(attrs={"class": "w-full"}),
        }

    # 4. Labels personnalisés
    labels = {
        'name': 'Nom du projet',
        'type_p': 'Type de projet',
        'summary': 'Résumé court',
        'content': 'Description complète',
        'cover': 'Image de couverture',
        'demo': 'Vidéo de démonstration (MP4 / MKV / WEBM)',
        'prod_url': 'Lien du site en ligne',
        'github_url': 'Lien du dépôt GitHub',
    }

    # 5. Validation des dates
    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")

        if start_date and end_date and end_date < start_date:
            raise ValidationError("La date de fin ne peut pas être antérieure à la date de début.")
        
        return cleaned_data
    
class ReviewForm(forms.ModelForm):
    class Meta:
        model = ProjectReview
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.HiddenInput(), # On cache l'input car on va cliquer sur des étoiles
            'comment': forms.Textarea(attrs={
                'class': 'w-full p-4 rounded-2xl border-gray-100 bg-gray-50 focus:ring-2 focus:ring-[#1a6204] outline-none text-sm',
                'placeholder': 'Un petit mot sur le code ou le design ? (Optionnel)',
                'rows': 3
            }),
        }

