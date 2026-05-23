# padrao SAA-124

import pytesseract
from pdf2image import convert_from_path
import re
import os
import tkinter as tk
from tkinter import filedialog
import pandas as pd
import concurrent.futures

config_pytesseract = '--tessdata-dir assets/tessdata'
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

meses = {
            "janeiro": "01", "fevereiro": "02", "março": "03", "abril": "04",
            "maio": "05", "junho": "06", "julho": "07", "agosto": "08",
            "setembro": "09", "outubro": "10", "novembro": "11", "dezembro": "12",
            "marco": "03"
        }

dias = {
            "um": "01", "dois": "02", "três": "03", "quatro": "04", "cinco": "05", "seis": "06", "sete": "07", "oito": "08", "nove": "09", "dez": "10",
            "onze": "11", "doze": "12", "treze": "13", "quatorze": "14", "quinze": "15", "dezesseis": "16", "dezessete": "17", "dezoito": "18", "dezenove": "19", "vinte": "20",
            "vinte e um": "21", "vinte e dois": "22", "vinte e três": "23", "vinte e quatro": "24", "vinte e cinco": "25", "vinte e seis": "26", "vinte e sete": "27", "vinte e oito": "28", "vinte e nove": "29", "trinta": "30", "trinta e um": "31"
        }

anos = {
            "mil": "2000", "um": "2001", "dois": "2002", "três": "2003", "quatro": "2004", "cinco": "2005", "seis": "2006", "sete": "2007", "oito": "2008", "nove": "2009", "dez": "2010",
            "onze": "2011", "doze": "2012", "treze": "2013", "quatorze": "2014", "quinze": "2015", "dezesseis": "2016" 
        }

regex_limpar_nome = re.compile(r'[^a-zA-ZÀ-ÿ\s-]')

def selecionar_arquivo():
    # Abre um diálogo para selecionar o arquivo PDF
    root = tk.Tk()
    root.withdraw()
    arquivo_pdf = filedialog.askopenfilename(title="Selecione o arquivo PDF", filetypes=[("PDF Files", "*.pdf")])
    return arquivo_pdf

def converter_pdf_img(pdf_path, pagina_inicial, pagina_final):
    # Converte as páginas do PDF em imagens e realiza OCR
    imagens = convert_from_path(pdf_path, first_page=pagina_inicial, last_page=pagina_final)
    return imagens

def extrair_texto_img(img): 
    texto_extraido = pytesseract.image_to_string(img, lang="por", config=config_pytesseract)

    # Remover "#" das palavras
    texto_extraido = texto_extraido.replace("#", "")

    palavras = texto_extraido.split()

    if len(palavras) < 120:
        return "ERRO"
    # Dividir o texto em palavras e armazenar em um dicionário com índices
    palavras_indexadas = {i: palavra for i, palavra in enumerate(palavras)}
    
    valores = set(palavras)
    palavras_proibidas = {"Comunicação", "Comunicacao", "Comuniçacao", "averbo", "Comunicacão", "anoto", "comunicado", "Comunico", "comunico", "Averbação", "retifico", "Retifico", "Processo", "processo", "comunicação:", "Operador", "Comuniçação"}
    palavras_livros = {"TRASLADO", "assentamento", "constar", "presente", "conforme", "assinado", "assinado.", "achado"}

    if valores & palavras_proibidas:
        return "ERRO"
    
    if not valores & palavras_livros:
        return "ERRO"

    return palavras_indexadas

def limpar_nome(nome):
    if nome.endswith(","):
        nome = nome[:-1]
    if nome.endswith("."):
        nome = nome[:-1]
    nome = regex_limpar_nome.sub('', nome.strip())
    return nome.upper()

def extrair_entre_indices(palavras, inicio="assentamento", fim_delim=","):
    # Extrai os nomes completos entre os índices das palavras especificadas
    nomes_completos = []

    for i in range(len(palavras) - 1):
        if palavras[i].lower() == inicio:
            try:
                indice_inicio = i + 2
                indice_fim = next(j for j in range(indice_inicio, len(palavras)) if fim_delim in palavras[j])
                nome_completo = ' '.join(palavras[indice_inicio:indice_fim+1])
                nomes_completos.append(limpar_nome(nome_completo))
                return nomes_completos
            except StopIteration:
                continue
    return ["ERRO"]

def extrair_nome_genitora(palavras, inicio="e", meio="de", fim_delim=","):
    # Extrai os nomes completos entre os índices das palavras especificadas

    for i in range(len(palavras) - 1):
        if palavras[i].lower() == inicio and palavras[i + 1].lower() == meio:
            try:
                indice_inicio = i + 1
                indice_fim = next(j for j in range(indice_inicio + 1, len(palavras)) if fim_delim in palavras[j])
                nome_genitora = ' '.join(palavras[indice_inicio + 1:indice_fim+1])
                nome_genitora = limpar_nome(nome_genitora)
                return [nome_genitora if nome_genitora else "ERRO"]
            except StopIteration:
                continue
    return ["ERRO"]

def localizar_data_registro(palavras_indexadas, palavras_list):
    palavras_chave = ["constar", "presente", "conforme", "assinado", "assinado.", "achado"]

    indices_aux = []

    for palavra_chave in palavras_chave:
        indices_aux = [i for i, palavra in enumerate(palavras_list[120:], start=120) if palavra.lower() == palavra_chave]
        if indices_aux:
            break
    else:
        return ["ERRO"]

    indices_janeiro = [i for i, palavra in enumerate(palavras_list[indices_aux[0]:], start=indices_aux[0]) if palavra.lower() == "janeiro,"]

    if not indices_janeiro:
        return ["ERRO"]
    

    indice = indices_janeiro[0]   
    dia = palavras_indexadas.get(indice + 1, "ERRO")

    mes_extenso = palavras_indexadas.get(indice + 3, "ERRO").lower()
    mes_numero = meses.get(mes_extenso, "ERRO")

    ano = palavras_indexadas.get(indice + 5, "ERRO")

    data_registro = f"{dia}/{mes_numero}/{ano}"
    return [data_registro]

def localizar_data_nascimento(palavras_indexadas, palavras_list):
    indices = [i for i, palavra in enumerate(palavras_list) if palavra.lower() == "dia"]

    if not indices:
        return ["ERRO"]

    indice = indices[0]

    dia = palavras_indexadas.get(indice + 1, "ERRO")

    mes_extenso = palavras_indexadas.get(indice + 3, "ERRO").lower()
    mes_numero = meses.get(mes_extenso, "ERRO")

    ano = palavras_indexadas.get(indice + 5, "ERRO")

    data_nascimento = f"{dia}/{mes_numero}/{ano}"
    return [data_nascimento]

def salvar_em_excel(nomes, datas_registro, datas_nascimento, nomes_genitora, livro, termo_inicial):
    # Salva os resultados em uma planilha Excel
    # Criar um DataFrame com as colunas especificadas
    if len(nomes) > 300:
        total_linhas = len(nomes)
    else:
        total_linhas = 300
    termos = [termo_inicial + i for i in range(total_linhas)]
    folhas = [1 + i for i in range(total_linhas)]
    df = pd.DataFrame({
        "DATA REGISTRO": datas_registro + [""] * (total_linhas - len(datas_registro)),
        "LIVRO": [livro] * total_linhas,
        "FOLHA": folhas,
        "TERMO": termos,
        "NOME": nomes + [""] * (total_linhas - len(nomes)),
        "SEXO": [""] * total_linhas,
        "FILIAÇÃO 1": [""] * total_linhas,
        "F1 SEXO": [""] * total_linhas,
        "FILIAÇÃO 2": nomes_genitora + [""] * (total_linhas - len(nomes_genitora)),
        "F2 SEXO": [""] * total_linhas,
        "DATA NASCIMENTO": datas_nascimento + [""] * (total_linhas - len(datas_nascimento))
    })
    x = len(nomes)
    if x > 300:
        output = f"{livro} - {x - 300} A MAIS.xlsx"
    elif x < 300:
        output = f"{livro} - FALTA {300-x}.xlsx"
    else:
        output = f"{livro}.xlsx"
    df.to_excel(output, index=False)
    print(f"Resultados salvos em {output}")

def processar_pagina(img):
    palavras_indexadas = extrair_texto_img(img)
    if palavras_indexadas == "ERRO":
        return None
    palavras_list = list(palavras_indexadas.values())
    nomes = extrair_entre_indices(palavras_list)
    nome_genitora = extrair_nome_genitora(palavras_list)
    data_registro = localizar_data_registro(palavras_indexadas, palavras_list)
    data_nascimento = localizar_data_nascimento(palavras_indexadas, palavras_list)
    return (nomes, data_registro, data_nascimento, nome_genitora)

if __name__ == "__main__":
    pdf_path = selecionar_arquivo()
    if not pdf_path:
        print("Nenhum arquivo selecionado. Encerrando...")
    else:
        try:
            pagina_inicial = int(input("Digite a página inicial: "))
            termo_inicial = int(input("Digite o termo inicial: "))
            pagina_final = int(input("Digite a página final: "))
            livro = os.path.basename(pdf_path).replace('.pdf', '')

            print("Convertendo PDF em imagens...")
            imagens = converter_pdf_img(pdf_path, pagina_inicial, pagina_final)
            print("Total de páginas convertidas:", len(imagens))

            print("Realizando OCR... Isso pode levar um tempo.")
            with concurrent.futures.ProcessPoolExecutor() as executor:
                resultados = list(executor.map(processar_pagina, imagens))
            
            # Agrega os dados extraídos
            var_aux = (None, None, None, None)
            todas_palavras = []
            datas_registro = []
            datas_nascimento = []
            nomes_genitora = []
            for res in resultados:
                if res is None:
                    continue
                if var_aux == res:
                    continue
                var_aux = res

                nomes, data_reg, data_nasc, nome_gen = res
                # Se a extração falhou, pular a página
                
                todas_palavras.extend(nomes)
                datas_registro.extend(data_reg)
                datas_nascimento.extend(data_nasc)
                nomes_genitora.extend(nome_gen)
            
            print("Total de entradas extraídas:", len(todas_palavras))
            
            if todas_palavras:
                salvar_em_excel(todas_palavras, datas_registro, datas_nascimento, nomes_genitora, livro, termo_inicial)
            else:
                print("Nenhum dado encontrado.")
            
        except Exception as e:
            print(f"Erro: {e}")
