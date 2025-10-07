from rest_framework_simplejwt.authentication import JWTAuthentication

class BrowsableJWTAuthentication(JWTAuthentication):
    """
    Allow JWT token via 'Authorization' header OR 'token' query param
    specifically for DRF browsable API.
    """

    def authenticate(self, request):
        # If token is provided in ?token= in the URL
        token = request.query_params.get('token')
        if token:
            request.META['HTTP_AUTHORIZATION'] = f'Bearer {token}'
        return super().authenticate(request)
