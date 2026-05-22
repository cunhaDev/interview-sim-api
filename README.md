# Interview Sim API (Backend)

Uma API REST minimalista para prática de entrevistas técnicas usando clonagem de voz. 
Este repositório contém apenas o **Backend** do projeto, construído com FastAPI e a biblioteca `TTS` da Coqui para geração de áudio.

## Estrutura
- **`app.py`:** Configuração do FastAPI e rotas da API.
- **`tts_engine.py`:** Integração com a biblioteca XTTS v2 para geração de Text-to-Speech (Clonagem de voz zero-shot).
- **`questions.json`:** Banco de perguntas e respostas para a simulação de entrevista.
- **`models/`:** Contém as vozes de referência (arquivos `.wav` e `.txt`).

## Pré-requisitos (Local)
1. Python 3.10 ou 3.11 (A biblioteca de áudio TTS **não** suporta Python 3.12+).
2. ffmpeg e libsndfile instalados no sistema.

## Instalação e Execução Local (Windows)

1. Clone o repositório e entre na pasta:
```bash
git clone https://github.com/cunhaDev/interview-sim-api.git
cd interview-sim-api
```

2. Crie um ambiente virtual (forçando o uso do Python 3.10/3.11):
```bash
py -3.11 -m venv venv
```

3. Ative o ambiente virtual:
```bash
# Git Bash
source venv/Scripts/activate
# PowerShell
.\venv\Scripts\activate
```

4. Instale as dependências:
```bash
pip install -r requirements.txt
```

5. Inicie o servidor local:
```bash
uvicorn app:app --host 0.0.0.0 --port 10000
```
> Nota: O primeiro carregamento exigirá o download do modelo XTTS v2 (aproximadamente 2GB).

## Como adicionar mais perguntas
Adicione mais pares de perguntas e respostas no arquivo `questions.json`. A API entregará essas perguntas na rota `/api/question/random`.

## Deploy (Render ou AWS EC2)
Este projeto vem pronto para ser hospedado no Render ou em um Servidor Privado Virtual (VPS) como a AWS EC2, pois conta com um `Dockerfile` configurado.

### Na AWS EC2 (Recomendado)
Para instalar em uma instância EC2 rodando Ubuntu (mínimo de 2 a 4 GB de RAM):
```bash
sudo apt update && sudo apt install docker.io -y
git clone https://github.com/cunhaDev/interview-sim-api.git
cd interview-sim-api
sudo docker build -t interview-api .
sudo docker run -d -p 80:10000 interview-api
```

### No Render
Crie um **Web Service** no Render e conecte o repositório. O Render detectará automaticamente o `Dockerfile`.
*Atenção: Selecione um plano com pelo menos 2GB de RAM, pois o plano Free sofrerá de Out of Memory (OOM) ao carregar os modelos de Inteligência Artificial.*
