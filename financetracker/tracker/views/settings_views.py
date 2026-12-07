from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from tracker.models import UserProfile
from tracker.forms import UserProfileForm, UserUpdateForm


@login_required
def settings_view(request):
    user = request.user
    profile, _ = UserProfile.objects.get_or_create(user=user)

    # Handle AJAX dark mode toggle from base.html
    if request.GET.get('ajax') == 'theme' and request.method == 'POST':
        dark = request.POST.get('dark_mode') == '1'
        profile.dark_mode = dark
        profile.save()
        return JsonResponse({'ok': True})

    if request.method == 'POST':
        form_type = request.POST.get('form_type', 'profile')
        if form_type == 'preferences':
            user_form = UserUpdateForm(instance=user)
            profile_form = UserProfileForm(request.POST, instance=profile)
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, 'Preferences saved! ✅')
                return redirect('settings')
            else:
                messages.error(request, 'Please fix the errors below.')
        else:
            user_form = UserUpdateForm(request.POST, instance=user)
            profile_form = UserProfileForm(instance=profile)
            if user_form.is_valid():
                user_form.save()
                messages.success(request, 'Profile saved! ✅')
                return redirect('settings')
            else:
                messages.error(request, 'Please fix the errors below.')
    else:
        user_form = UserUpdateForm(instance=user)
        profile_form = UserProfileForm(instance=profile)

    return render(request, 'tracker/settings/settings.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'profile': profile,
    })
