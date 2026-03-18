from django.db import models
from django.contrib.auth.models import User


class TradeConfiguration(models.Model):
    """Stores trading parameters submitted via the dashboard."""
    SIDE_CHOICES = [
        ('CALL', 'Call (Long)'),
        ('PUT', 'Put (Short)'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='trade_configs')
    timestamp = models.DateTimeField(auto_now_add=True)

    # Call leg
    call_token = models.CharField(max_length=50, blank=True, help_text="e.g. BNF24MAY44000CE")
    call_trigger = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    call_target = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    call_stoploss = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    call_quantity = models.PositiveIntegerField(default=1, help_text="Quantity in lots")

    # Put leg
    put_token = models.CharField(max_length=50, blank=True, help_text="e.g. BNF24MAY44000PE")
    put_trigger = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    put_target = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    put_stoploss = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    put_quantity = models.PositiveIntegerField(default=1, help_text="Quantity in lots")

    # Options
    allow_put_after_11 = models.BooleanField(default=False)

    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Trade Configuration"
        verbose_name_plural = "Trade Configurations"

    def __str__(self):
        return f"Config #{self.pk} — {self.call_token}/{self.put_token} @ {self.timestamp:%Y-%m-%d %H:%M}"


class ExecutedTrade(models.Model):
    """Records of trades that were executed by the algo engine."""
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('EXECUTED', 'Executed'),
        ('CANCELLED', 'Cancelled'),
        ('FAILED', 'Failed'),
        ('TARGET_HIT', 'Target Hit'),
        ('SL_HIT', 'Stoploss Hit'),
    ]
    SIDE_CHOICES = [
        ('CALL', 'Call'),
        ('PUT', 'Put'),
    ]

    config = models.ForeignKey(
        TradeConfiguration, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='executed_trades'
    )
    timestamp = models.DateTimeField(auto_now_add=True)
    side = models.CharField(max_length=4, choices=SIDE_CHOICES)
    token = models.CharField(max_length=50)
    entry_price = models.DecimalField(max_digits=10, decimal_places=2)
    exit_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='PENDING')
    pnl = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Executed Trade"
        verbose_name_plural = "Executed Trades"

    def __str__(self):
        return f"{self.side} {self.token} — {self.status} @ {self.entry_price}"


class TradingSession(models.Model):
    """Tracks the state of the algo trading session."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sessions')
    started_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    kill_switch_engaged = models.BooleanField(default=False)
    kill_switch_time = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-started_at']
        verbose_name = "Trading Session"

    def __str__(self):
        status = "KILLED" if self.kill_switch_engaged else ("ACTIVE" if self.is_active else "STOPPED")
        return f"Session #{self.pk} — {status} — {self.started_at:%Y-%m-%d %H:%M}"
