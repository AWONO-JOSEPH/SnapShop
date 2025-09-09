import uuid
from django.db import models # type: ignore
from django.contrib.auth.models import AbstractUser # type: ignore

class User(AbstractUser):
    id = models.UUIDField(primary_key=True, editable=False, db_index=True, default=uuid.uuid4)
    
    # Custom fields
    DOB = models.DateField(blank=True, null=True)
    Town = models.CharField(max_length=255, blank=False, null=False)
    email = models.EmailField(max_length=255, blank=False, null=False, unique=True)

    # Additional boolean fields for user roles
    is_system_admin = models.BooleanField(default=False)
    is_task_admin = models.BooleanField(default=False)
    is_task_account_manager = models.BooleanField(default=False)
    is_repartitor = models.BooleanField(default=False)
    is_member = models.BooleanField(default=True)

    # Ensure that required fields are defined correctly
    REQUIRED_FIELDS = ['first_name', 'last_name', 'email']

    def __str__(self):
        return self.username

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_picture = models.ImageField(upload_to='profile_pictures/', null=True, blank=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"
