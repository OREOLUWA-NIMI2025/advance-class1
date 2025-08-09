from django.shortcuts import render, get_object_or_404
from rest_framework.views import APIView
from rest_framework import status
from .serializers import CustomUserRegistrationSerializer, InitiatePasswordResetSerializer, PasswordChangeSerializer, PasswordResetSerializer
from rest_framework.response import Response
from django.core.mail import send_mail
from decouple import config
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import smart_str
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import CustomUser
from decouple import config
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth import get_user_model
from django.utils.encoding import force_str

User = get_user_model()

class RegistrationAPIView(APIView):
    def post(self, reuqest, fomrat=None):
        serializer = CustomUserRegistrationSerializer(data=reuqest.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {
                "Success": "Account creation successful, check your email for verification link!",
            },
            status=status.HTTP_201_CREATED,
        )
    

class ConfirmEmailView(APIView):
    def get(self, request, uidb64, token):
        try:
            uid = smart_str(urlsafe_base64_decode(uidb64))
            user = get_user_model().objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, get_user_model().DoesNotExist):
            return Response({"error": "Invalid user ID"}, status=status.HTTP_400_BAD_REQUEST)

        if default_token_generator.check_token(user, token):
            user.is_active = True
            user.save()
            return Response({"message": "Email confirmation successful"})
        else:
            return Response({"error": "Invalid token"}, status=status.HTTP_400_BAD_REQUEST)
        
class PasswordChangeAPIView(APIView):
         
    permission_classes = [IsAuthenticated]

    def post(self, request, format=None):
        current_user = CustomUser.objects.get(email=request.user)
        serializer = PasswordChangeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        current_user.set_password(serializer.validated_data['new_password'])
        current_user.save()
        return Response({"Success": "Password changed successfully"}, status=status.HTTP_200_OK)
    

class InitiatePasswordResetView(APIView):
    permission_classes = [AllowAny]
  
    def post(self, request, format=None):
        serializer = InitiatePasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        user = get_object_or_404(CustomUser, email=email)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        reset_link = f"https://127.0.0.1:8000/reset-password/{uid}/{token}/"
      
        subject = 'Password Reset!'
        html_message = render_to_string('accounts/password_reset_email.html', {'uid': uid, 'token': token, 'reset_link': reset_link})
        plain_message = strip_tags(html_message)
        from_email = config('EMAIL_HOST_USER')  # Replace with your email
        to = email
        send_mail(subject, plain_message, from_email, [to], html_message=html_message)
        return Response({"Success": "Password Reset email sent!"}, status=status.HTTP_200_OK)
  


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    def post(self, request, uidb64, token, format=None):
        serializer = PasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = get_user_model().objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, get_user_model().DoesNotExist):
            user = None
        if user is not None and default_token_generator.check_token(user, token):
            new_password = serializer.validated_data.get('new_password')
            user.set_password(new_password)
            user.save()
            return Response({'message': 'Password reset successfully'}, status=status.HTTP_200_OK)
        else:
            return Response({'message': 'Invalid reset link'}, status=status.HTTP_400_BAD_REQUEST)