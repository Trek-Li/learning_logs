from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User


class CustomUserAdmin(UserAdmin):
    """Customize the User admin to show useful account info."""

    list_display = (
        'username', 'email', 'first_name', 'last_name',
        'is_staff', 'date_joined', 'last_login',
        'topic_count', 'entry_count',
    )
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)

    @admin.display(description='Topics')
    def topic_count(self, obj):
        return obj.topic_set.count()

    @admin.display(description='Entries')
    def entry_count(self, obj):
        return obj.entry_set.count()


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)
