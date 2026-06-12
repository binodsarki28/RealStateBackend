from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'username', 'full_name', 'role', 'phone_number', 'is_verified', 'is_approved']

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True, min_length=6,
        error_messages={'required': 'Password is required', 'blank': 'Password is required'}
    )
    role = serializers.ChoiceField(
        choices=[('USER', 'User'), ('AGENT', 'Agent')],
        error_messages={'required': 'Role is required', 'invalid_choice': 'Role must be USER or AGENT'}
    )

    class Meta:
        model = User
        fields = ['email', 'username', 'full_name', 'password', 'role', 'phone_number']
        extra_kwargs = {
            'email': {'error_messages': {'required': 'Email is required', 'blank': 'Email is required'}},
            'username': {'error_messages': {'required': 'Username is required', 'blank': 'Username is required'}},
            'full_name': {'required': True, 'error_messages': {'required': 'Full name is required', 'blank': 'Full name is required'}},
            'phone_number': {'required': True, 'error_messages': {'required': 'Phone number is required', 'blank': 'Phone number is required'}},
        }

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already exists")
        return value

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username already exists")
        return value

    def validate_phone_number(self, value):
        if value:
            if not (value.startswith('98') or value.startswith('97')):
                raise serializers.ValidationError("Enter valid nepali number")
            if len(value) != 10:
                raise serializers.ValidationError("Phone number must be exactly 10 digits")
            if User.objects.filter(phone_number=value).exists():
                raise serializers.ValidationError("Phone number already exists")
        return value

    def create(self, validated_data):
        # Agents need admin approval, regular users are auto-approved
        if validated_data.get('role') == 'AGENT':
            validated_data['is_approved'] = False
        else:
            validated_data['is_approved'] = True
        user = User.objects.create_user(**validated_data)
        return user

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(
        error_messages={'required': 'Email is required', 'blank': 'Email is required'}
    )
    password = serializers.CharField(
        error_messages={'required': 'Password is required', 'blank': 'Password is required'}
    )

    def validate(self, data):
        user = authenticate(email=data['email'], password=data['password'])
        if not user:
            raise serializers.ValidationError("Invalid credentials")
        if not user.is_approved:
            raise serializers.ValidationError("Your account is pending admin approval")
        return user
