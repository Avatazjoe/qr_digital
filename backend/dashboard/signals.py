import os
from django.db.models.signals import post_delete
from django.dispatch import receiver
from .models import Asset, Business

@receiver(post_delete, sender=Asset)
def auto_delete_file_on_delete(sender, instance, **kwargs):
    """
    Deletes file from filesystem
    when corresponding `Asset` object is deleted.
    """
    if instance.file:
        if os.path.isfile(instance.file.path):
            os.remove(instance.file.path)

@receiver(post_delete, sender=Business)
def auto_delete_logo_on_delete(sender, instance, **kwargs):
    """
    Deletes logo from filesystem
    when corresponding `Business` object is deleted.
    """
    if instance.logo:
        if os.path.isfile(instance.logo.path):
            os.remove(instance.logo.path)
