from drf_spectacular.utils import OpenApiExample, OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import viewsets

from app.accounts.permissions import IsAdminOrGestor
from app.drivers.exceptions import DriverHasOpenMovementError
from app.drivers.filters import DriverFilter
from app.drivers.models import Driver
from app.drivers.serializers import DriverSerializer
from app.operations.models import MovementStatus


@extend_schema_view(
    list=extend_schema(
        tags=["Drivers"],
        summary="Listar motoristas",
        description="Retorna a lista paginada de motoristas. Filtros: name, cpf, is_active. Busca textual: name, cpf.",
        responses={200: DriverSerializer(many=True)},
    ),
    create=extend_schema(
        tags=["Drivers"],
        summary="Cadastrar motorista",
        description="Cria um novo motorista vinculado a um usuario. CPF e validado (formato e digitos verificadores).",
        responses={
            201: OpenApiResponse(description="Motorista criado com sucesso"),
            400: OpenApiResponse(
                description="Dados invalidos",
                examples=[
                    OpenApiExample("CPF invalido", value={"cpf": ["CPF invalido."]}),
                    OpenApiExample("CPF duplicado", value={"cpf": ["driver com este cpf ja existe."]}),
                ],
            ),
        },
    ),
    retrieve=extend_schema(
        tags=["Drivers"],
        summary="Detalhe do motorista",
        description="Retorna os dados completos de um motorista, incluindo cnh_status (valid, expiring_soon, expired).",
    ),
    partial_update=extend_schema(
        tags=["Drivers"],
        summary="Editar motorista",
        description="Atualiza nome, cnh_expiry, phone ou is_active do motorista.",
    ),
    destroy=extend_schema(
        tags=["Drivers"],
        summary="Inativar motorista",
        description="Inativa o motorista (soft delete). Bloqueado se houver movimentacao em aberto.",
        responses={
            204: OpenApiResponse(description="Motorista inativado"),
            400: OpenApiResponse(
                description="Motorista com movimentacao aberta",
                examples=[
                    OpenApiExample(
                        "Bloqueado",
                        value={"detail": "Motorista possui movimentacao em aberto e nao pode ser inativado."},
                    )
                ],
            ),
        },
    ),
)
class DriverViewSet(viewsets.ModelViewSet):
    queryset = Driver.objects.all()
    serializer_class = DriverSerializer
    permission_classes = [IsAdminOrGestor]
    filterset_class = DriverFilter
    search_fields = ["name", "cpf"]

    def perform_destroy(self, instance):
        if instance.movements.filter(status=MovementStatus.OPEN).exists():
            raise DriverHasOpenMovementError()
        instance.is_active = False
        instance.save()
