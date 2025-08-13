# dashboard/views.py

from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator  # Importar o Paginator
from .models import Protocolo

@login_required
def lista_protocolos(request):
    """
    Esta view busca protocolos do banco de dados com base no tipo de usuário e nos filtros de pesquisa,
    e os envia para o template 'lista.html' para serem exibidos.
    """
    
    query_protocolo = request.GET.get('q_protocolo')
    query_funcionario = request.GET.get('q_funcionario')

    if request.user.is_superuser:
        protocolos_list = Protocolo.objects.all()
    else:
        protocolos_list = Protocolo.objects.filter(funcionario=request.user.username)
    
    if query_protocolo:
        protocolos_list = protocolos_list.filter(protocolo__icontains=query_protocolo)
    
    if query_funcionario:
        protocolos_list = protocolos_list.filter(funcionario__icontains=query_funcionario)
        
    protocolos_list = protocolos_list.order_by('-dt_protocolo', '-protocolo')
    
    # INÍCIO DA LÓGICA DE PAGINAÇÃO
    # 1. Cria um objeto Paginator, dizendo para mostrar 50 protocolos por página.
    paginator = Paginator(protocolos_list, 50)
    
    # 2. Pega o número da página do URL (ex: ?page=2).
    page_number = request.GET.get('page')
    
    # 3. Obtém o objeto da página correta.
    page_obj = paginator.get_page(page_number)
    # FIM DA LÓGICA DE PAGINAÇÃO
    
    context = {
        # Passa o objeto da página para o template, em vez da lista completa.
        'lista_de_protocolos': page_obj, 
        'q_protocolo': query_protocolo or '',
        'q_funcionario': query_funcionario or '',
    }
    
    return render(request, 'dashboard/lista.html', context)


@require_POST
@login_required
def atualizar_prazo(request, protocolo_id):
    """
    Esta view atualiza o campo 'prazo' de um protocolo específico.
    """
    protocolo = get_object_or_404(Protocolo, id=protocolo_id)
    
    novo_prazo = request.POST.get('prazo')
    
    if novo_prazo and novo_prazo.isdigit():
        protocolo.prazo = int(novo_prazo)
        protocolo.save()
        
    # Redireciona de volta para a página de onde o usuário veio
    return redirect(request.META.get('HTTP_REFERER', 'dashboard:lista_protocolos'))