from rest_framework import serializers

from .models import Operation, Wallet


class WalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = Wallet
        fields = ["uuid", "balance", "created_at", "updated_at"]
        read_only_fields = ["balance", "created_at", "updated_at"]


class OperationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Operation
        fields = ["operation_type", "amount"]
