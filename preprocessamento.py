#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para pré-processamento de textos
Realiza 13 etapas de transformação em sequência
"""

import re
import html
import string
import unicodedata
from typing import Dict, List
import warnings
warnings.filterwarnings('ignore')

# Bibliotecas necessárias (instalar com pip install)
try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.stem import SnowballStemmer, WordNetLemmatizer
    from nltk.tokenize import word_tokenize
    
    # Downloads necessários do NLTK
    nltk.download('stopwords', quiet=True)
    nltk.download('punkt', quiet=True)
    nltk.download('wordnet', quiet=True)
    nltk.download('omw-1.4', quiet=True)
    
except ImportError:
    print("Instale as dependências com: pip install nltk")

try:
    from textblob import TextBlob
except ImportError:
    print("Instale o TextBlob com: pip install textblob")

try:
    from num2words import num2words
except ImportError:
    print("Instale o num2words com: pip install num2words")

class PreprocessadorTexto:
    def __init__(self):
        """Inicializa o preprocessador com as configurações necessárias"""
        # Configurações para português
        self.stopwords_pt = set(stopwords.words('portuguese'))
        self.stemmer = SnowballStemmer('portuguese')
        self.lemmatizer = WordNetLemmatizer()
        
        # Dicionário de palavras de chat para formas normais
        self.chat_words = {
            'vc': 'você',
            'tb': 'também',
            'tmb': 'também',
            'n': 'não',
            'nao': 'não',
            'pq': 'porque',
            'blz': 'beleza',
            'msg': 'mensagem',
            'td': 'tudo',
            'kk': '',  # removemos risos
            'kkk': '',
            'kkkk': '',
            'rs': '',
            'rsrs': '',
            'haha': '',
            'hehe': '',
            'rt': '',  # retweet
            'dm': 'mensagem direta',
            'tbt': 'throwback thursday',
            'tldr': 'muito longo não li',
            'omg': 'oh meu deus',
            'wtf': '',
            'lol': '',
            'rofl': '',
            'bff': 'melhor amigo para sempre',
            'ttyl': 'falo com você depois',
            'brb': 'já volto',
            'afk': 'longe do teclado',
            'gl': 'boa sorte',
            'gj': 'bom trabalho',
            'np': 'de nada',
            'ty': 'obrigado',
            'thx': 'obrigado',
            'pls': 'por favor',
            'plz': 'por favor',
            'btw': 'a propósito',
            'fyi': 'para sua informação',
            'asap': 'o mais rápido possível',
            'idk': 'eu não sei',
            'imo': 'na minha opinião',
            'imho': 'na minha humilde opinião',
            'tbh': 'para ser honesto',
            'irl': 'na vida real',
            'gg': 'bom jogo',
            'ez': 'fácil',
            'noob': 'iniciante',
            'pro': 'profissional',
            'op': 'overpowered',
            'buff': 'melhorar',
            'nerf': 'enfraquecer',
            'lag': 'atraso',
            'spam': 'mensagem indesejada',
            'troll': 'provocador',
            'meme': 'meme',
            'viral': 'viral',
            'hashtag': 'hashtag',
            'selfie': 'autorretrato',
            'fake': 'falso',
            'hater': 'odiador',
            'crush': 'paixão',
            'ship': 'casal favorito',
            'stan': 'fã obsessivo',
            'mood': 'humor',
            'vibe': 'vibração',
            'flex': 'se exibir',
            'slay': 'arrasar',
            'fire': 'incrível',
            'lit': 'incrível',
            'savage': 'selvagem',
            'woke': 'consciente',
            'basic': 'básico',
            'extra': 'exagerado',
            'salty': 'irritado',
            'shook': 'chocado',
            'tea': 'fofoca',
            'shade': 'indireta',
            'ghost': 'ignorar',
            'simp': 'bajulador'
        }
        
    def remover_tags_html(self, texto: str) -> str:
        """1. Remove tags HTML do texto"""
        # Decodifica entidades HTML
        texto = html.unescape(texto)
        # Remove tags HTML
        texto = re.sub(r'<[^>]+>', '', texto)
        return texto
    
    def remover_urls(self, texto: str) -> str:
        """2. Remove URLs do texto"""
        # Remove URLs http/https
        texto = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', texto)
        # Remove URLs www
        texto = re.sub(r'www\.(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', texto)
        # Remove URLs t.co (Twitter)
        texto = re.sub(r't\.co/\w+', '', texto)
        return texto
    
    def remover_emojis(self, texto: str) -> str:
        """3. Remove emojis do texto"""
        # Remove emojis usando regex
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
                                 u"\ufe0f"  # dingbats
                                 u"\u3030"
                                 "]+", flags=re.UNICODE)
        return emoji_pattern.sub(r'', texto)
    
    def remover_stopwords(self, texto: str) -> str:
        """4. Remove stopwords em português"""
        palavras = texto.split()
        palavras_filtradas = [palavra for palavra in palavras if palavra.lower() not in self.stopwords_pt]
        return ' '.join(palavras_filtradas)
    
    def remover_pontuacao(self, texto: str) -> str:
        """5. Remove sinais de pontuação"""
        # Remove pontuação padrão
        texto = texto.translate(str.maketrans('', '', string.punctuation))
        # Remove pontuação adicional em português
        pontuacao_adicional = '""''–—…«»'
        texto = texto.translate(str.maketrans('', '', pontuacao_adicional))
        return texto
    
    def remover_caracteres_especiais(self, texto: str) -> str:
        """6. Remove caracteres especiais (exceto emojis já removidos)"""
        # Mantém apenas letras, números e espaços
        texto = re.sub(r'[^a-zA-ZÀ-ÿ0-9\s]', ' ', texto)
        return texto
    
    def remover_espacos_excedentes(self, texto: str) -> str:
        """7. Remove espaços em branco excedentes"""
        # Remove múltiplos espaços, tabs e quebras de linha
        texto = re.sub(r'\s+', ' ', texto)
        # Remove espaços no início e fim
        texto = texto.strip()
        return texto
    
    def substituir_palavras_chat(self, texto: str) -> str:
        """8. Substitui palavras usadas em chat por suas formas normais"""
        palavras = texto.split()
        palavras_normalizadas = []
        
        for palavra in palavras:
            palavra_lower = palavra.lower()
            if palavra_lower in self.chat_words:
                substituicao = self.chat_words[palavra_lower]
                if substituicao:  # Se não for string vazia
                    palavras_normalizadas.append(substituicao)
            else:
                palavras_normalizadas.append(palavra)
        
        return ' '.join(palavras_normalizadas)
    
    def converter_numeros_palavras(self, texto: str) -> str:
        """9. Converte números em palavras"""
        def substituir_numero(match):
            numero = match.group()
            try:
                # Converte números inteiros
                if numero.isdigit():
                    return num2words(int(numero), lang='pt_BR')
                # Converte números decimais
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
        
        # Encontra números (inteiros e decimais)
        texto = re.sub(r'\b\d+[.,]?\d*\b', substituir_numero, texto)
        return texto
    
    def converter_minusculas(self, texto: str) -> str:
        """10. Converte todo o texto para letras minúsculas"""
        return texto.lower()
    
    def corrigir_ortografia(self, texto: str) -> str:
        """11. Aplica correção ortográfica"""
        try:
            # Usa TextBlob para correção ortográfica
            blob = TextBlob(texto)
            texto_corrigido = str(blob.correct())
            return texto_corrigido
        except:
            # Se houver erro, retorna o texto original
            return texto
    
    def aplicar_stemizacao(self, texto: str) -> str:
        """12. Aplica stemização (reduz palavras ao radical)"""
        palavras = texto.split()
        palavras_stemizadas = [self.stemmer.stem(palavra) for palavra in palavras]
        return ' '.join(palavras_stemizadas)
    
    def aplicar_lematizacao(self, texto: str) -> str:
        """13. Aplica lematização (reduz palavras ao lema)"""
        try:
            # Tokeniza o texto
            tokens = word_tokenize(texto, language='portuguese')
            # Aplica lematização
            tokens_lematizados = [self.lemmatizer.lemmatize(token) for token in tokens]
            return ' '.join(tokens_lematizados)
        except:
            # Se houver erro com NLTK, usa stemização como fallback
            return self.aplicar_stemizacao(texto)
    
    def preprocessar_texto_completo(self, texto: str, nome_texto: str) -> Dict[str, str]:
        """Executa todas as etapas de pré-processamento e retorna os resultados parciais"""
        resultados = {}
        texto_atual = texto
        
        print(f"\n{'='*80}")
        print(f"PRÉ-PROCESSAMENTO: {nome_texto}")
        print(f"{'='*80}")
        
        # Texto original
        resultados['00_original'] = texto_atual
        print(f"\n00. TEXTO ORIGINAL:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 1. Remover tags HTML
        texto_atual = self.remover_tags_html(texto_atual)
        resultados['01_sem_html'] = texto_atual
        print(f"\n01. APÓS REMOVER TAGS HTML:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 2. Remover URLs
        texto_atual = self.remover_urls(texto_atual)
        resultados['02_sem_urls'] = texto_atual
        print(f"\n02. APÓS REMOVER URLs:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 3. Remover emojis
        texto_atual = self.remover_emojis(texto_atual)
        resultados['03_sem_emojis'] = texto_atual
        print(f"\n03. APÓS REMOVER EMOJIS:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 4. Remover stopwords
        texto_atual = self.remover_stopwords(texto_atual)
        resultados['04_sem_stopwords'] = texto_atual
        print(f"\n04. APÓS REMOVER STOPWORDS:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 5. Remover pontuação
        texto_atual = self.remover_pontuacao(texto_atual)
        resultados['05_sem_pontuacao'] = texto_atual
        print(f"\n05. APÓS REMOVER PONTUAÇÃO:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 6. Remover caracteres especiais
        texto_atual = self.remover_caracteres_especiais(texto_atual)
        resultados['06_sem_especiais'] = texto_atual
        print(f"\n06. APÓS REMOVER CARACTERES ESPECIAIS:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 7. Remover espaços excedentes
        texto_atual = self.remover_espacos_excedentes(texto_atual)
        resultados['07_sem_espacos_extra'] = texto_atual
        print(f"\n07. APÓS REMOVER ESPAÇOS EXCEDENTES:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 8. Substituir palavras de chat
        texto_atual = self.substituir_palavras_chat(texto_atual)
        resultados['08_chat_normalizado'] = texto_atual
        print(f"\n08. APÓS NORMALIZAR PALAVRAS DE CHAT:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 9. Converter números em palavras
        texto_atual = self.converter_numeros_palavras(texto_atual)
        resultados['09_numeros_palavras'] = texto_atual
        print(f"\n09. APÓS CONVERTER NÚMEROS EM PALAVRAS:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 10. Converter para minúsculas
        texto_atual = self.converter_minusculas(texto_atual)
        resultados['10_minusculas'] = texto_atual
        print(f"\n10. APÓS CONVERTER PARA MINÚSCULAS:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 11. Correção ortográfica
        texto_atual = self.corrigir_ortografia(texto_atual)
        resultados['11_correcao_ortografica'] = texto_atual
        print(f"\n11. APÓS CORREÇÃO ORTOGRÁFICA:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 12. Stemização
        texto_atual = self.aplicar_stemizacao(texto_atual)
        resultados['12_stemizacao'] = texto_atual
        print(f"\n12. APÓS STEMIZAÇÃO:")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Primeiros 200 caracteres: {texto_atual[:200]}...")
        
        # 13. Lematização
        texto_atual = self.aplicar_lematizacao(texto_atual)
        resultados['13_lematizacao'] = texto_atual
        print(f"\n13. APÓS LEMATIZAÇÃO (RESULTADO FINAL):")
        print(f"Tamanho: {len(texto_atual)} caracteres")
        print(f"Resultado final: {texto_atual}")
        
        return resultados


def main():
    """Função principal que executa o pré-processamento dos dois textos"""
    
    # Inicializa o preprocessador
    preprocessador = PreprocessadorTexto()
    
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
    
    # Processa os textos
    print("INICIANDO PRÉ-PROCESSAMENTO DOS TEXTOS")
    print("=" * 80)
    
    # Preprocessa o texto do jornal
    resultados_jornal = preprocessador.preprocessar_texto_completo(
        texto_jornal, "JORNAL A TRIBUNA"
    )
    
    # Preprocessa a bula do Doril
    resultados_doril = preprocessador.preprocessar_texto_completo(
        texto_doril, "BULA DO DORIL"
    )
    
    # Comparação final
    print(f"\n{'='*80}")
    print("COMPARAÇÃO FINAL DOS RESULTADOS")
    print(f"{'='*80}")
    
    print(f"\nJORNAL A TRIBUNA:")
    print(f"Original: {len(resultados_jornal['00_original'])} caracteres")
    print(f"Final: {len(resultados_jornal['13_lematizacao'])} caracteres")
    print(f"Redução: {((len(resultados_jornal['00_original']) - len(resultados_jornal['13_lematizacao'])) / len(resultados_jornal['00_original']) * 100):.1f}%")
    print(f"\nTexto original (primeiros 200 chars):")
    print(f"{resultados_jornal['00_original'][:200]}...")
    print(f"\nTexto final processado:")
    print(f"{resultados_jornal['13_lematizacao']}")
    
    print(f"\nBULA DO DORIL:")
    print(f"Original: {len(resultados_doril['00_original'])} caracteres")
    print(f"Final: {len(resultados_doril['13_lematizacao'])} caracteres")
    print(f"Redução: {((len(resultados_doril['00_original']) - len(resultados_doril['13_lematizacao'])) / len(resultados_doril['00_original']) * 100):.1f}%")
    print(f"\nTexto original (primeiros 200 chars):")
    print(f"{resultados_doril['00_original'][:200]}...")
    print(f"\nTexto final processado:")
    print(f"{resultados_doril['13_lematizacao']}")
    
    # Salva os resultados em arquivos separados
    
    # Arquivo 1: Jornal A Tribuna
    with open('jornal_a_tribuna_tradicional.txt', 'w', encoding='utf-8') as f:
        f.write("RESULTADOS DO PRÉ-PROCESSAMENTO TRADICIONAL\n")
        f.write("JORNAL A TRIBUNA\n")
        f.write("=" * 50 + "\n\n")
        f.write("MÉTODO TRADICIONAL COM DICIONÁRIOS PRÉ-DEFINIDOS\n\n")
        
        for etapa, resultado in resultados_jornal.items():
            f.write(f"{etapa.upper().replace('_', ' ')}:\n")
            f.write(f"{resultado}\n")
            f.write("-" * 80 + "\n\n")
    
    # Arquivo 2: Bula do Doril
    with open('bula_doril_tradicional.txt', 'w', encoding='utf-8') as f:
        f.write("RESULTADOS DO PRÉ-PROCESSAMENTO TRADICIONAL\n")
        f.write("BULA DO DORIL\n")
        f.write("=" * 50 + "\n\n")
        f.write("MÉTODO TRADICIONAL COM DICIONÁRIOS PRÉ-DEFINIDOS\n\n")
        
        for etapa, resultado in resultados_doril.items():
            f.write(f"{etapa.upper().replace('_', ' ')}:\n")
            f.write(f"{resultado}\n")
            f.write("-" * 80 + "\n\n")
    
    # Arquivo 3: Resumo consolidado
    with open('resultados_preprocessamento.txt', 'w', encoding='utf-8') as f:
        f.write("RESUMO DO PRÉ-PROCESSAMENTO TRADICIONAL\n")
        f.write("=" * 50 + "\n\n")
        f.write("MÉTODO TRADICIONAL COM DICIONÁRIOS PRÉ-DEFINIDOS\n\n")
        
        f.write("RESUMO - JORNAL A TRIBUNA\n")
        f.write("-" * 30 + "\n")
        f.write(f"Texto original: {len(resultados_jornal['00_original'])} caracteres\n")
        f.write(f"Texto final: {len(resultados_jornal['13_lematizacao'])} caracteres\n")
        f.write(f"Redução: {((len(resultados_jornal['00_original']) - len(resultados_jornal['13_lematizacao'])) / len(resultados_jornal['00_original']) * 100):.1f}%\n\n")
        f.write("Texto final processado:\n")
        f.write(f"{resultados_jornal['13_lematizacao']}\n\n")
        
        f.write("RESUMO - BULA DO DORIL\n")
        f.write("-" * 25 + "\n")
        f.write(f"Texto original: {len(resultados_doril['00_original'])} caracteres\n")
        f.write(f"Texto final: {len(resultados_doril['13_lematizacao'])} caracteres\n")
        f.write(f"Redução: {((len(resultados_doril['00_original']) - len(resultados_doril['13_lematizacao'])) / len(resultados_doril['00_original']) * 100):.1f}%\n\n")
        f.write("Texto final processado:\n")
        f.write(f"{resultados_doril['13_lematizacao']}\n")
    
    print(f"\n{'='*80}")
    print("PROCESSAMENTO TRADICIONAL CONCLUÍDO!")
    print("=" * 80)
    print("\n📁 ARQUIVOS GERADOS:")
    print("✓ jornal_a_tribuna_tradicional.txt - Todas as etapas do Jornal A Tribuna")
    print("✓ bula_doril_tradicional.txt - Todas as etapas da Bula do Doril")
    print("✓ resultados_preprocessamento.txt - Resumo consolidado")
    print(f"{'='*80}")


if __name__ == "__main__":
    main()
