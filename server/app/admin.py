from django.contrib import admin # type: ignore

# Register your models here.
from .models import *

admin.site.register(Succursale)
admin.site.register(Client)
admin.site.register(Assurance)
