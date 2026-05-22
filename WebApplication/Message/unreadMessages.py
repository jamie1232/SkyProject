#AUTHOR: Jack Connolly
from .models import Message

def unread_messages(request):
    if request.user.is_authenticated:
        unreadMessages = Message.objects.filter(
            recipient=request.user,
            is_read=False).count()
        return{"unreadMessages": unreadMessages}
    return {"unreadMessages":0}

