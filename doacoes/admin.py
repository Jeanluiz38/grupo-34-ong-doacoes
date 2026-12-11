from django.contrib import admin
from .models import Beneficiario, Doacao, Doador, Distribuicao


class DoacaoInline(admin.TabularInline):
    model = Doacao
    fields = ("doador_nome", "tipo", "quantidade", "data_recebimento", "distribuida")
    readonly_fields = fields
    extra = 0
    can_delete = False
    show_change_link = True

    def has_add_permission(self, request, obj=None):
        return False


class DistribuicaoInline(admin.TabularInline):
    model = Distribuicao
    extra = 0
    fields = ("doacao", "beneficiario", "data_distribuicao", "quantidade", "responsavel")
    readonly_fields = fields
    can_delete = False
    show_change_link = True

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Doador)
class DoadorAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "email", "telefone")
    list_filter = ("nome",)
    search_fields = ("nome", "email", "telefone")
    inlines = (DoacaoInline,)
    list_per_page = 20


@admin.register(Beneficiario)
class BeneficiarioAdmin(admin.ModelAdmin):
    list_display = ("id", "codigo", "nome", "telefone")
    list_filter = ("nome",)
    search_fields = ("codigo", "nome", "telefone")
    inlines = (DistribuicaoInline,)
    list_per_page = 20


@admin.register(Doacao)
class DoacaoAdmin(admin.ModelAdmin):
    list_display = (
        "id", "doador", "tipo", "quantidade", "data_recebimento", "distribuida",
    )
    list_filter = ("tipo", "distribuida", "data_recebimento")
    search_fields = ("doador__nome", "doador_nome", "descricao")
    readonly_fields = ("id", "distribuida")
    inlines = (DistribuicaoInline,)
    list_per_page = 20

    def save_model(self, request, obj, form, change):
        if change:
            # Preserva uma distribuição registrada em paralelo.
            obj.save(update_fields=form.changed_data)
        else:
            super().save_model(request, obj, form, change)


@admin.register(Distribuicao)
class DistribuicaoAdmin(admin.ModelAdmin):
    list_display = ("id", "doacao", "beneficiario", "data_distribuicao", "quantidade", "responsavel")
    list_filter = ("data_distribuicao", "beneficiario")
    search_fields = ("doacao__doador__nome", "beneficiario__nome", "beneficiario__codigo", "responsavel")
    list_per_page = 20
