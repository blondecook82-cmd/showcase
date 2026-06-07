from django.db.models import Model, DateTimeField, SlugField
from django.utils.text import slugify
import uuid

class Time(Model):
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)

    class Meta:
        abstract = True

class SlugMixinField(Model):
    slug = SlugField(unique=True, max_length=255, blank=True)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self.slug:
            # Cherche 'name', sinon 'title', sinon met 'item' par défaut
            display_name = getattr(self, 'name', getattr(self, 'title', 'item'))
            
            # Génère le slug de base + petit UUID de 8 caractères
            unique_suffix = str(uuid.uuid4())[:8]
            self.slug = f"{slugify(display_name)}-{unique_suffix}"
            
        super().save(*args, **kwargs)
