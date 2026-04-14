from drf_spectacular.utils import OpenApiExample, OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import IsAdminOrGestor
from vehicles.exceptions import VehicleHasOpenMovementError
from vehicles.filters import VehicleFilter
from vehicles.models import Vehicle
from vehicles.serializers import VehicleSerializer

MOVEMENT_STATUS_OPEN = "open"


@extend_schema_view(
    list=extend_schema(
        tags=["Vehicles"],
        summary="Listar veiculos",
        description="Retorna a lista paginada de veiculos. Filtros: status, brand, year. Busca textual: plate, model.",
        responses={200: VehicleSerializer(many=True)},
    ),
    create=extend_schema(
        tags=["Vehicles"],
        summary="Cadastrar veiculo",
        description="Cria um novo veiculo. Placa validada nos formatos ABC-1234 e ABC1D23 (Mercosul). Status inicial: Disponivel.",
        responses={
            201: OpenApiResponse(description="Veiculo criado com sucesso"),
            400: OpenApiResponse(
                description="Dados invalidos",
                examples=[
                    OpenApiExample("Placa invalida", value={"plate": ["Placa deve seguir o formato ABC-1234 ou ABC1D23 (Mercosul)."]}),
                    OpenApiExample("Placa duplicada", value={"plate": ["vehicle com este plate ja existe."]}),
                ],
            ),
        },
    ),
    retrieve=extend_schema(
        tags=["Vehicles"],
        summary="Detalhe do veiculo",
        description="Retorna os dados completos de um veiculo.",
    ),
    partial_update=extend_schema(
        tags=["Vehicles"],
        summary="Editar veiculo",
        description="Atualiza model, current_km, status ou outros campos do veiculo.",
    ),
    destroy=extend_schema(
        tags=["Vehicles"],
        summary="Remover veiculo",
        description="Remove o veiculo da frota. Bloqueado se houver movimentacao em aberto.",
        responses={
            204: OpenApiResponse(description="Veiculo removido"),
            400: OpenApiResponse(
                description="Veiculo com movimentacao aberta",
                examples=[
                    OpenApiExample(
                        "Bloqueado",
                        value={"detail": "Veiculo possui movimentacao em aberto e nao pode ser removido."},
                    )
                ],
            ),
        },
    ),
)
class VehicleViewSet(viewsets.ModelViewSet):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerializer
    filterset_class = VehicleFilter
    search_fields = ["plate", "model"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticated()]
        return [IsAdminOrGestor()]

    def perform_destroy(self, instance):
        movements_manager = getattr(instance, "movements", None)
        has_open_movements = (
            movements_manager.filter(status=MOVEMENT_STATUS_OPEN).exists()
            if movements_manager is not None
            else False
        )
        if has_open_movements:
            raise VehicleHasOpenMovementError()
        instance.delete()
