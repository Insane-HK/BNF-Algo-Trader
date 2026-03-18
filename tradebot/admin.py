from django.contrib import admin
from .models import TradeConfiguration, ExecutedTrade, TradingSession


@admin.register(TradeConfiguration)
class TradeConfigurationAdmin(admin.ModelAdmin):
    list_display = ('pk', 'user', 'call_token', 'put_token', 'call_trigger', 'put_trigger', 'timestamp')
    list_filter = ('user', 'timestamp')
    search_fields = ('call_token', 'put_token')
    readonly_fields = ('timestamp',)


@admin.register(ExecutedTrade)
class ExecutedTradeAdmin(admin.ModelAdmin):
    list_display = ('pk', 'side', 'token', 'entry_price', 'exit_price', 'quantity', 'status', 'pnl', 'timestamp')
    list_filter = ('side', 'status', 'timestamp')
    search_fields = ('token',)
    readonly_fields = ('timestamp',)


@admin.register(TradingSession)
class TradingSessionAdmin(admin.ModelAdmin):
    list_display = ('pk', 'user', 'is_active', 'kill_switch_engaged', 'started_at')
    list_filter = ('is_active', 'kill_switch_engaged')
    readonly_fields = ('started_at',)
