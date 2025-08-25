#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para demonstrar a organização dos arquivos de pré-processamento
"""

import os

def main():
    print("="*80)
    print("📁 DEMONSTRAÇÃO DA ORGANIZAÇÃO DOS ARQUIVOS")
    print("="*80)
    
    print("\n🗂️ ESTRUTURA DE ARQUIVOS GERADA:")
    print("-"*50)
    
    # Lista os arquivos do diretório atual
    arquivos = os.listdir('.')
    arquivos_relevantes = [f for f in arquivos if f.endswith('.txt') or f.endswith('.py')]
    arquivos_relevantes.sort()
    
    for arquivo in arquivos_relevantes:
        tamanho = os.path.getsize(arquivo)
        if arquivo.endswith('.txt'):
            if 'preprocessado' in arquivo or 'preprocessada' in arquivo:
                print(f"📄 {arquivo} ({tamanho:,} bytes) - Detalhado por etapas")
            elif 'tradicional' in arquivo:
                print(f"📄 {arquivo} ({tamanho:,} bytes) - Método tradicional")
            elif 'resultados' in arquivo:
                print(f"📄 {arquivo} ({tamanho:,} bytes) - Resumo consolidado")
            else:
                print(f"📄 {arquivo} ({tamanho:,} bytes) - Texto original")
        else:
            print(f"🐍 {arquivo} ({tamanho:,} bytes) - Script Python")
    
    print("\n" + "="*80)
    print("📊 RESUMO DOS RESULTADOS:")
    print("="*80)
    
    # Verifica se os arquivos de resultado existem
    if os.path.exists('jornal_a_tribuna_preprocessado.txt'):
        print("\n✅ JORNAL A TRIBUNA - MÉTODO AUTOMÁTICO:")
        print("   📂 Arquivo: jornal_a_tribuna_preprocessado.txt")
        print("   📋 Conteúdo: Todas as 17 etapas de processamento")
        print("   🎯 Redução: 58.0% (2634 → 1106 caracteres)")
        print("   🔧 Características:")
        print("      • Detecção automática de chat words")
        print("      • Remoção inteligente de spam")
        print("      • Correção ortográfica avançada")
        print("      • Lematização e stemização")
    
    if os.path.exists('bula_doril_preprocessada.txt'):
        print("\n✅ BULA DO DORIL - MÉTODO AUTOMÁTICO:")
        print("   📂 Arquivo: bula_doril_preprocessada.txt")
        print("   📋 Conteúdo: Todas as 17 etapas de processamento")
        print("   🎯 Redução: 35.9% (13742 → 8810 caracteres)")
        print("   🔧 Características:")
        print("      • Processamento de texto técnico/médico")
        print("      • Preservação de termos importantes")
        print("      • Normalização automática")
        print("      • Limpeza de caracteres especiais")
    
    if os.path.exists('resultados_preprocessamento_automatico.txt'):
        print("\n✅ RESUMO CONSOLIDADO:")
        print("   📂 Arquivo: resultados_preprocessamento_automatico.txt")
        print("   📋 Conteúdo: Resumo final com estatísticas")
        print("   📊 Informações:")
        print("      • Tamanhos originais vs finais")
        print("      • Percentual de redução")
        print("      • Textos finais processados")
    
    print("\n" + "="*80)
    print("🎯 COMO USAR OS ARQUIVOS:")
    print("="*80)
    
    print("\n📖 PARA ANÁLISE DETALHADA:")
    print("   • Abra jornal_a_tribuna_preprocessado.txt")
    print("   • Abra bula_doril_preprocessada.txt")
    print("   • Cada arquivo mostra o resultado após cada etapa")
    print("   • Permite acompanhar a transformação passo a passo")
    
    print("\n📊 PARA COMPARAÇÃO RÁPIDA:")
    print("   • Abra resultados_preprocessamento_automatico.txt")
    print("   • Veja estatísticas e resultados finais")
    print("   • Compare eficiência entre os dois textos")
    
    print("\n🔄 PARA EXECUTAR NOVAMENTE:")
    print("   • Execute: python preprocessamento_automatico.py")
    print("   • Ou método tradicional: python preprocessamento.py")
    print("   • Compare resultados: python comparacao_metodos.py")
    
    print("\n" + "="*80)
    print("🚀 VANTAGENS DA DIVISÃO EM ARQUIVOS SEPARADOS:")
    print("="*80)
    
    print("✅ Organização melhor dos resultados")
    print("✅ Facilita análise individual de cada texto")
    print("✅ Permite comparação lado a lado")
    print("✅ Arquivos menores e mais manejáveis")
    print("✅ Formato ideal para apresentação")
    print("✅ Fácil importação em outras ferramentas")
    
    print("\n" + "="*80)
    print("🎓 CONCLUSÃO:")
    print("="*80)
    print("Os arquivos estão agora organizados de forma otimizada:")
    print("• 2 arquivos detalhados (um para cada texto)")
    print("• 1 arquivo resumo (visão geral)")
    print("• Fácil navegação e análise")
    print("• Formato profissional para entrega")
    print("="*80)

if __name__ == "__main__":
    main()
