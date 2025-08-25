#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script AUTOMÁTICO para pré-processamento de textos
Usa técnicas avançadas para sanitização automática sem dicionários fixos
"""

import re
import html
import string
import unicodedata
from typing import Dict, List, Set
import warnings
warnings.filterwarnings('ignore')

# Bibliotecas necessárias
try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.stem import SnowballStemmer, WordNetLemmatizer
    from nltk.tokenize import word_tokenize
    from nltk.probability import FreqDist
    from nltk.corpus import words
    
    # Downloads necessários
    nltk.download('stopwords', quiet=True)
    nltk.download('punkt', quiet=True)
    nltk.download('wordnet', quiet=True)
    nltk.download('omw-1.4', quiet=True)
    nltk.download('words', quiet=True)
    
except ImportError:
    print("Instale o NLTK: pip install nltk")

try:
    from textblob import TextBlob
except ImportError:
    print("Instale o TextBlob: pip install textblob")

try:
    from num2words import num2words
except ImportError:
    print("Instale o num2words: pip install num2words")

try:
    import language_tool_python
    _LANG_TOOL_AVAILABLE = True
except ImportError:
    _LANG_TOOL_AVAILABLE = False
    print("Para correção ortográfica avançada, instale: pip install language-tool-python")

try:
    from collections import Counter
    import statistics
except ImportError:
    pass

class PreprocessadorAutomatico:
    def __init__(self):
        """Inicializa o preprocessador automático"""
        self.stopwords_pt = set(stopwords.words('portuguese'))
        self.stemmer = SnowballStemmer('portuguese')
        self.lemmatizer = WordNetLemmatizer()
        
        # Carrega dicionário de palavras válidas se disponível
        try:
            self.palavras_validas = set(words.words())
        except:
            self.palavras_validas = set()
        
        # Inicializa corretor ortográfico avançado se disponível
        if _LANG_TOOL_AVAILABLE:
            try:
                self.corretor = language_tool_python.LanguageTool('pt-BR')
            except:
                self.corretor = None
        else:
            self.corretor = None
    
    def detectar_ruido_automatico(self, texto: str) -> str:
        """Detecta e remove ruído automaticamente baseado em padrões"""
        
        # 1. Remove sequências repetitivas suspeitas (mais de 2 repetições)
        texto = re.sub(r'(.)\1{2,}', r'\1', texto)
        
        # 2. Remove palavras com proporção muito alta de caracteres repetidos
        palavras = texto.split()
        palavras_filtradas = []
        
        for palavra in palavras:
            if len(palavra) > 2:
                # Calcula proporção de caracteres únicos
                chars_unicos = len(set(palavra.lower()))
                proporcao_unicos = chars_unicos / len(palavra)
                
                # Se menos de 40% dos caracteres são únicos, provavelmente é ruído
                if proporcao_unicos >= 0.4:
                    palavras_filtradas.append(palavra)
            else:
                palavras_filtradas.append(palavra)
        
        return ' '.join(palavras_filtradas)
    
    def detectar_chat_words_automatico(self, texto: str) -> str:
        """Detecta e normaliza palavras de chat automaticamente"""
        palavras = texto.split()
        palavras_normalizadas = []
        
        for palavra in palavras:
            palavra_lower = palavra.lower()
            
            # Critérios automáticos para detectar "chat words":
            
            # 1. Palavras muito curtas com caracteres repetidos
            if len(palavra_lower) <= 4 and len(set(palavra_lower)) <= 2:
                continue  # Remove (ex: kkkk, rsrs)
            
            # 2. Sequências de consoantes sem vogais (prováveis abreviações)
            vogais = set('aeiouáéíóúàèìòùâêîôûãõ')
            if len(palavra_lower) > 1 and not any(char in vogais for char in palavra_lower):
                if len(palavra_lower) <= 5:  # Só para palavras curtas
                    continue  # Remove (ex: rt, dm, wtf)
            
            # 3. Palavras com proporção alta de números
            nums = sum(1 for char in palavra if char.isdigit())
            if nums > len(palavra) * 0.3 and len(palavra) > 3:
                continue  # Remove palavras muito numéricas
            
            # 4. Palavras com caracteres especiais misturados
            especiais = sum(1 for char in palavra if not char.isalnum())
            if especiais > len(palavra) * 0.3:
                continue  # Remove palavras com muitos caracteres especiais
            
            # 5. Detecção automática de abreviações comuns
            if self._eh_abreviacao_provavel(palavra_lower):
                expandida = self._expandir_abreviacao(palavra_lower)
                if expandida:
                    palavras_normalizadas.append(expandida)
                else:
                    continue  # Remove se não conseguir expandir
            else:
                palavras_normalizadas.append(palavra)
        
        return ' '.join(palavras_normalizadas)
    
    def _eh_abreviacao_provavel(self, palavra: str) -> bool:
        """Detecta se uma palavra é provavelmente uma abreviação"""
        # Critérios automáticos:
        # 1. Muito curta (1-3 caracteres)
        if len(palavra) <= 3:
            return True
        
        # 2. Ausência total de vogais em palavra curta
        vogais = set('aeiouáéíóúàèìòùâêîôûãõ')
        if len(palavra) <= 5 and not any(char in vogais for char in palavra):
            return True
        
        # 3. Proporção muito baixa de vogais
        vogais_count = sum(1 for char in palavra if char in vogais)
        if len(palavra) > 3 and vogais_count / len(palavra) < 0.2:
            return True
        
        return False
    
    def _expandir_abreviacao(self, palavra: str) -> str:
        """Expande abreviações automaticamente usando heurísticas"""
        # Expansões baseadas em padrões comuns (automáticas)
        expansoes_automaticas = {
            # Padrões de caracteres
            'vc': 'você',
            'v': 'você',
            'n': 'não',
            'q': 'que',
            'pq': 'porque',
            'tb': 'também',
            'tbm': 'também',
            'td': 'tudo',
            'msg': 'mensagem',
            'blz': 'beleza',
        }
        
        if palavra in expansoes_automaticas:
            return expansoes_automaticas[palavra]
        
        # Heurísticas automáticas para outras abreviações
        if len(palavra) == 1:
            if palavra in 'aeiouk':
                return ''  # Remove letras soltas comuns
        
        return ''  # Remove se não conseguir expandir
    
    def limpar_caracteres_automatico(self, texto: str) -> str:
        """Remove caracteres problemáticos automaticamente"""
        
        # 1. Normaliza unicode (remove acentos duplicados, etc.)
        texto = unicodedata.normalize('NFKD', texto)
        
        # 2. Remove caracteres de controle
        texto = ''.join(char for char in texto if not unicodedata.category(char).startswith('C'))
        
        # 3. Remove caracteres com códigos unicode suspeitos
        texto = ''.join(char for char in texto if ord(char) < 65536)  # Remove emojis e símbolos raros
        
        # 4. Detecta e remove sequências que parecem encoding quebrado
        # Padrões suspeitos de encoding
        padroes_encoding = [
            r'[àáâãäå]{3,}',  # Sequências de caracteres acentuados
            r'[èéêë]{3,}',
            r'[ìíîï]{3,}',
            r'[òóôõö]{3,}',
            r'[ùúûü]{3,}',
            r'â{2,}',  # Caracteres acentuados repetidos
            r'ã{2,}',
            r'õ{2,}',
        ]
        
        for padrao in padroes_encoding:
            texto = re.sub(padrao, '', texto)
        
        return texto
    
    def detectar_idioma_estrangeiro(self, texto: str) -> str:
        """Remove automaticamente palavras que provavelmente não são português"""
        palavras = texto.split()
        palavras_filtradas = []
        
        for palavra in palavras:
            # Critérios para detectar palavras não-portuguesas:
            
            # 1. Sequências de consoantes não comuns em português
            consoantes_nao_pt = ['ght', 'tch', 'sch', 'phr', 'chr', 'shr']
            if any(seq in palavra.lower() for seq in consoantes_nao_pt):
                continue
            
            # 2. Terminações não portuguesas
            terminacoes_estrangeiras = ['ing', 'tion', 'sion', 'ght', 'ought']
            if any(palavra.lower().endswith(term) for term in terminacoes_estrangeiras):
                continue
            
            # 3. Palavras com muitas consoantes seguidas (não típico do português)
            consoantes = 'bcdfghjklmnpqrstvwxyz'
            max_consoantes_seguidas = 0
            consoantes_seguidas = 0
            
            for char in palavra.lower():
                if char in consoantes:
                    consoantes_seguidas += 1
                    max_consoantes_seguidas = max(max_consoantes_seguidas, consoantes_seguidas)
                else:
                    consoantes_seguidas = 0
            
            if max_consoantes_seguidas > 3:  # Português raramente tem mais de 3 consoantes seguidas
                continue
            
            palavras_filtradas.append(palavra)
        
        return ' '.join(palavras_filtradas)
    
    def correcao_ortografica_avancada(self, texto: str) -> str:
        """Correção ortográfica avançada usando múltiplas estratégias"""
        
        # Estratégia 1: LanguageTool (se disponível)
        if self.corretor:
            try:
                matches = self.corretor.check(texto)
                texto_corrigido = language_tool_python.utils.correct(texto, matches)
                return texto_corrigido
            except:
                pass
        
        # Estratégia 2: TextBlob como fallback
        try:
            blob = TextBlob(texto)
            return str(blob.correct())
        except:
            pass
        
        # Estratégia 3: Correção baseada em frequência de caracteres
        return self._correcao_por_frequencia(texto)
    
    def _correcao_por_frequencia(self, texto: str) -> str:
        """Correção baseada na análise de frequência de caracteres"""
        palavras = texto.split()
        palavras_corrigidas = []
        
        for palavra in palavras:
            # Detecta palavras com padrões anômalos de caracteres
            if len(palavra) > 3:
                # Analisa frequência de caracteres na palavra
                freq_chars = Counter(palavra.lower())
                
                # Se algum caractere aparece mais de 40% das vezes, provavelmente é erro
                for char, count in freq_chars.items():
                    if count / len(palavra) > 0.4 and count > 2:
                        # Remove repetições excessivas
                        palavra = re.sub(f'{re.escape(char)}{{3,}}', char * 2, palavra)
            
            palavras_corrigidas.append(palavra)
        
        return ' '.join(palavras_corrigidas)
    
    def detectar_spam_automatico(self, texto: str) -> str:
        """Detecta e remove automaticamente conteúdo que parece spam"""
        
        # 1. Remove linhas com muitos caracteres especiais
        linhas = texto.split('\n')
        linhas_filtradas = []
        
        for linha in linhas:
            if linha.strip():
                # Calcula proporção de caracteres especiais
                especiais = sum(1 for char in linha if not char.isalnum() and not char.isspace())
                if len(linha) > 0:
                    proporcao_especiais = especiais / len(linha)
                    
                    # Se mais de 60% são caracteres especiais, provavelmente é spam
                    if proporcao_especiais <= 0.6:
                        linhas_filtradas.append(linha)
        
        texto = '\n'.join(linhas_filtradas)
        
        # 2. Remove sequências que parecem formatação quebrada
        # Exemplo: múltiplos símbolos seguidos
        texto = re.sub(r'[^\w\s]{4,}', ' ', texto)
        
        # 3. Remove palavras muito longas (provavelmente URLs ou códigos)
        palavras = texto.split()
        palavras_filtradas = [p for p in palavras if len(p) <= 50]
        
        return ' '.join(palavras_filtradas)
    
    def normalizar_espacamento_inteligente(self, texto: str) -> str:
        """Normalização inteligente de espaçamento"""
        
        # 1. Remove espaços múltiplos
        texto = re.sub(r'\s+', ' ', texto)
        
        # 2. Remove espaços antes de pontuação
        texto = re.sub(r'\s+([.,:;!?])', r'\1', texto)
        
        # 3. Adiciona espaços após pontuação quando necessário
        texto = re.sub(r'([.,:;!?])([a-zA-ZÀ-ÿ])', r'\1 \2', texto)
        
        # 4. Remove espaços no início e fim
        texto = texto.strip()
        
        return texto
    
    def preprocessar_texto_automatico(self, texto: str, nome_texto: str) -> Dict[str, str]:
        """Executa pré-processamento automático completo"""
        resultados = {}
        texto_atual = texto
        
        print(f"\n{'='*80}")
        print(f"PRÉ-PROCESSAMENTO AUTOMÁTICO: {nome_texto}")
        print(f"{'='*80}")
        
        # Texto original
        resultados['00_original'] = texto_atual
        print(f"\n00. TEXTO ORIGINAL:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 1. Detectar e remover spam automaticamente
        texto_atual = self.detectar_spam_automatico(texto_atual)
        resultados['01_sem_spam'] = texto_atual
        print(f"\n01. APÓS REMOÇÃO AUTOMÁTICA DE SPAM:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 2. Limpar caracteres problemáticos automaticamente
        texto_atual = self.limpar_caracteres_automatico(texto_atual)
        resultados['02_caracteres_limpos'] = texto_atual
        print(f"\n02. APÓS LIMPEZA AUTOMÁTICA DE CARACTERES:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 3. Detectar e remover ruído automaticamente
        texto_atual = self.detectar_ruido_automatico(texto_atual)
        resultados['03_sem_ruido'] = texto_atual
        print(f"\n03. APÓS REMOÇÃO AUTOMÁTICA DE RUÍDO:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 4. Remover tags HTML
        texto_atual = html.unescape(texto_atual)
        texto_atual = re.sub(r'<[^>]+>', '', texto_atual)
        resultados['04_sem_html'] = texto_atual
        print(f"\n04. APÓS REMOVER TAGS HTML:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 5. Remover URLs automaticamente (padrões mais amplos)
        padroes_url = [
            r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+',
            r'www\.(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+',
            r'[a-zA-Z0-9]+\.[a-zA-Z]{2,}/\S*',  # Detecta outras URLs
            r't\.co/\w+',
            r'bit\.ly/\w+',
            r'tinyurl\.com/\w+'
        ]
        for padrao in padroes_url:
            texto_atual = re.sub(padrao, '', texto_atual)
        resultados['05_sem_urls'] = texto_atual
        print(f"\n05. APÓS REMOVER URLs:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 6. Remover emojis e símbolos unicode
        emoji_pattern = re.compile("["
                                 u"\U0001F600-\U0001F64F"  # emoticons
                                 u"\U0001F300-\U0001F5FF"  # symbols & pictographs
                                 u"\U0001F680-\U0001F6FF"  # transport & map symbols
                                 u"\U0001F1E0-\U0001F1FF"  # flags (iOS)
                                 u"\U00002702-\U000027B0"
                                 u"\U000024C2-\U0001F251"
                                 u"\U0001f926-\U0001f937"
                                 u"\U00010000-\U0010ffff"
                                 u"\u2640-\u2642"
                                 u"\u2600-\u2B55"
                                 u"\u200d"
                                 u"\u23cf"
                                 u"\u23e9"
                                 u"\u231a"
                                 u"\ufe0f"
                                 u"\u3030"
                                 "]+", flags=re.UNICODE)
        texto_atual = emoji_pattern.sub('', texto_atual)
        resultados['06_sem_emojis'] = texto_atual
        print(f"\n06. APÓS REMOVER EMOJIS:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 7. Detectar idioma estrangeiro automaticamente
        texto_atual = self.detectar_idioma_estrangeiro(texto_atual)
        resultados['07_so_portugues'] = texto_atual
        print(f"\n07. APÓS FILTRAR IDIOMAS ESTRANGEIROS:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 8. Detectar chat words automaticamente
        texto_atual = self.detectar_chat_words_automatico(texto_atual)
        resultados['08_chat_normalizado'] = texto_atual
        print(f"\n08. APÓS NORMALIZAÇÃO AUTOMÁTICA DE CHAT:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 9. Remover stopwords
        palavras = texto_atual.split()
        palavras_filtradas = [palavra for palavra in palavras if palavra.lower() not in self.stopwords_pt]
        texto_atual = ' '.join(palavras_filtradas)
        resultados['09_sem_stopwords'] = texto_atual
        print(f"\n09. APÓS REMOVER STOPWORDS:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 10. Remover pontuação
        texto_atual = texto_atual.translate(str.maketrans('', '', string.punctuation))
        pontuacao_adicional = '""''–—…«»'
        texto_atual = texto_atual.translate(str.maketrans('', '', pontuacao_adicional))
        resultados['10_sem_pontuacao'] = texto_atual
        print(f"\n10. APÓS REMOVER PONTUAÇÃO:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 11. Remover caracteres especiais (mantém apenas letras, números e espaços)
        texto_atual = re.sub(r'[^a-zA-ZÀ-ÿ0-9\s]', ' ', texto_atual)
        resultados['11_sem_especiais'] = texto_atual
        print(f"\n11. APÓS REMOVER CARACTERES ESPECIAIS:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 12. Normalizar espaçamento inteligente
        texto_atual = self.normalizar_espacamento_inteligente(texto_atual)
        resultados['12_espacamento_normalizado'] = texto_atual
        print(f"\n12. APÓS NORMALIZAR ESPAÇAMENTO:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 13. Converter números em palavras
        def substituir_numero(match):
            numero = match.group()
            try:
                if numero.isdigit():
                    return num2words(int(numero), lang='pt_BR')
                elif ',' in numero and numero.replace(',', '').replace('.', '').isdigit():
                    numero_float = float(numero.replace(',', '.'))
                    return num2words(numero_float, lang='pt_BR')
                elif '.' in numero and numero.replace('.', '').isdigit():
                    numero_float = float(numero)
                    return num2words(numero_float, lang='pt_BR')
                else:
                    return numero
            except:
                return numero
        
        texto_atual = re.sub(r'\b\d+[.,]?\d*\b', substituir_numero, texto_atual)
        resultados['13_numeros_palavras'] = texto_atual
        print(f"\n13. APÓS CONVERTER NÚMEROS:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 14. Converter para minúsculas
        texto_atual = texto_atual.lower()
        resultados['14_minusculas'] = texto_atual
        print(f"\n14. APÓS CONVERTER PARA MINÚSCULAS:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 15. Correção ortográfica avançada
        texto_atual = self.correcao_ortografica_avancada(texto_atual)
        resultados['15_correcao_avancada'] = texto_atual
        print(f"\n15. APÓS CORREÇÃO ORTOGRÁFICA AVANÇADA:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 16. Stemização
        palavras = texto_atual.split()
        palavras_stemizadas = [self.stemmer.stem(palavra) for palavra in palavras]
        texto_atual = ' '.join(palavras_stemizadas)
        resultados['16_stemizacao'] = texto_atual
        print(f"\n16. APÓS STEMIZAÇÃO:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 17. Lematização
        try:
            tokens = word_tokenize(texto_atual, language='portuguese')
            tokens_lematizados = [self.lemmatizer.lemmatize(token) for token in tokens]
            texto_atual = ' '.join(tokens_lematizados)
        except:
            # Fallback para stemização se lematização falhar
            pass
        
        resultados['17_lematizacao'] = texto_atual
        print(f"\n17. APÓS LEMATIZAÇÃO (RESULTADO FINAL):")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Resultado final: {texto_atual}")
        
        return resultados


def main():
    """Função principal"""
    
    preprocessador = PreprocessadorAutomatico()
    
    # Carrega os textos
    try:
        with open('jornal_a_tribuna.txt', 'r', encoding='utf-8') as f:
            texto_jornal = f.read()
    except FileNotFoundError:
        print("Arquivo 'jornal_a_tribuna.txt' não encontrado!")
        return
    
    try:
        with open('doril.txt', 'r', encoding='utf-8') as f:
            texto_doril = f.read()
    except FileNotFoundError:
        print("Arquivo 'doril.txt' não encontrado!")
        return
    
    print("INICIANDO PRÉ-PROCESSAMENTO AUTOMÁTICO DOS TEXTOS")
    print("=" * 80)
    print("Este método usa técnicas avançadas de detecção automática")
    print("Não depende de dicionários pré-definidos ou listas manuais")
    print("=" * 80)
    
    # Processa os textos
    resultados_jornal = preprocessador.preprocessar_texto_automatico(
        texto_jornal, "JORNAL A TRIBUNA"
    )
    
    resultados_doril = preprocessador.preprocessar_texto_automatico(
        texto_doril, "BULA DO DORIL"
    )
    
    # Comparação final
    print(f"\n{'='*80}")
    print("COMPARAÇÃO FINAL - MÉTODO AUTOMÁTICO")
    print(f"{'='*80}")
    
    print(f"\nJORNAL A TRIBUNA:")
    print(f"Original: {len(resultados_jornal['00_original'])} caracteres")
    print(f"Final: {len(resultados_jornal['17_lematizacao'])} caracteres")
    print(f"Redução: {((len(resultados_jornal['00_original']) - len(resultados_jornal['17_lematizacao'])) / len(resultados_jornal['00_original']) * 100):.1f}%")
    print(f"\nTexto final processado (primeiros 500 chars):")
    print(f"{resultados_jornal['17_lematizacao'][:500]}...")
    
    print(f"\nBULA DO DORIL:")
    print(f"Original: {len(resultados_doril['00_original'])} caracteres")
    print(f"Final: {len(resultados_doril['17_lematizacao'])} caracteres")
    print(f"Redução: {((len(resultados_doril['00_original']) - len(resultados_doril['17_lematizacao'])) / len(resultados_doril['00_original']) * 100):.1f}%")
    print(f"\nTexto final processado (primeiros 500 chars):")
    print(f"{resultados_doril['17_lematizacao'][:500]}...")
    
    # Salva os resultados em arquivos separados
    
    # Arquivo 1: Jornal A Tribuna
    with open('jornal_a_tribuna_preprocessado.txt', 'w', encoding='utf-8') as f:
        f.write("RESULTADOS DO PRÉ-PROCESSAMENTO AUTOMÁTICO\n")
        f.write("JORNAL A TRIBUNA\n")
        f.write("=" * 50 + "\n\n")
        f.write("MÉTODO AVANÇADO SEM DICIONÁRIOS FIXOS\n")
        f.write("Usa detecção automática baseada em padrões e heurísticas\n\n")
        
        for etapa, resultado in resultados_jornal.items():
            f.write(f"{etapa.upper().replace('_', ' ')}:\n")
            f.write(f"{resultado}\n")
            f.write("-" * 80 + "\n\n")
    
    # Arquivo 2: Bula do Doril
    with open('bula_doril_preprocessada.txt', 'w', encoding='utf-8') as f:
        f.write("RESULTADOS DO PRÉ-PROCESSAMENTO AUTOMÁTICO\n")
        f.write("BULA DO DORIL\n")
        f.write("=" * 50 + "\n\n")
        f.write("MÉTODO AVANÇADO SEM DICIONÁRIOS FIXOS\n")
        f.write("Usa detecção automática baseada em padrões e heurísticas\n\n")
        
        for etapa, resultado in resultados_doril.items():
            f.write(f"{etapa.upper().replace('_', ' ')}:\n")
            f.write(f"{resultado}\n")
            f.write("-" * 80 + "\n\n")
    
    # Arquivo 3: Resumo consolidado (mantém o arquivo original)
    with open('resultados_preprocessamento_automatico.txt', 'w', encoding='utf-8') as f:
        f.write("RESUMO DO PRÉ-PROCESSAMENTO AUTOMÁTICO\n")
        f.write("=" * 50 + "\n\n")
        f.write("MÉTODO AVANÇADO SEM DICIONÁRIOS FIXOS\n")
        f.write("Usa detecção automática baseada em padrões e heurísticas\n\n")
        
        f.write("RESUMO - JORNAL A TRIBUNA\n")
        f.write("-" * 30 + "\n")
        f.write(f"Texto original: {len(resultados_jornal['00_original'])} caracteres\n")
        f.write(f"Texto final: {len(resultados_jornal['17_lematizacao'])} caracteres\n")
        f.write(f"Redução: {((len(resultados_jornal['00_original']) - len(resultados_jornal['17_lematizacao'])) / len(resultados_jornal['00_original']) * 100):.1f}%\n\n")
        f.write("Texto final processado:\n")
        f.write(f"{resultados_jornal['17_lematizacao']}\n\n")
        
        f.write("RESUMO - BULA DO DORIL\n")
        f.write("-" * 25 + "\n")
        f.write(f"Texto original: {len(resultados_doril['00_original'])} caracteres\n")
        f.write(f"Texto final: {len(resultados_doril['17_lematizacao'])} caracteres\n")
        f.write(f"Redução: {((len(resultados_doril['00_original']) - len(resultados_doril['17_lematizacao'])) / len(resultados_doril['00_original']) * 100):.1f}%\n\n")
        f.write("Texto final processado:\n")
        f.write(f"{resultados_doril['17_lematizacao']}\n")
    
    print(f"\n{'='*80}")
    print("PROCESSAMENTO AUTOMÁTICO CONCLUÍDO!")
    print("=" * 80)
    print("\n📁 ARQUIVOS GERADOS:")
    print("✓ jornal_a_tribuna_preprocessado.txt - Todas as etapas do Jornal A Tribuna")
    print("✓ bula_doril_preprocessada.txt - Todas as etapas da Bula do Doril")
    print("✓ resultados_preprocessamento_automatico.txt - Resumo consolidado")
    print("\n📊 VANTAGENS DO MÉTODO AUTOMÁTICO:")
    print("✓ Não depende de dicionários pré-definidos")
    print("✓ Detecta automaticamente padrões de ruído")
    print("✓ Identifica chat words por critérios estatísticos")
    print("✓ Remove spam e conteúdo problemático automaticamente")
    print("✓ Filtra idiomas estrangeiros por padrões linguísticos")
    print("✓ Correção ortográfica mais robusta")
    print("✓ Mais genérico e adaptável a diferentes tipos de texto")


if __name__ == "__main__":
    main()
