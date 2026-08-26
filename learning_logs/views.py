from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import Http404
from django.core.paginator import Paginator

from .models import Topic, Entry
from .forms import TopicForm, EntryForm, SearchForm


ENTRIES_PER_PAGE = 5
PUBLIC_TOPICS_PER_PAGE = 10


def index(request):
    """The home page for Learning Log."""
    topic_count = 0
    entry_count = 0
    if request.user.is_authenticated:
        topic_count = Topic.objects.filter(owner=request.user).count()
        entry_count = Entry.objects.filter(topic__owner=request.user).count()

    public_topics = Topic.objects.filter(public=True).select_related('owner')[:5]

    context = {
        'topic_count': topic_count,
        'entry_count': entry_count,
        'public_topics': public_topics,
    }
    return render(request, 'learning_logs/index.html', context)


@login_required
def topics(request):
    """Show all topics for the current user."""
    topics = Topic.objects.filter(owner=request.user)
    context = {'topics': topics}
    return render(request, 'learning_logs/topics.html', context)


@login_required
def topic(request, topic_id):
    """Show a single topic and its entries, paginated."""
    topic = get_object_or_404(Topic, id=topic_id)
    if topic.owner != request.user:
        raise Http404

    entries_list = topic.entry_set.all()
    paginator = Paginator(entries_list, ENTRIES_PER_PAGE)
    page_number = request.GET.get('page')
    entries = paginator.get_page(page_number)

    context = {'topic': topic, 'entries': entries}
    return render(request, 'learning_logs/topic.html', context)


def public_topics(request):
    """Show all public topics."""
    topics_list = Topic.objects.filter(public=True).select_related('owner')
    paginator = Paginator(topics_list, PUBLIC_TOPICS_PER_PAGE)
    page_number = request.GET.get('page')
    topics = paginator.get_page(page_number)

    context = {'topics': topics}
    return render(request, 'learning_logs/public_topics.html', context)


def public_topic(request, topic_id):
    """Show a public topic and its entries."""
    topic = get_object_or_404(Topic, id=topic_id, public=True)
    entries_list = topic.entry_set.all()
    paginator = Paginator(entries_list, ENTRIES_PER_PAGE)
    page_number = request.GET.get('page')
    entries = paginator.get_page(page_number)

    context = {'topic': topic, 'entries': entries, 'readonly': True}
    return render(request, 'learning_logs/topic.html', context)


@login_required
def new_topic(request):
    """Add a new topic."""
    if request.method != 'POST':
        form = TopicForm()
    else:
        form = TopicForm(data=request.POST)
        if form.is_valid():
            new_topic = form.save(commit=False)
            new_topic.owner = request.user
            new_topic.save()
            return redirect('learning_logs:topics')

    context = {'form': form}
    return render(request, 'learning_logs/new_topic.html', context)


@login_required
def edit_topic(request, topic_id):
    """Edit an existing topic."""
    topic = get_object_or_404(Topic, id=topic_id)
    if topic.owner != request.user:
        raise Http404

    if request.method != 'POST':
        form = TopicForm(instance=topic)
    else:
        form = TopicForm(instance=topic, data=request.POST)
        if form.is_valid():
            form.save()
            return redirect('learning_logs:topic', topic_id=topic.id)

    context = {'topic': topic, 'form': form}
    return render(request, 'learning_logs/edit_topic.html', context)


@login_required
def new_entry(request, topic_id):
    """Add a new entry for a particular topic."""
    topic = get_object_or_404(Topic, id=topic_id)
    if topic.owner != request.user:
        raise Http404

    if request.method != 'POST':
        form = EntryForm()
    else:
        form = EntryForm(data=request.POST)
        if form.is_valid():
            new_entry = form.save(commit=False)
            new_entry.topic = topic
            new_entry.save()
            return redirect('learning_logs:topic', topic_id=topic_id)

    context = {'topic': topic, 'form': form}
    return render(request, 'learning_logs/new_entry.html', context)


@login_required
def edit_entry(request, entry_id):
    """Edit an existing entry."""
    entry = get_object_or_404(Entry, id=entry_id)
    topic = entry.topic
    if topic.owner != request.user:
        raise Http404

    if request.method != 'POST':
        form = EntryForm(instance=entry)
    else:
        form = EntryForm(instance=entry, data=request.POST)
        if form.is_valid():
            form.save()
            return redirect('learning_logs:topic', topic_id=topic.id)

    context = {'entry': entry, 'topic': topic, 'form': form}
    return render(request, 'learning_logs/edit_entry.html', context)


@login_required
def delete_entry(request, entry_id):
    """Delete an existing entry."""
    entry = get_object_or_404(Entry, id=entry_id)
    topic = entry.topic
    if topic.owner != request.user:
        raise Http404

    if request.method == 'POST':
        topic_id = topic.id
        entry.delete()
        return redirect('learning_logs:topic', topic_id=topic_id)

    context = {'entry': entry, 'topic': topic}
    return render(request, 'learning_logs/delete_entry.html', context)


@login_required
def delete_topic(request, topic_id):
    """Delete an existing topic and all of its entries."""
    topic = get_object_or_404(Topic, id=topic_id)
    if topic.owner != request.user:
        raise Http404

    if request.method == 'POST':
        topic.delete()
        return redirect('learning_logs:topics')

    context = {'topic': topic}
    return render(request, 'learning_logs/delete_topic.html', context)


@login_required
def search(request):
    """Search the current user's entries."""
    query = request.GET.get('q', '').strip()
    entries = []
    if query:
        entries = Entry.objects.filter(
            topic__owner=request.user,
            text__icontains=query,
        ).order_by('-date_added').select_related('topic')

    context = {
        'form': SearchForm(initial={'q': query}),
        'query': query,
        'entries': entries,
    }
    return render(request, 'learning_logs/search_results.html', context)


@login_required
def profile(request):
    """Show the current user's profile."""
    user = request.user
    topics = Topic.objects.filter(owner=user)
    public_topics = topics.filter(public=True)
    entry_count = Entry.objects.filter(topic__owner=user).count()

    context = {
        'profile_user': user,
        'topic_count': topics.count(),
        'public_topic_count': public_topics.count(),
        'entry_count': entry_count,
    }
    return render(request, 'learning_logs/profile.html', context)


def user_profile(request, username):
    """Show another user's public profile."""
    profile_user = get_object_or_404(User, username=username)
    topics = Topic.objects.filter(owner=profile_user, public=True)
    entry_count = Entry.objects.filter(topic__owner=profile_user).count()

    context = {
        'profile_user': profile_user,
        'topic_count': topics.count(),
        'entry_count': entry_count,
        'topics': topics,
    }
    return render(request, 'learning_logs/user_profile.html', context)
