import json
from decimal import Decimal

from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render, redirect
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import TradeConfiguration, ExecutedTrade, TradingSession


# ─────────────────────── Public Pages ───────────────────────

def landing_page(request):
    """Public landing page — portfolio showcase for recruiters."""
    if request.user.is_authenticated:
        return redirect('/dashboard/')
    return render(request, 'landing.html')


# ─────────────────────── Authentication ───────────────────────

def login_view(request):
    """Login page with demo mode auto-login."""
    if request.user.is_authenticated:
        return redirect('/dashboard/')

    error = None

    # Demo mode — auto-login as demo user
    if request.GET.get('demo') == 'true':
        demo_user, created = User.objects.get_or_create(
            username='demo',
            defaults={'email': 'demo@example.com'}
        )
        if created:
            demo_user.set_password('demo1234')
            demo_user.save()
            _seed_demo_data(demo_user)
        login(request, demo_user)
        return redirect('/dashboard/')

    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('/dashboard/')
        else:
            error = "Invalid username or password."

    return render(request, 'login.html', {'error': error})


def logout_view(request):
    logout(request)
    return redirect('/')


# ─────────────────────── Dashboard ───────────────────────

@login_required
def dashboard(request):
    """Main trading dashboard — requires authentication."""
    demo_mode = getattr(settings, 'DEMO_MODE', False)

    if request.method == 'POST':
        _handle_trade_submission(request)
        return redirect('/dashboard/?trade=submitted')

    # Fetch data — compute stats BEFORE slicing (Django forbids .filter() on sliced QS)
    configs = TradeConfiguration.objects.filter(user=request.user)[:20]
    all_trades_qs = ExecutedTrade.objects.filter(
        config__user=request.user
    ).select_related('config')

    # Calculate stats on un-sliced queryset
    total_trades = all_trades_qs.count()
    active_trades = all_trades_qs.filter(status__in=['PENDING', 'EXECUTED']).count()

    # Now slice for display
    executed_trades = all_trades_qs[:50]

    pnl_list = [t.pnl for t in executed_trades if t.pnl is not None]
    total_pnl = sum(pnl_list) if pnl_list else Decimal('0')
    pnl_display = f"+₹{total_pnl:,.0f}" if total_pnl >= 0 else f"-₹{abs(total_pnl):,.0f}"

    winning = [p for p in pnl_list if p > 0]
    win_rate = f"{len(winning) / len(pnl_list) * 100:.0f}%" if pnl_list else "—"

    # Session state
    session = TradingSession.objects.filter(user=request.user, is_active=True).first()
    session_active = session is not None and not session.kill_switch_engaged

    context = {
        'demo_mode': demo_mode,
        'configs': configs,
        'executed_trades': executed_trades,
        'total_trades': total_trades,
        'active_trades': active_trades,
        'total_pnl': pnl_display,
        'win_rate': win_rate,
        'session_active': session_active,
    }
    return render(request, 'index.html', context)


def _handle_trade_submission(request):
    """Process the trade configuration form submission."""
    config = TradeConfiguration.objects.create(
        user=request.user,
        call_token=request.POST.get('long_script', ''),
        call_trigger=request.POST.get('long_entry_trigger') or None,
        call_target=request.POST.get('long_target') or None,
        call_stoploss=request.POST.get('long_stoploss') or None,
        call_quantity=request.POST.get('long_quantity') or 1,
        put_token=request.POST.get('short_script', ''),
        put_trigger=request.POST.get('short_entry_trigger') or None,
        put_target=request.POST.get('short_target') or None,
        put_stoploss=request.POST.get('short_stoploss') or None,
        put_quantity=request.POST.get('short_quantity') or 1,
        allow_put_after_11=request.POST.get('allow_put_after_11') == 'on',
    )

    # Create corresponding executed trade records (pending)
    if config.call_token:
        ExecutedTrade.objects.create(
            config=config,
            side='CALL',
            token=config.call_token,
            entry_price=config.call_trigger or 0,
            quantity=config.call_quantity,
            status='PENDING',
        )
    if config.put_token:
        ExecutedTrade.objects.create(
            config=config,
            side='PUT',
            token=config.put_token,
            entry_price=config.put_trigger or 0,
            quantity=config.put_quantity,
            status='PENDING',
        )


# ─────────────────────── Controls ───────────────────────

@login_required
@require_POST
def kill_switch(request):
    """Engage the kill switch — halt all trading."""
    session = TradingSession.objects.filter(user=request.user, is_active=True).first()
    if session:
        session.kill_switch_engaged = True
        session.kill_switch_time = timezone.now()
        session.save()

    # Cancel all pending trades
    ExecutedTrade.objects.filter(
        config__user=request.user,
        status='PENDING'
    ).update(status='CANCELLED')

    return JsonResponse({
        'status': 'ok',
        'message': 'Kill switch engaged — all pending trades cancelled.'
    })


@login_required
@require_POST
def shutdown(request):
    """Toggle the algo server state."""
    session = TradingSession.objects.filter(user=request.user, is_active=True).first()
    if session:
        session.is_active = False
        session.save()
        message = 'Server stopped. All sessions terminated.'
    else:
        session = TradingSession.objects.create(user=request.user, is_active=True)
        message = 'Server started. New session initialized.'

    return JsonResponse({'status': 'ok', 'message': message})


# ─────────────────────── REST API ───────────────────────

@login_required
def api_trades(request):
    """JSON API endpoint — returns executed trades."""
    trades = ExecutedTrade.objects.filter(
        config__user=request.user
    ).values(
        'id', 'timestamp', 'side', 'token',
        'entry_price', 'exit_price', 'quantity', 'status', 'pnl'
    )[:100]

    data = []
    for t in trades:
        t['timestamp'] = t['timestamp'].isoformat()
        t['entry_price'] = float(t['entry_price'])
        t['exit_price'] = float(t['exit_price']) if t['exit_price'] else None
        t['pnl'] = float(t['pnl']) if t['pnl'] else None
        data.append(t)

    return JsonResponse({'trades': data})


@login_required
def api_configs(request):
    """JSON API endpoint — returns trade configurations."""
    configs = TradeConfiguration.objects.filter(
        user=request.user
    ).values(
        'id', 'timestamp', 'call_token', 'put_token',
        'call_trigger', 'put_trigger', 'call_quantity', 'put_quantity',
        'allow_put_after_11'
    )[:50]

    data = []
    for c in configs:
        c['timestamp'] = c['timestamp'].isoformat()
        for field in ['call_trigger', 'put_trigger']:
            c[field] = float(c[field]) if c[field] else None
        data.append(c)

    return JsonResponse({'configurations': data})


# ─────────────────────── Demo Data Seeder ───────────────────────

def _seed_demo_data(user):
    """Create sample trade data for the demo user."""
    session = TradingSession.objects.create(user=user, is_active=True)

    demo_configs = [
        {
            'call_token': 'BNF24MAY44000CE', 'put_token': 'BNF24MAY44000PE',
            'call_trigger': 285.50, 'put_trigger': 192.00,
            'call_target': 350, 'put_target': 250,
            'call_stoploss': 240, 'put_stoploss': 160,
            'call_quantity': 2, 'put_quantity': 3,
        },
        {
            'call_token': 'BNF24MAY44200CE', 'put_token': 'BNF24MAY44200PE',
            'call_trigger': 310.25, 'put_trigger': 165.75,
            'call_target': 380, 'put_target': 220,
            'call_stoploss': 265, 'put_stoploss': 130,
            'call_quantity': 1, 'put_quantity': 2,
        },
        {
            'call_token': 'BNF24MAY44500CE', 'put_token': 'BNF24MAY44500PE',
            'call_trigger': 245.00, 'put_trigger': 180.00,
            'call_target': 310, 'put_target': 240,
            'call_stoploss': 205, 'put_stoploss': 145,
            'call_quantity': 2, 'put_quantity': 2,
        },
    ]

    statuses = ['TARGET_HIT', 'EXECUTED', 'SL_HIT', 'EXECUTED', 'PENDING', 'TARGET_HIT']
    pnls = [4200, 1125, -2100, 890, None, 3350]

    trade_idx = 0
    for cfg_data in demo_configs:
        config = TradeConfiguration.objects.create(user=user, **cfg_data)

        for side in ['CALL', 'PUT']:
            token = cfg_data[f'{side.lower()}_token']
            price = cfg_data[f'{side.lower()}_trigger']
            qty = cfg_data[f'{side.lower()}_quantity']

            ExecutedTrade.objects.create(
                config=config,
                side=side,
                token=token,
                entry_price=price,
                quantity=qty,
                status=statuses[trade_idx % len(statuses)],
                pnl=pnls[trade_idx % len(pnls)],
            )
            trade_idx += 1
