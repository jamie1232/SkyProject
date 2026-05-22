import threading

_thread_locals = threading.local()

class GlobalGetUser:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        _thread_locals.user = request.user if request.user.is_authenticated else None
        response = self.get_response(request)
        _thread_locals.user = None
        return response

def get_user():
    user = getattr(_thread_locals, 'user', None)
    if user and user.is_authenticated:
        return user.id
    return None