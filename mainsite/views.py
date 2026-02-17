import json
from openai import OpenAI
from django.conf import settings
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import login
from .serializers import (
    RegisterSerializer, LoginSerializer, UserSerializer,
    TopicStudySerializer, PromptSerializer,
)
from .models import TopicStudy, TopicPart

@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response({
            'message': 'Usuario registrado exitosamente',
            'user': UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        login(request, user)
        return Response({
            'message': 'Login exitoso',
            'user': UserSerializer(user).data
        }, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile_view(request):
    serializer = UserSerializer(request.user)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_topic_view(request):
    serializer = PromptSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    prompt = serializer.validated_data['prompt']

    client = OpenAI(
        api_key=settings.OPENAI_API_KEY,
        base_url=settings.OPENAI_BASE_URL,
    )

    system_message = (
        'You are a study assistant. Given a topic, generate study material divided into parts. '
        'Respond ONLY with valid JSON in this exact format, no extra text:\n'
        '{"parts": [{"title": "Part title", "content": "Part content explaining the concept"}]}\n'
        'Generate between 5 and 10 parts. Each part should have a clear title and detailed educational content.'
    )

    try:
        completion = client.chat.completions.create(
            model='gpt-oss-20b',
            response_format={'type': 'json_object'},
            messages=[
                {
                    'role': 'system',
                    'content': system_message
                },
                {
                    'role': 'user',
                    'content': prompt
                }
            ]
        )

        response_text = completion.choices[0].message.content

        # Clean response in case AI wraps it in markdown code blocks
        cleaned = response_text.strip()
        if cleaned.startswith('```'):
            cleaned = cleaned.split('\n', 1)[-1]
            cleaned = cleaned.rsplit('```', 1)[0]
            cleaned = cleaned.strip()

        data = json.loads(cleaned)
        parts = data.get('parts', [])

        if not parts:
            return Response(
                {'error': 'No se pudieron generar las partes del tema.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        topic = TopicStudy.objects.create(user=request.user, prompt=prompt)

        for i, part in enumerate(parts, start=1):
            TopicPart.objects.create(
                topic=topic,
                part_number=i,
                title=part.get('title', f'Parte {i}'),
                content=part.get('content', ''),
            )

        return Response(TopicStudySerializer(topic, context={'request': request}).data, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response(
            {'error': f'Error al generar el tema: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def history_view(request):
    topics = TopicStudy.objects.filter(user=request.user)
    serializer = TopicStudySerializer(topics, many=True, context={'request': request})
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def favorite_toggle_view(request, topic_id):
    try:
        topic = TopicStudy.objects.get(id=topic_id, user=request.user)
    except TopicStudy.DoesNotExist:
        return Response(
            {'error': 'Topic no encontrado.'},
            status=status.HTTP_404_NOT_FOUND
        )

    if topic.favorited_by.filter(id=request.user.id).exists():
        topic.favorited_by.remove(request.user)
        is_favorite = False
        message = 'Eliminado de favoritos.'
    else:
        topic.favorited_by.add(request.user)
        is_favorite = True
        message = 'Agregado a favoritos.'

    return Response({
        'message': message,
        'is_favorite': is_favorite,
        'topic_id': topic.id,
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def favorites_list_view(request):
    topics = request.user.favorite_topics.all()
    serializer = TopicStudySerializer(topics, many=True, context={'request': request})
    return Response(serializer.data, status=status.HTTP_200_OK)
