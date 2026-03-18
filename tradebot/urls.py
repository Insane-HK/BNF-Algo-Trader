from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('', views.landing_page, name='landing'),

    # Auth
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Controls
    path('kill-switch/', views.kill_switch, name='kill_switch'),
    path('shutdown/', views.shutdown, name='shutdown'),

    # API
    path('api/trades/', views.api_trades, name='api_trades'),
    path('api/configs/', views.api_configs, name='api_configs'),
]
