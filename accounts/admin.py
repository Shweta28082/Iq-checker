from django.contrib import admin

from .models import PhoneOTP, Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "date_of_birth", "age", "created_at")
    search_fields = ("user__username", "user__first_name", "user__email", "phone")


@admin.register(PhoneOTP)
class PhoneOTPAdmin(admin.ModelAdmin):
    """Read-only log of codes sent (the codes themselves are hashed and can't be seen)."""

    list_display = ("phone", "purpose", "created_at", "expires_at", "attempts", "is_used")
    list_filter = ("purpose", "is_used")
    search_fields = ("phone",)
    readonly_fields = [f.name for f in PhoneOTP._meta.fields]

    def has_add_permission(self, request):
        return False
