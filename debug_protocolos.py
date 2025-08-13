#!/usr/bin/env python
"""
Debug script para verificar dados dos protocolos
"""
import os
import sys
import django

# Configurar Django
sys.path.append('c:/Users/usuario.CARTORIO/Desktop/projeto_dashboard')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from dashboard.models import Protocolo

def debug_protocolos():
    print("=== DEBUG PROTOCOLOS ===")
    protocolos = Protocolo.objects.all()[:5]
    print(f"Total de protocolos no banco: {Protocolo.objects.count()}")
    print(f"Primeiros 5 protocolos:")
    
    for i, p in enumerate(protocolos, 1):
        print(f"{i}. ID: {p.id}")
        print(f"   Protocolo: '{p.protocolo}' (length: {len(p.protocolo)})")
        print(f"   Funcionário: '{p.funcionario}'")
        print(f"   Data: {p.dt_protocolo}")
        print(f"   Repr: {repr(p.protocolo)}")
        print("-" * 50)

if __name__ == "__main__":
    debug_protocolos()
