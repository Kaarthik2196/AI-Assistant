from django.contrib import admin
from django.contrib.auth.models import User
from api.models import OTP, UserQuota

admin.site.register(OTP)
admin.site.register(UserQuota)
