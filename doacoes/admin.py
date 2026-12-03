from django.contrib import admin
from .models import Doacao


@admin.register(Doacao)
class DoacaoAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "doador_nome",
        "tipo",
        "quantidade",
        "data_recebimento",
        "distribuida",
    )
    list_filter = ("tipo", "distribuida", "data_recebimento")
    search_fields = ("doador_nome", "descricao")
    readonly_fields = ("id", "distribuida")
    list_per_page = 20

    def save_model(self, request, obj, form, change):
        if change:
            # Uma edição no painel preserva uma distribuição registrada em paralelo.
            obj.save(update_fields=form.changed_data)
        else:
            super().save_model(request, obj, form, change)
