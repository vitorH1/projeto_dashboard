# config/urls.py
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Adiciona as URLs de autenticação do Django (login, logout, etc.)
    # Elas ficarão disponíveis em endereços como /contas/login/
    path('contas/', include('django.contrib.auth.urls')),
    
    # URL da nossa app de dashboard
    path('dashboard/', include('dashboard.urls', namespace='dashboard')),
    
    # Redireciona a raiz para o dashboard
    path('', include('dashboard.urls', namespace='dashboard_root')),
]

# Servir arquivos estáticos durante o desenvolvimento
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
