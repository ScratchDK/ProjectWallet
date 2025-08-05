from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Operation, Wallet
from .serializers import OperationSerializer, WalletSerializer


class WalletDetailView(APIView):
    def get(self, request, wallet_uuid):
        wallet = get_object_or_404(Wallet, pk=wallet_uuid)
        serializer = WalletSerializer(wallet)
        return Response(serializer.data)


class WalletOperationView(APIView):
    def post(self, request, wallet_uuid):
        wallet = get_object_or_404(Wallet, pk=wallet_uuid)
        serializer = OperationSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        operation_type = data["operation_type"]
        amount = data["amount"]

        try:
            if operation_type == "DEPOSIT":
                wallet.deposit(amount)
            elif operation_type == "WITHDRAW":
                wallet.withdraw(amount)

            Operation.objects.create(
                wallet=wallet, operation_type=operation_type, amount=amount
            )

            return Response(WalletSerializer(wallet).data)

        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
