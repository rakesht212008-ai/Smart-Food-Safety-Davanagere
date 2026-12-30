from .roles import is_officer, is_official


def roles(request):
    user = request.user
    if not user.is_authenticated:
        return {}
    return {'is_officer': is_officer(user), 'is_official': is_official(user),
            'unread_count': user.notifications.filter(read=False).count()}
