from rest_framework import serializers
from django.contrib.auth import get_user_model, authenticate
from django.contrib.auth.password_validation import validate_password
from .models import TopicStudy, TopicPart

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'name', 'lastname']
        read_only_fields = ['id']

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'name', 'lastname', 'password', 'password2']

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Las contraseñas no coinciden."})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            name=validated_data['name'],
            lastname=validated_data['lastname'],
            password=validated_data['password']
        )
        return user

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, required=True)

    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')

        if email and password:
            try:
                user = User.objects.get(email=email)
                user = authenticate(email=email, password=password)
            except User.DoesNotExist:
                user = None

            if not user:
                raise serializers.ValidationError('Credenciales inválidas.')

            if not user.is_active:
                raise serializers.ValidationError('Usuario inactivo.')
        else:
            raise serializers.ValidationError('Debe incluir "email" y "password".')

        attrs['user'] = user
        return attrs


class TopicPartSerializer(serializers.ModelSerializer):
    class Meta:
        model = TopicPart
        fields = ['id', 'part_number', 'title', 'content']


class TopicStudySerializer(serializers.ModelSerializer):
    parts = TopicPartSerializer(many=True, read_only=True)
    is_favorite = serializers.SerializerMethodField()

    class Meta:
        model = TopicStudy
        fields = ['id', 'prompt', 'created_at', 'parts', 'is_favorite']

    def get_is_favorite(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.favorited_by.filter(id=request.user.id).exists()
        return False


class PromptSerializer(serializers.Serializer):
    prompt = serializers.CharField(required=True, max_length=500)
