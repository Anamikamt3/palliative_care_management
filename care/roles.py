def role_of(user):
    if not user.is_authenticated:
        return None
    if user.is_superuser:
        return "admin"
    profile = getattr(user, "profile", None)
    return profile.role if profile else None

def context(request):
    return {"role": role_of(request.user)}
