#  Author : Musa Syfullah Hamzah , Jamie Buttigieg

from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.apps import apps
from django.contrib.auth import get_user_model
from django.utils import timezone
from Message.models import Message


def logout_view(request):
    logout(request)
    return redirect('login')


def safe_count(app_label, model_name):
    try:
        model = apps.get_model(app_label, model_name)
        return model.objects.count()
    except Exception:
        return 0


@login_required
def dashboardhome(request):
    User = get_user_model()

    viewmode = request.GET.get("view", "grid").lower()
    if viewmode not in ["grid", "list"]:
        viewmode = "grid"

    recent_messages = Message.objects.order_by('-updated_at')[:5]

    upcoming_meetings = []
    try:
        Meeting = apps.get_model('Schedule', 'Meeting')
        upcoming_meetings = Meeting.objects.filter(
            date__gte=timezone.localdate()
        ).order_by('date', 'time')[:5]
    except Exception:
        upcoming_meetings = []

    context = {
        'viewmode': viewmode,
        'totalusers': User.objects.count(),
        'totalmessages': Message.objects.count(),
        'totalteams': safe_count('Teams', 'Team'),
        'totaldepartments': safe_count('Organisation', 'Department'),
        'draftmessages': Message.objects.filter(is_draft=True).count(),
        'sentmessages': Message.objects.filter(is_draft=False).count(),
        'recentmessages': recent_messages,
        'upcomingmeetings': upcoming_meetings,
    }

    return render(request, "Dashboard/dashboard.html", context)