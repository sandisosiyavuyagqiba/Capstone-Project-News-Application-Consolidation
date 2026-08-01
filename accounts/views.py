"""Views for account registration."""

from django.contrib import messages
from django.shortcuts import redirect, render

from accounts.forms import RegistrationForm


def register(request):
    """
    Register a Reader, Editor, or Journalist account.

    Pseudocode:
    1. Show a blank registration form for a GET request.
    2. Check the submitted details for a POST request.
    3. Save the CustomUser when the details are valid.
    4. Let the user know they can log in with the new account.
    """
    if request.user.is_authenticated:
        return redirect('article-list')

    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your account was created. You can now log in.')
            return redirect('login')
    else:
        form = RegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})
