#  Author : Musa Syfullah Hamzah, Jack Connolly

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.contrib.auth import logout
from django.http import HttpResponseRedirect
from django.contrib.auth.models import User

from .forms import MessageForm
from .models import Message


@login_required
def inbox(request):
    messages = Message.objects.filter(
        recipient=request.user,
        is_draft=False
    ).order_by('-sent_at', '-created_at')

    return render(request, 'Message/inbox.html', {'messages': messages})


@login_required
def sent_messages(request):
    messages = Message.objects.filter(
        sender=request.user,
        is_draft=False
    ).order_by('-sent_at', '-created_at')

    return render(request, 'Message/sent.html', {'messages': messages})


@login_required
def drafts(request):
    messages = Message.objects.filter(
        sender=request.user,
        is_draft=True
    ).order_by('-updated_at')

    return render(request, 'Message/drafts.html', {'messages': messages})


@login_required
def compose_message(request, pk=None):
    draft = None
    initial_data = {}

    if pk:
        draft = get_object_or_404(Message, pk=pk, sender=request.user, is_draft=True)
    teamManagerID = request.GET.get('to') #get managerID for team passed to the compose page from redirect
    if teamManagerID and not draft: #make sure manager exists
        try:
            recipient = User.objects.get(id=teamManagerID) #get manager from the user table
            initial_data['recipient'] = recipient #set recipient to the manager
        except (User.DoesNotExist, ValueError): #if user does not exist then pass
            pass
    if request.method == 'POST':
        form = MessageForm(request.POST, instance=draft, user=request.user)

        if form.is_valid():
            message = form.save(commit=False)
            message.sender = request.user
            action = request.POST.get('action')

            if action == 'save_draft':
                message.is_draft = True
                message.save()
                return redirect('messaging:drafts')

            if action == 'send':
                message.is_draft = False
                message.sent_at = timezone.now()
                message.save()
                return redirect('messaging:sent')
    else:
        form = MessageForm(instance=draft, user=request.user,initial=initial_data) #pass the array containing the manager details to the form

    return render(request, 'Message/compose.html', {'form': form, 'draft': draft})


@login_required
def message_detail(request, pk):
    message = get_object_or_404(Message, pk=pk)

    if message.sender != request.user and message.recipient != request.user:
        return redirect('messaging:inbox')

    if message.recipient == request.user and not message.is_read:
        message.is_read = True
        message.save()

    return render(request, 'Message/detail.html', {'message': message})


@login_required
def delete_draft(request, pk):
    draft = get_object_or_404(Message, pk=pk, sender=request.user, is_draft=True)

    if request.method == 'POST':
        draft.delete()
        return redirect('messaging:drafts')

    return render(request, 'Message/delete_draft.html', {'draft': draft})

def logout_user(request):
    logout(request)
    return redirect('login')