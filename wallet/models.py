from uuid import uuid4

from django.core.validators import MinValueValidator
from django.db import models, transaction
from django.db.models import F


class Wallet(models.Model):
    uuid = models.UUIDField(
        primary_key=True, editable=False, unique=True, default=uuid4
    )
    balance = models.DecimalField(
        max_digits=20,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name="Баланс",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "wallets"

    def deposit(self, amount):
        with transaction.atomic():  # 1. Начало атомарной транзакции
            Wallet.objects.select_for_update().filter(pk=self.uuid).update(
                balance=F("balance") + amount
            )  # 2. Блокировка и обновление
            self.refresh_from_db()  # 3. Обновление состояния объекта

    def withdraw(self, amount):
        updated = Wallet.objects.filter(pk=self.uuid, balance__gte=amount).update(
            balance=F("balance") - amount
        )

        if not updated:
            raise ValueError("Недостаточно средств")

        self.refresh_from_db()


class Operation(models.Model):
    OPERATION_TYPES = (
        ("DEPOSIT", "Пополнение"),
        ("WITHDRAW", "Списание"),
    )

    wallet = models.ForeignKey(
        "wallet.Wallet",
        on_delete=models.PROTECT,
        related_name="operations",
        verbose_name="Кошелек",
    )
    operation_type = models.CharField(max_length=8, choices=OPERATION_TYPES)
    amount = models.DecimalField(
        max_digits=20, decimal_places=2, validators=[MinValueValidator(0)]
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "operations"
        ordering = ["-created_at"]
