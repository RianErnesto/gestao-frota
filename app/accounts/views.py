from drf_spectacular.utils import OpenApiExample, OpenApiResponse, extend_schema
from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from app.accounts.permissions import IsAdmin
from app.accounts.serializers import LoginSerializer, UserCreateSerializer


class LoginView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Auth"],
        summary="Login",
        description="Autentica o usuario com email e senha. Retorna access e refresh tokens JWT. O campo remember_me estende a validade do refresh token.",
        request=LoginSerializer,
        responses={
            200: OpenApiResponse(
                description="Login realizado com sucesso",
                examples=[
                    OpenApiExample(
                        "Sucesso",
                        value={
                            "access": "eyJhbGciOiJIUzI1NiIs...",
                            "refresh": "eyJhbGciOiJIUzI1NiIs...",
                        },
                    )
                ],
            ),
            401: OpenApiResponse(
                description="Credenciais invalidas",
                examples=[
                    OpenApiExample(
                        "Erro",
                        value={"detail": "Credenciais invalidas."},
                    )
                ],
            ),
        },
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            return Response(serializer.validated_data, status=status.HTTP_200_OK)
        if "detail" in serializer.errors:
            return Response(
                {"detail": "Credenciais invalidas."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserCreateView(generics.CreateAPIView):
    serializer_class = UserCreateSerializer
    permission_classes = [IsAdmin]

    @extend_schema(
        tags=["Auth"],
        summary="Criar usuario",
        description="Cria um novo usuario no sistema. Apenas administradores podem criar usuarios.",
        responses={
            201: OpenApiResponse(
                description="Usuario criado com sucesso",
                examples=[
                    OpenApiExample(
                        "Sucesso",
                        value={
                            "id": "550e8400-e29b-41d4-a716-446655440000",
                            "email": "novo@frota.com",
                            "name": "Novo Usuario",
                            "role": "motorista",
                        },
                    )
                ],
            ),
            400: OpenApiResponse(description="Dados invalidos ou email duplicado"),
            401: OpenApiResponse(description="Token ausente ou invalido"),
            403: OpenApiResponse(description="Sem permissao (apenas admin)"),
        },
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)
