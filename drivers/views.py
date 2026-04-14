from drf_spectacular.utils import OpenApiExample, OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import viewsets

from accounts.permissions import IsAdminOrGestor
from drivers.exceptions import DriverHasOpenMovementError
from drivers.filters import DriverFilter
from drivers.models import Driver
from drivers.serializers import DriverSerializer

MOVEMENT_STATUS_OPEN = "open"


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
        movements_manager = getattr(instance, "movements", None)
        has_open_movements = (
            movements_manager.filter(status=MOVEMENT_STATUS_OPEN).exists()
            if movements_manager is not None
            else False
        )
        if has_open_movements:
            raise DriverHasOpenMovementError()
        instance.is_active = False
        instance.save()
