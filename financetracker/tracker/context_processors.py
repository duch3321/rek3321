from tracker.models import UserProfile


def user_profile(request):
    if request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        return {'user_profile': profile, 'currency_symbol': profile.currency_symbol}
    return {'user_profile': None, 'currency_symbol': '$'}

