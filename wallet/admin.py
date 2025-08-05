from django.contrib import admin

from wallet.models import Operation, Wallet


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ("uuid", "balance", "created_at", "updated_at")
    list_filter = ("created_at",)
    search_fields = ("uuid",)
    readonly_fields = ("created_at", "updated_at")  # Запрет редактирования дат
    ordering = ("-created_at",)
