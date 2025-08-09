from django.db.models.signals import post_save, pre_delete
from django.conf import settings
from django.shortcuts import get_object_or_404
from django.dispatch import receiver
from .models import CustomUser
from decouple import config # type: ignore
from django.contrib.auth import get_user_model
from django.core.mail import EmailMultiAlternatives
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.dispatch import receiver
from django.db.models.signals import post_save
from django.template.loader import render_to_string
from django.utils.encoding import smart_bytes
from django.urls import reverse
from django.core.mail import EmailMessage
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.utils.html import strip_tags
from rest_framework import status
from rest_framework.response import Response
from django.utils import timezone
from .models import UserProfile


User = settings.AUTH_USER_MODEL


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_profile(sender, instance, **kwargs):
    instance.userprofile.save()

# @receiver(post_save, sender=User)
# def send_welcome_email(sender, instance, created, **kwargs):
    # if created:
        # subject = "Welcome to Our Platform!"
        # message = f"Hi {instance.username},\n\nThank you for signing up!"
        # from_email = config("EMAIL_HOST_USER")
        # recipient_list = [instance.email]
        # send_mail(subject, message, from_email,recipient_list)


@receiver(post_save, sender=User)
def send_confirmation_email(sender, instance, created, **kwargs):
    if created:
        try:
            user = get_object_or_404(CustomUser, email=instance)
            subject = "Confirm Your Email Address"
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            message = render_to_string(
                "accounts/email_confirmation.html",
                {
                    "user": instance,
                    "domain": "localhost:8000",
                    "uid": uid,
                    "token": token,
                },
            )
            plain_message = strip_tags(message)
            from_email = config("EMAIL_HOST_USER")
            to = user.email
            send_mail(subject, plain_message, from_email, [to], html_message=message)
            # return Response({"Success": "Account verification email sent!"}, status=status.HTTP_200_OK)
        except Exception as e:
            raise e