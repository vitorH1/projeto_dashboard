# dashboard/urls.py
from django.urls import path
from . import views

app_name = 'dashboard'  # Define um namespace para as URLs desta app

urlpatterns = [
    # Quando alguém acessar a raiz da nossa app (ex: /dashboard/),
    # o Django vai chamar a função 'lista_protocolos' que criaremos no views.py
    path('', views.lista_protocolos, name='lista_protocolos'),
    path('atualizar-prazo/<int:protocolo_id>/', views.atualizar_prazo, name='atualizar_prazo'),
]