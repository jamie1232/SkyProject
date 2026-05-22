# AUTHOR: Jack Connolly, Jamie Buttigieg

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth.views import LoginView
from django.contrib.auth.models import User
from django.db import connection
from Message.models import Message


def index(request):
    """Renders the home page for unauthenticated users or dashboard for authenticated users."""
    # Check if the user is authenticated
    if request.user.is_authenticated:
        # If authenticated, render the dashboard page
        return render(request, 'Dashboard/dashboard.html')
    # If not authenticated, render the home page
    return render(request, 'Home/home.html')


def help_page(request):
    """Renders the help page."""
    # Render the help page template
    return render(request, 'Home/help.html')


def contact_page(request):
    """Renders the contact page."""
    # Render the contact page template
    return render(request, 'Home/contact.html')


def forgot_password(request):
    """Handles forgot password functionality by finding user via username or email."""
    # Check if the request is a POST request
    if request.method == 'POST':
        # Get the identifier from the form (username or email)
        identifier = request.POST.get('identifier')
        print(identifier)
        # Try to find the user by username
        try:
            user = User.objects.get(username=identifier)
        except User.DoesNotExist:
            # If not found by username, try by email
            try:
                user = User.objects.get(email=identifier)
            except User.DoesNotExist:
                # If not found, show error message and re-render the form
                messages.error(request, "No account found with that information.")
                return render(request, 'Home/forgotPassword.html')

        # If user found, redirect to reset password page with user_id
        return redirect('reset_password', user_id=user.id)

    # If GET request, render the forgot password form
    return render(request, 'Home/forgotPassword.html')


def reset_password(request, user_id):
    """Allows resetting the password for a specific user."""
    # Get the user object or return 404 if not found
    user_to_edit = get_object_or_404(User, id=user_id)

    # Check if the request is a POST request
    if request.method == 'POST':
        # Get the new password and confirmation from the form
        new_password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # Check if passwords match
        if new_password == confirm_password:
            # Set the new password and save the user
            user_to_edit.set_password(new_password)
            user_to_edit.save()
            # Show success message and redirect to login
            messages.success(
                request,
                f"Password updated for {user_to_edit.username}. You can now login."
            )
            return redirect('login')
        else:
            # If passwords don't match, show error message
            messages.error(request, "Passwords do not match.")

    # Render the reset password form with the user context
    return render(request, 'Home/resetPassword.html', {'user_to_edit': user_to_edit})


def signup_page(request):
    """Handles user registration and creates a custom User entry in the database."""
    # Check if the request is a POST request
    if request.method == 'POST':
        # Create a form instance with POST data
        form = UserCreationForm(request.POST)

        # Validate the form
        if form.is_valid():
            # Save the user instance
            auth_user_instance = form.save()
            # Get username from the saved instance
            username = auth_user_instance.username
            email = auth_user_instance.email
            if email == "":
                email = None

            # Insert a custom User entry into the database
            with connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO User (username, email, firstName, lastName)
                    VALUES (%s, %s, %s, %s)
                """, [username, email, "", ""])

            # Redirect to login page after successful signup
            return redirect('login')
    else:
        # If GET request, create an empty form
        form = UserCreationForm()

    # Customize form fields
    for field_name, field in form.fields.items():
        # Remove help text
        field.help_text = ""
        # Add CSS class
        field.widget.attrs['class'] = 'pill-input'

        # Set placeholders based on field name
        if field_name == 'password1':
            field.widget.attrs['placeholder'] = 'Password'
        elif field_name == 'password2':
            field.widget.attrs['placeholder'] = 'Confirm Password'
        elif field_name == 'username':
            field.widget.attrs['placeholder'] = 'Username'
        else:
            field.widget.attrs['placeholder'] = field_name.capitalize()

    # Render the signup page with the form
    return render(request, 'Home/signup.html', {'form': form})


class UserLoginView(LoginView):
    """Custom login view with modified form placeholders and CSS classes."""
    # Specify the template for the login page
    template_name = 'Home/login.html'

    def get_form(self, form_class=None):
        # Get the form from the parent class
        form = super().get_form(form_class)
        # Set placeholders for username and password fields
        form.fields['username'].widget.attrs['placeholder'] = 'Username'
        form.fields['password'].widget.attrs['placeholder'] = 'Password'

        # Add CSS class to all fields
        for field in form.fields.values():
            field.widget.attrs['class'] = 'pill-input'

        # Return the customized form
        return form