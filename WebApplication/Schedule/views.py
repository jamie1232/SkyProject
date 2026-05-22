# AUTHOR:Jamie Buttigieg, Jack Connolly
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .forms import MeetingForm
from .models import Meeting
from Teams.models import Team

@login_required
def schedule_index(request):
    if request.method == 'POST':
        form = MeetingForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Meeting scheduled successfully.")
            return redirect('schedule')
    else:
        team = request.GET.get('team') #get team id from the redirect request
        initial_data = {} #create blank array to store data
        if team: #if there is an id passed
            teamName = Team.objects.filter(teamName=team).first()  #get the team name for the id given
            if teamName:
                initial_data['team'] = teamName #prefill the field with the team name of the team

        form = MeetingForm(initial=initial_data) #render the form with the information fetched

    upcoming_meetings = Meeting.objects.filter(
        date__gte=timezone.localdate()
    ).order_by('date', 'time')

    context = {
        'form': form,
        'upcoming_meetings': upcoming_meetings,
    }
    return render(request, 'Schedule/schedule.html', context)