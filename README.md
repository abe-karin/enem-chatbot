# 🤖 Assistente Inteligente de Dados - Censo ENEM 2025

Um projeto de **RAG (Retrieval-Augmented Generation)** que permite fazer perguntas em linguagem natural sobre dados do ENEM usando Inteligência Artificial.

## 📋 O que é este projeto?

Este é um assistente inteligente que combina:
- **Dados reais** do Censo ENEM
- **Inteligência Artificial** (Google Gemini)
- **Interface amigável** (Streamlit)

Você pode fazer perguntas como "Quantos alunos fizeram a prova?" e o sistema busca os dados relevantes e responde de forma inteligente!

## 🎯 Para quem é este projeto?

- **Iniciantes em programação** que querem aprender sobre IA
- **Estudantes** interessados em análise de dados
- **Curiosos** sobre como funcionam assistentes inteligentes

## 🛠️ Tecnologias Utilizadas

- **Python 3.8+** - Linguagem de programação
- **Streamlit** - Interface web interativa
- **Pandas** - Manipulação de dados
- **Google Gemini AI** - Modelo de linguagem (IA)
- **Parquet** - Formato eficiente para armazenar dados

## 📦 Pré-requisitos

Antes de começar, você precisa ter instalado:

1. **Python 3.8 ou superior**
   - Baixe em: https://www.python.org/downloads/
   - Durante a instalação, marque "Add Python to PATH"

2. **Git** (opcional, para clonar o projeto)
   - Baixe em: https://git-scm.com/downloads

3. **Uma chave de API do Google Gemini** (gratuita)
   - Acesse: https://aistudio.google.com/app/apikey
   - Faça login com sua conta Google
   - Clique em "Create API Key"

## 🚀 Como Instalar e Executar

### Passo 1: Baixar o Projeto

**Opção A - Com Git:**
```bash
git clone https://github.com/abe-karin/projeto-rag.git
cd projeto-rag
```

**Opção B - Download Manual:**
1. Clique no botão verde "Code" no GitHub
2. Selecione "Download ZIP"
3. Extraia o arquivo
4. Abra o terminal/prompt na pasta extraída

### Passo 2: Criar Ambiente Virtual (Recomendado)

Um ambiente virtual mantém as dependências do projeto isoladas.

**No Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**No Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

Você verá `(venv)` no início da linha do terminal quando estiver ativo.

### Passo 3: Instalar Dependências

```bash
pip install -r requirements.txt
```

Este comando instala todas as bibliotecas necessárias listadas no arquivo `requirements.txt`.

### Passo 4: Configurar a Chave da API

1. Crie um arquivo chamado `.env` na raiz do projeto
2. Adicione sua chave da API:

```
GOOGLE_API_KEY=sua_chave_aqui
```

**⚠️ IMPORTANTE:** Nunca compartilhe sua chave de API publicamente!

### Passo 5: Preparar os Dados

Se você tem um arquivo `enem.csv` na pasta `data/`, execute:

```bash
python preprocess.py
```

Este script converte o CSV para o formato Parquet (mais rápido e eficiente).

### Passo 6: Executar o Aplicativo

```bash
streamlit run src/app.py
```

O navegador abrirá automaticamente em `http://localhost:8501`

## 💡 Como Usar

1. **Digite sua pergunta** no campo de texto
   - Exemplo: "Quantos alunos fizeram a prova?"
   - Exemplo: "Qual a média de notas?"

2. **Aguarde a resposta** - A IA irá:
   - Buscar dados relevantes na base
   - Analisar as informações
   - Gerar uma resposta em linguagem natural

3. **Veja os dados utilizados** - Clique em "Ver dados utilizados" para transparência

## 📁 Estrutura do Projeto

```
projeto-rag/
│
├── data/                    # Pasta de dados
│   ├── enem.csv            # Dados originais (CSV)
│   └── enem.parquet        # Dados processados (Parquet)
│
├── src/                     # Código fonte
│   ├── app.py              # Aplicação principal Streamlit
│   └── utils.py            # Funções auxiliares (vazio por enquanto)
│
├── .env                     # Chave da API (NÃO COMMITAR!)
├── .gitignore              # Arquivos ignorados pelo Git
├── preprocess.py           # Script de pré-processamento
├── requirements.txt        # Dependências do projeto
├── test_models.py          # Testes de modelos
└── README.md               # Este arquivo
```

## 🔧 Como Funciona (Explicação Técnica Simplificada)

### 1. **Carregamento de Dados**
```python
df = pd.read_parquet("data/enem.parquet")
```
Carrega os dados do ENEM em um DataFrame (tabela) do Pandas.

### 2. **Busca Inteligente**
Quando você faz uma pergunta, o sistema:
- Extrai palavras-chave da sua pergunta
- Busca linhas relevantes nos dados (em vez de enviar tudo)
- Seleciona apenas as 20 linhas mais relevantes

### 3. **Geração de Resposta**
- Envia os dados relevantes + sua pergunta para o Gemini
- A IA analisa e gera uma resposta em linguagem natural
- Mostra a resposta na interface

### 4. **Otimização**
- **Cache**: Dados carregados uma vez e reutilizados
- **Filtragem**: Apenas dados relevantes são enviados à IA
- **Formato Parquet**: 5-10x mais rápido que CSV

## ⚠️ Solução de Problemas Comuns

### Erro: "ModuleNotFoundError"
**Solução:** Certifique-se de que instalou as dependências:
```bash
pip install -r requirements.txt
```

### Avisos do Linter sobre google.generativeai
**Não são erros!** Se você vir avisos como:
- `"configure" is not exported from module`
- `"GenerativeModel" is not exported from module`

Estes são falsos positivos do linter basedpyright. As funções funcionam corretamente e são parte da API oficial do `google-generativeai`. O código já inclui comentários `# type: ignore` para suprimir esses avisos. Você pode ignorá-los com segurança - o código funciona perfeitamente!

### Erro: "API Key not found"
**Solução:** Verifique se o arquivo `.env` existe e contém sua chave:
```
GOOGLE_API_KEY=sua_chave_aqui
```

### Erro: "429 - Limite de requisições"
**Solução:** Você atingiu o limite gratuito da API. Aguarde 60 segundos.

### Aplicativo não abre no navegador
**Solução:** Abra manualmente: http://localhost:8501

## 📚 Próximos Passos para Aprender Mais

1. **Modifique o prompt** em `src/app.py` (linha 47-54)
2. **Adicione novos filtros** de dados
3. **Experimente outros modelos** do Gemini
4. **Adicione visualizações** com gráficos (matplotlib, plotly)
5. **Implemente histórico** de conversas

## 🤝 Como Contribuir

1. Faça um Fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/MinhaFeature`)
3. Commit suas mudanças (`git commit -m 'Adiciona MinhaFeature'`)
4. Push para a branch (`git push origin feature/MinhaFeature`)
5. Abra um Pull Request

## 📝 Licença

Este projeto é de código aberto e está disponível para fins educacionais.

## 🆘 Precisa de Ajuda?

- Abra uma **Issue** no GitHub
- Consulte a [documentação do Streamlit](https://docs.streamlit.io/)
- Consulte a [documentação do Gemini](https://ai.google.dev/docs)

## 🎓 Recursos para Aprender

- **Python Básico**: [Python.org Tutorial](https://docs.python.org/pt-br/3/tutorial/)
- **Pandas**: [10 Minutes to Pandas](https://pandas.pydata.org/docs/user_guide/10min.html)
- **Streamlit**: [Get Started](https://docs.streamlit.io/get-started)
- **RAG**: [O que é RAG?](https://aws.amazon.com/what-is/retrieval-augmented-generation/)

---

**Desenvolvido com ❤️ para aprendizado de IA e Análise de Dados**