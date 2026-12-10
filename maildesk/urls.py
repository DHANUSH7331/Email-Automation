from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('sync/', views.sync_mail, name='sync_mail'),
    path('unsubscribe/<int:pk>/', views.unsubscribe, name='unsubscribe'),
    path('dismiss/<int:pk>/', views.dismiss_subscription, name='dismiss_subscription'),
    path('emails/<int:pk>/draft/', views.draft_reply, name='draft_reply'),
]
