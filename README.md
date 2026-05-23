# Cartório OCR (Padrão SAA-124)

Projeto em Python para extrair dados de registros civis de nascimento em livros a partir de PDFs escaneados e gerar uma planilha Excel pronta para conferência.

## Requisitos

1. **Python 3** instalado.
2. **Tesseract OCR** instalado no Windows e com o caminho configurado no script:
   - `C:\Program Files\Tesseract-OCR\tesseract.exe`
3. **Poppler** no PATH (necessário para `pdf2image`).
4. Dependências Python:
   - `pytesseract`, `pdf2image`, `pandas`

Instalação:

```bash
pip install pytesseract pdf2image pandas
```

## Como usar

```bash
python "main.py"
```

1. Selecione o PDF na janela que abrir.
2. Informe no terminal:
   - página inicial
   - termo inicial
   - página final

## Saída gerada

A planilha Excel contém as colunas:

`DATA REGISTRO`, `LIVRO`, `FOLHA`, `TERMO`, `NOME`, `SEXO`, `FILIAÇÃO 1`, `F1 SEXO`, `FILIAÇÃO 2`, `F2 SEXO`, `DATA NASCIMENTO`.

O arquivo é preenchido até **300 linhas** (quantidade esperada de registros por livro). O nome do arquivo indica divergências de quantidade, por exemplo:

`LIVRO - FALTA 12.xlsx` ou `LIVRO - 5 A MAIS.xlsx`.

## Como o código funciona (visão completa)

1. **Configuração do OCR**: define o caminho do Tesseract e o diretório de dados de idioma (`assets/tessdata`).
2. **Mapas de datas por extenso**: dicionários de `meses`, `dias` e `anos` convertem texto para números.
3. **Seleção do PDF**: abre um diálogo para escolher o arquivo.
4. **Conversão para imagens**: o PDF é convertido em imagens página a página.
5. **OCR e validação**: o texto é extraído e filtrado por regras para evitar páginas que não sejam registros válidos.
6. **Extração de campos**: nome, nome da genitora, data de registro e data de nascimento são localizados por padrões de palavras.
7. **Processamento paralelo**: cada página é processada em paralelo para acelerar o OCR.
8. **Agregação e deduplicação**: resultados repetidos são ignorados.
9. **Geração do Excel**: os dados são organizados nas colunas padrão e gravados em arquivo `.xlsx`.

## Explicação função por função

| Função/Bloco | O que faz |
| --- | --- |
| `config_pytesseract` | Define o diretório de idioma do Tesseract (`assets/tessdata`). |
| `meses`, `dias`, `anos` | Converte datas escritas por extenso em números. |
| `regex_limpar_nome` | Remove caracteres inválidos preservando letras e acentos. |
| `selecionar_arquivo()` | Abre a janela de seleção do PDF. |
| `converter_pdf_img()` | Converte páginas do PDF em imagens (input do OCR). |
| `extrair_texto_img()` | Executa OCR, remove ruído, cria lista indexada de palavras e aplica filtros (`palavras_proibidas` e `palavras_livros`) para validar a página. |
| `limpar_nome()` | Limpa pontuações no fim, remove caracteres inválidos e normaliza para maiúsculas. |
| `extrair_entre_indices()` | Encontra o nome do registrado após a palavra **assentamento** até a próxima vírgula. |
| `extrair_nome_genitora()` | Encontra o nome da genitora no padrão **e de ... ,**. |
| `localizar_data_registro()` | Procura palavras-chave de fechamento do termo e captura a data de registro. |
| `localizar_data_nascimento()` | Busca a palavra **dia** e converte a data de nascimento. |
| `processar_pagina()` | Pipeline completo para uma página: OCR → extração → retorno dos campos. |
| `salvar_em_excel()` | Monta o DataFrame, preenche até 300 linhas e salva o `.xlsx`. |
| `if __name__ == "__main__":` | Fluxo principal: inputs do usuário, OCR paralelo, agregação e exportação. |

## Regras de validação usadas no OCR

O script evita falsos positivos com duas regras principais:

- **Palavras proibidas**: termos que indicam páginas que não são registros (ex.: comunicação, averbação, processo).
- **Palavras obrigatórias**: termos que indicam páginas de livro/registro (ex.: assentamento, constar, presente, conforme, assinado).

## Observações

- A qualidade da extração depende do OCR e do padrão do documento. Scans com baixa qualidade podem exigir ajustes nos filtros ou nas regras de extração.
- Se o Tesseract estiver instalado em outro local, atualize `pytesseract.pytesseract.tesseract_cmd`.
