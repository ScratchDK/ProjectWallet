from django.urls import path

from .apps import WalletConfig
from .views import WalletDetailView, WalletOperationView

app_name = WalletConfig.name

urlpatterns = [
    path(
        "v1/wallets/<uuid:wallet_uuid>/",
        WalletDetailView.as_view(),
        name="wallet-detail",
    ),
    path(
        "v1/wallets/<uuid:wallet_uuid>/operation/",
        WalletOperationView.as_view(),
        name="wallet-operation",
    ),
]
