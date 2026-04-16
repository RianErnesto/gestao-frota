from drf_spectacular.utils import OpenApiExample, OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from app.accounts.models import Role
from app.accounts.permissions import IsAdmin, IsAdminOrGestor, IsMotorista
from app.operations.filters import FuelingFilter, MaintenanceFilter, MovementFilter
from app.operations.models import Fueling, Maintenance, Movement
from app.operations.serializers import (
    FuelingSerializer,
    MaintenanceSerializer,
    MovementEditSerializer,
    MovementReturnSerializer,
    MovementSerializer,
)


@extend_schema_view(
    list=extend_schema(
        tags=["Movements"],
        summary="Listar movimentacoes",
        description="Retorna a lista paginada de movimentacoes ordenadas por data de saida decrescente. Filtros: vehicle, driver, status, departed_after, departed_before.",
        responses={200: MovementSerializer(many=True)},
    ),
    create=extend_schema(
        tags=["Movements"],
        summary="Registrar saida",
        description="Registra a saida de um veiculo. O motorista e identificado automaticamente pelo token. Muda o status do veiculo para Indisponivel. Requer upload de foto (multipart/form-data).",
        request=MovementSerializer,
        responses={
            201: OpenApiResponse(description="Saida registrada com sucesso"),
            400: OpenApiResponse(
                description="Validacao falhou",
                examples=[
                    OpenApiExample("Veiculo indisponivel", value={"vehicle": "Veiculo nao esta disponivel para saida."}),
                    OpenApiExample("CNH vencida", value={"driver": "CNH do motorista esta vencida."}),
                    OpenApiExample("Km invalido", value={"departure_km": "Km de saida deve ser maior ou igual ao km atual do veiculo."}),
                    OpenApiExample("Dupla saida", value={"vehicle": "Veiculo ja possui uma movimentacao em aberto."}),
                ],
            ),
        },
    ),
    retrieve=extend_schema(
        tags=["Movements"],
        summary="Detalhe da movimentacao",
        description="Retorna os dados completos de uma movimentacao, incluindo km, fotos, datas e destino.",
    ),
    partial_update=extend_schema(
        tags=["Movements"],
        summary="Editar movimentacao",
        description="Edita campos de uma movimentacao para correcao (destino, km, datas). Se o km de retorno for editado e for o registro mais recente, atualiza o km_atual do veiculo.",
    ),
    destroy=extend_schema(
        tags=["Movements"],
        summary="Excluir movimentacao",
        description="Exclui uma movimentacao. Apenas administradores.",
    ),
)
class MovementViewSet(viewsets.ModelViewSet):
    queryset = Movement.objects.select_related("driver", "vehicle").all()
    filterset_class = MovementFilter
    search_fields = ["destination"]

    def get_serializer_class(self):
        if self.action == "create":
            return MovementSerializer
        if self.action in ("update", "partial_update"):
            return MovementEditSerializer
        return MovementSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticated()]
        if self.action == "create":
            return [IsMotorista()]
        if self.action in ("update", "partial_update"):
            return [IsAdminOrGestor()]
        if self.action == "destroy":
            return [IsAdmin()]
        if self.action == "register_return":
            return [IsMotorista()]
        return [IsAuthenticated()]

    @extend_schema(
        tags=["Movements"],
        summary="Registrar retorno",
        description="Registra o retorno de um veiculo em transito. Atualiza km_atual do veiculo e muda status para Disponivel. Requer upload de foto (multipart/form-data).",
        request=MovementReturnSerializer,
        responses={
            200: OpenApiResponse(description="Retorno registrado com sucesso"),
            400: OpenApiResponse(
                description="Validacao falhou",
                examples=[
                    OpenApiExample("Km invalido", value={"return_km": "Km de retorno deve ser maior ou igual ao km de saida."}),
                ],
            ),
        },
    )
    @action(detail=True, methods=["patch"], url_path="return")
    def register_return(self, request, pk=None):
        movement = self.get_object()
        serializer = MovementReturnSerializer(
            data=request.data, context={"movement": movement}
        )
        serializer.is_valid(raise_exception=True)
        updated_movement = serializer.save()
        return Response(MovementSerializer(updated_movement).data)


@extend_schema_view(
    list=extend_schema(
        tags=["Fuelings"],
        summary="Listar abastecimentos",
        description="Retorna a lista paginada de abastecimentos. Motoristas veem apenas os proprios. Filtros: vehicle, driver, fuel_type, created_after, created_before.",
        responses={200: FuelingSerializer(many=True)},
    ),
    create=extend_schema(
        tags=["Fuelings"],
        summary="Registrar abastecimento",
        description="Registra um novo abastecimento. O motorista e identificado automaticamente pelo token.",
        responses={
            201: OpenApiResponse(description="Abastecimento registrado com sucesso"),
        },
    ),
    retrieve=extend_schema(
        tags=["Fuelings"],
        summary="Detalhe do abastecimento",
        description="Retorna os dados completos de um abastecimento.",
    ),
)
class FuelingViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Fueling.objects.select_related("driver", "vehicle").all()
    serializer_class = FuelingSerializer
    filterset_class = FuelingFilter

    def get_permissions(self):
        if self.action == "create":
            return [IsMotorista()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.role == Role.MOTORISTA:
            return self.queryset.filter(driver=user.driver)
        return self.queryset


@extend_schema_view(
    list=extend_schema(
        tags=["Maintenances"],
        summary="Listar manutencoes",
        description="Retorna a lista paginada de manutencoes. Filtros: vehicle, type, started_after, started_before.",
        responses={200: MaintenanceSerializer(many=True)},
    ),
    create=extend_schema(
        tags=["Maintenances"],
        summary="Registrar manutencao",
        description="Registra uma nova manutencao. Muda o status do veiculo para Em Manutencao. Apenas gestores.",
        responses={
            201: OpenApiResponse(description="Manutencao registrada com sucesso"),
        },
    ),
    retrieve=extend_schema(
        tags=["Maintenances"],
        summary="Detalhe da manutencao",
        description="Retorna os dados completos de uma manutencao.",
    ),
    partial_update=extend_schema(
        tags=["Maintenances"],
        summary="Editar/finalizar manutencao",
        description="Edita uma manutencao. Ao informar finished_at, o status do veiculo volta para Disponivel.",
    ),
)
class MaintenanceViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Maintenance.objects.select_related("vehicle", "registered_by").all()
    serializer_class = MaintenanceSerializer
    filterset_class = MaintenanceFilter
    permission_classes = [IsAdminOrGestor]
