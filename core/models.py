# from django.db import models
from django.db.models import (
    CharField, TextField, ImageField, 
    FileField, URLField, DateField, IntegerField, UniqueConstraint, TextChoices,
    ForeignKey, ManyToManyField, CASCADE, Avg
)
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.contrib.auth.models import AbstractUser
from helpers.utils import Time, SlugMixinField
from .consts import IMG_EXTENSION, VID_EXTENSION, URL_EXTENSION, FILE_EXTENSION
from django.core.validators import FileExtensionValidator, URLValidator, MaxValueValidator, MinValueValidator
from .validators import phone_validator, validate_max_5mb, validate_max_50mb


class User(AbstractUser):

    cv = FileField(
        'CV',
        validators=[FileExtensionValidator(
            FILE_EXTENSION,
            message=f'erreur. valid extensions : {FILE_EXTENSION}'
        ), validate_max_5mb],
        upload_to='user/cvs/%Y/%m',
        blank=True,
        null=True,
        default='user/cvs/default_cv.pdf'
    )

    location = CharField(
        'Localisation',
        max_length=100,
        blank=True,
        null=True,
        default='Côte d\'Ivoire'
    )

    bio = CharField(
        'Bio',
        max_length=255,
        help_text="Présentez-vous brièvement",
    )

    telephone = CharField(
        'Téléphone',
        validators=[phone_validator]
    )

    github = URLField(
        'Profil GitHub',
        max_length=500,
        blank=True
    )

    linkedin = URLField(
        'Profil LinkedIn',
        max_length=500,
        blank=True
    )

    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"

    def clean(self):
        super().clean()

        if self.github and not self.github.startswith(('http://', 'https://')):
            self.github = f'https://{self.github}'
        
        if self.github and "github.com" not in self.github:
            raise ValidationError({
                "github": "ce n'est pas un lien github valide (ex: github.com/mon-pseudo-username)"
            })

        if self.linkedin and not self.linkedin.startswith(('http://', 'https://')):
            self.linkedin = f'https://{self.linkedin}'


class TypeOfProject(Time):

    name = CharField(
        'Nom du type',
        unique=True,
        max_length=200,
        help_text='web/mobile/desktop/systèmes embarqués/jeux ...'
    )

    class Meta:
        verbose_name = 'Type de projet'
        verbose_name_plural = 'Types de projets'

    def __str__(self):
        return self.name


class Technology(Time):

    name = CharField(
        'Technologie',
        max_length=200,
        unique=True,
        help_text='React, Django, Flutter, ...'
    )

    class Meta:
        verbose_name = "Technologie"
        verbose_name_plural = "Technologies"

    def __str__(self):
        return self.name


class Project(SlugMixinField, Time):

    author = ForeignKey(
        User,
        verbose_name="Auteur",
        on_delete=CASCADE,
        related_name='projects'
    )

    type_p = ForeignKey(
        'TypeOfProject',
        verbose_name="Type de projet",
        on_delete=CASCADE,
        related_name='projects'
    )

    technology = ManyToManyField(
        'Technology',
        verbose_name="Technologies utilisées",
        related_name='projects'
    )

    start_date = DateField(
        'Date de début',
        null=True,
        blank=True
    )

    end_date = DateField(
        'Date de fin',
        null=True,
        blank=True,
        help_text="Laissez vide si le projet est toujours en cours"
    )

    class StateChoices(TextChoices):
        DRFT = 'DRFT', 'Brouillon'
        PEND = 'PEND', 'En attente'
        PROD = 'PROD', 'Live'
        REJ = 'REJ', 'Rejeté'

    '''STATE = [
        ('DRFT', 'Brouillon'),
        ('PEND', 'En attente'),
        ('PROD', 'Live'),
        ('REJ', 'Rejeté'),
    ]'''

    p_state = CharField(
        'Statut du projet',
        max_length=4,
        choices=StateChoices.choices,
        default=StateChoices.PEND,
    )

    cover = ImageField(
        'Image de couverture',
        blank=True,
        null=True,
        upload_to='projects/%Y/%m',
        validators=[
            FileExtensionValidator(
                IMG_EXTENSION,
                message=f'Erreur. Extension autorisée : {IMG_EXTENSION}'
            ),
            validate_max_50mb
        ],
    )

    name = CharField(
        'Titre du projet',
        max_length=100
    )

    summary = CharField(
        'Résumé court',
        max_length=100,
        help_text="Que fait l'application ?"
    )

    content = TextField(
        'Description du projet'
    )

    demo = FileField(
        'Vidéo de démonstration',
        upload_to='projects/vids/%Y/%m',
        validators=[
            FileExtensionValidator(
                VID_EXTENSION,
                message=f'Extension non autorisée : {VID_EXTENSION}'
            ),
            validate_max_50mb
        ],
        blank=True,
        null=True,
        help_text='Vidéo de démonstration du projet'
    )

    prod_url = URLField(
        'URL du projet en production',
        max_length=1000,
        validators=[URLValidator(schemes=URL_EXTENSION)],
        blank=True,
        null=True
    )

    github_url = URLField(
        'URL du dépôt GitHub',
        max_length=1000,
        validators=[URLValidator(schemes=URL_EXTENSION)],
        blank=True,
        null=True
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Projet"
        verbose_name_plural = "Projets"

    def clean(self):
        super().clean()

        if self.prod_url:
            self.prod_url = self.prod_url.strip()
            if not self.prod_url.startswith(('http://', 'https://')):
                self.prod_url = f'https://{self.prod_url}'

        if self.github_url:
            self.github_url = self.github_url.strip()
            if not self.github_url.startswith(('http://', 'https://')):
                self.github_url = f'https://{self.github_url}'

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f'Projet {self.name} par {self.author.username}'

    def get_absolute_url(self):
        return reverse('proj_detail', kwargs={'slug': self.slug})

    @property
    def average_rating(self):
        avg = (self.reviews.aggregate(Avg('rating'))['rating__avg'] or 0)
        return round(avg, 1) if avg else 0

    @property
    def total_reviews(self):
        return self.reviews.count()


class ProjectReview(Time):

    project = ForeignKey(
        Project,
        verbose_name="Projet",
        on_delete=CASCADE,
        related_name='reviews'
    )

    author = ForeignKey(
        User,
        verbose_name="Auteur",
        on_delete=CASCADE,
        related_name='reviews'
    )

    rating = IntegerField(
        'Note',
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text='Note de 1 à 5'
    )

    comment = TextField(
        'Commentaire',
        blank=True,
        null=True
    )

    class Meta:
        verbose_name = "Avis sur projet"
        verbose_name_plural = "Avis sur projets"
        constraints = [
            UniqueConstraint(fields=['project', 'author'], name='unique_review')
        ]

    def __str__(self):
        return f"{self.author.username} - {self.project.name} ({self.rating}/5)"