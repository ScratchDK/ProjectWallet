from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from .models import Operation, Wallet


class WalletTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.wallet = Wallet.objects.create(balance=100)
        self.wallet_url = reverse("wallet:wallet-detail", args=[self.wallet.uuid])
        self.operation_url = reverse("wallet:wallet-operation", args=[self.wallet.uuid])

    def test_deposit_operation(self):
        initial_balance = self.wallet.balance
        self.wallet.deposit(50)
        self.wallet.refresh_from_db()
        self.assertEqual(self.wallet.balance, initial_balance + 50)

    def test_withdraw_operation(self):
        initial_balance = self.wallet.balance
        self.wallet.withdraw(50)
        self.wallet.refresh_from_db()
        self.assertEqual(self.wallet.balance, initial_balance - 50)

    def test_withdraw_insufficient_funds(self):
        with self.assertRaises(ValueError):
            self.wallet.withdraw(150)

    # API tests
    def test_get_wallet(self):
        response = self.client.get(self.wallet_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(float(response.data["balance"]), float(self.wallet.balance))

    def test_deposit_via_api(self):
        data = {"operation_type": "DEPOSIT", "amount": 50}
        response = self.client.post(self.operation_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(float(response.data["balance"]), 150)
        self.assertEqual(Operation.objects.count(), 1)

    def test_withdraw_via_api(self):
        data = {"operation_type": "WITHDRAW", "amount": 50}
        response = self.client.post(self.operation_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(float(response.data["balance"]), 50)
        self.assertEqual(Operation.objects.count(), 1)

    def test_withdraw_insufficient_funds_via_api(self):
        data = {"operation_type": "WITHDRAW", "amount": 150}
        response = self.client.post(self.operation_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Operation.objects.count(), 0)

    def test_invalid_operation_type(self):
        data = {"operation_type": "INVALID", "amount": 50}
        response = self.client.post(self.operation_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_negative_amount(self):
        data = {"operation_type": "DEPOSIT", "amount": -50}
        response = self.client.post(self.operation_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
