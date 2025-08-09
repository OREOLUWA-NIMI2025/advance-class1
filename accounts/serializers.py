import re
from rest_framework import serializers
from .models import CustomUser

class CustomUserRegistrationSerializer(serializers.ModelSerializer):
    password2 = serializers.CharField(style={"input_type": "password"}, write_only=True)

    class Meta:
        model = CustomUser
        fields = ["username", "email", "phone_number", "password", "password2"]
        extra_kwargs = {"password": {"write_only": True}}

    def save(self):
        user = CustomUser(
            username=self.validated_data["username"],
            email=self.validated_data["email"],
            phone_number=self.validated_data["phone_number"],
        )
        password = self.validated_data["password"]
        password2 = self.validated_data["password2"]

        if password != password2:
            raise serializers.ValidationError({"Error": "Both passwords must match"})

        user.set_password(password)
        user.save()
        return user
    
class PasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(max_length=100, required=True)
    confirm_new_password = serializers.CharField(max_length=100, required=True)

    def validate(self, data):
        new_password = data.get("new_password")
        confirm_new_password = data.get("confirm_new_password")


        if len(new_password) < 8:
            raise serializers.ValidationError({"Error": "Password must be at least 8 characters long"})
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', new_password):
            raise serializers.ValidationError({"password": "New password must contain at least one special character (!@#$%^&* etc.)."})


        if new_password != confirm_new_password:
            raise serializers.ValidationError(
                "The new password and its confirmation do not match."
            )

        return data


class InitiatePasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()
    def validate_email(self, value):
        if CustomUser.objects.filter(email=value).exists():
            return value
        raise serializers.ValidationError("Email address does not exist.")


class PasswordResetSerializer(serializers.Serializer):
    new_password = serializers.CharField(max_length=20, style= {'input_type': 'password'}, write_only=True)
    confirm_new_password = serializers.CharField(max_length=20, style= {'input_type': 'password'}, write_only=True)
    def validate_passwords(self, value):
        if self.new_password != self.confirm_new_password:
            raise serializers.ValidationError({"Response": "Both passwords must match"})