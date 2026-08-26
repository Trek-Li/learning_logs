from django.contrib import admin

from .models import Topic, Entry


class EntryInline(admin.TabularInline):
    """Show a topic's entries inline on the topic admin page."""

    model = Entry
    extra = 0
    fields = ('text', 'date_added', 'updated_at')
    readonly_fields = ('date_added', 'updated_at')


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    """Admin configuration for Topic."""

    list_display = ('text', 'owner', 'public', 'date_added', 'entry_count')
    list_filter = ('public', 'date_added')
    search_fields = ('text', 'owner__username')
    ordering = ('-date_added',)
    inlines = [EntryInline]

    @admin.display(description='Entries')
    def entry_count(self, obj):
        return obj.entry_set.count()


@admin.register(Entry)
class EntryAdmin(admin.ModelAdmin):
    """Admin configuration for Entry."""

    list_display = ('topic', 'owner', 'date_added', 'updated_at', 'short_text')
    list_filter = ('date_added', 'updated_at', 'topic')
    search_fields = ('text', 'topic__text', 'topic__owner__username')
    ordering = ('-date_added',)

    @admin.display(description='Owner')
    def owner(self, obj):
        return obj.topic.owner

    @admin.display(description='Preview')
    def short_text(self, obj):
        return obj.text[:75]
