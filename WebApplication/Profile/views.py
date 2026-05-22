"""
Profile views for the Sky Engineering portal.

Three views:
  * profile_view       - read-only display of the logged-in user's profile
  * profile_edit_view  - edit firstName + lastName (custom User table)
  * password_change_view - change password (auth_user table)

Note on the two-table sync problem:
The project has TWO user tables:
  - auth_user (Django's built-in, used for login/auth)
  - User (the group's custom table, queried via raw SQL with managed=False)

Both are linked by username. We deliberately keep editing of username/email
out of scope for this profile page to avoid sync issues. Password lives only
on auth_user, so password change is safe.
"""

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.db import connection


def _get_user_profile(username):
    """
    Look up a custom User row plus their team and department info.

    Returns a dict with: firstName, lastName, email, role, skills,
    team_name, department_name. Any field that's not found is None.
    """
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT
                u.userID,
                u.firstName,
                u.lastName,
                u.email,
                e.role,
                e.skills,
                t.teamName,
                d.departmentName
            FROM User u
            LEFT JOIN Engineer e ON u.userID = e.userID
            LEFT JOIN Teams t ON e.teamID = t.teamID
            LEFT JOIN Department d ON t.departmentID = d.departmentID
            WHERE u.username = %s
            LIMIT 1
        """, [username])
        row = cursor.fetchone()

    if not row:
        return None

    return {
        'user_id': row[0],
        'first_name': row[1] or '',
        'last_name': row[2] or '',
        'email': row[3] or '',
        'role': row[4] or 'Not assigned',
        'skills': row[5] or 'Not specified',
        'team_name': row[6] or 'Not assigned',
        'department_name': row[7] or 'Not assigned',
    }


@login_required
def profile_view(request):
    """Display the logged-in user's profile (read-only)."""
    profile = _get_user_profile(request.user.username)

    context = {
        'profile': profile,
        'auth_user': request.user,
    }
    return render(request, 'Profile/profile.html', context)


@login_required
def profile_edit_view(request):
    """Allow the logged-in user to edit firstName and lastName."""
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()

        # Basic validation
        if len(first_name) > 100 or len(last_name) > 100:
            messages.error(request, "Name fields must be under 100 characters.")
            return redirect('profile_edit')

        # Update the custom User row
        with connection.cursor() as cursor:
            cursor.execute("""
                UPDATE User
                SET firstName = %s, lastName = %s
                WHERE username = %s
            """, [first_name, last_name, request.user.username])

        messages.success(request, "Profile updated.")
        return redirect('profile')

    profile = _get_user_profile(request.user.username)
    context = {'profile': profile}
    return render(request, 'Profile/profile_edit.html', context)


@login_required
def password_change_view(request):
    """Let the user change their password.

    We use Django's built-in password tools rather than rolling our own.
    """
    if request.method == 'POST':
        old_password = request.POST.get('old_password', '')
        new_password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')

        # Validate current password
        if not request.user.check_password(old_password):
            messages.error(request, "Current password is incorrect.")
            return redirect('password_change')

        # Validate new password matches confirmation
        if new_password != confirm_password:
            messages.error(request, "New passwords do not match.")
            return redirect('password_change')

        # Validate length (basic check; Django's password validators run on save)
        if len(new_password) < 8:
            messages.error(request, "Password must be at least 8 characters.")
            return redirect('password_change')

        # Set and save the new password
        request.user.set_password(new_password)
        request.user.save()

        # Crucial: keep the user logged in after password change
        update_session_auth_hash(request, request.user)

        messages.success(request, "Password changed successfully.")
        return redirect('profile')

    return render(request, 'Profile/password_change.html')