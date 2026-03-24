# ---Configurações iniciais---

# baixar bibliotecas
import os.path
from slack_sdk import WebClient
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime, timedelta
from flask import Flask
from slackeventsapi import SlackEventAdapter

# API google sheets
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

# API slack
app = Flask(__name__)
slack_event_adapter = SlackEventAdapter("ad85fd87ed0214c42a7136c9af718b4a","/slack/events",app)

# ID e intervalo planilha fluxo de caixa
id_fluxo_de_caixa = '1pcjew0U_YievGH3FUVZ0SS-lptQtmnDCEgv0hubCOZE' #2025

# token do bot
token_bot = TOKEN

# se conectar ao token
client = WebClient(token=token_bot)
bot_id = client.api_call('auth.test')['user_id']

# coloco mês atual na variavel "mes"
hoje = datetime.now().date()
mes = hoje.month - 1

dicionario_mes = {'1': "Janeiro", "2": "Fevereiro",'3': "Março",
                  '4': "Abril",'5': "Maio",'6': "Junho",
                  '7': "Julho",'8': "Agosto",'9': "Setembro",
                  '10': "Outubro",'11': "Novembro",'12':"Dezembro"}

# ---Fim das configurações básicas---

# ---Função principal---
def main():

    #inicialização padrão
    """Shows basic usage of the Sheets API.
    Prints values from a sample spreadsheet.
    """
    print('teste')
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
                )
            creds = flow.run_local_server(port=0)

        # Save the credentials for the next run
    with open("token.json", "w") as token:
        token.write(creds.to_json())

    # pegar valores na planilha na página de fluxo de caixa e coloca em "values"
    service = build('sheets', 'v4', credentials=creds)
    sheeto = service.spreadsheets()
    result = sheeto.values().get(spreadsheetId= id_fluxo_de_caixa,
                                range= "Fluxo de Caixa!F3:I").execute()
    values = result.get('values', [])
    values = [i for i in values if i != []] #retira linhas vazias

    # pegar valores na planilha na página de acompanhamento e coloca em "valores"
    service = build('sheets', 'v4', credentials=creds)
    sheet = service.spreadsheets()
    result = sheet.values().get(spreadsheetId = id_fluxo_de_caixa,
                              range ='Acompanhamento 2025!D24:O24').execute()
    valores = result.get('values', [])

    service = build('sheets', 'v4', credentials=creds)
    sheet = service.spreadsheets()
    result = sheet.values().get(spreadsheetId = id_fluxo_de_caixa,
                              range ='Farol do caixa!J3').execute()
    meta = result.get('values', [])
    meta = int(meta[0][0])

    try:
        entrada = ":large_green_circle: Entradas:\n"
        saida = ":red_circle: Saidas:\n"

        for i in range(len(values)):
            if int(values[i][1][3:5]) == mes:
                if values[i][2] == "Entrada":
                    entrada += '- ' + values[i][0] + " - " + values[i][3] + "\n"
                else:
                    saida += '- ' + values[i][0] + " - " + values[i][3] + "\n"
        mensagem = entrada + saida

        texto = f'''[FAROL MENSAL] <!channel>
Olá, Tilos! :gg_coruja::moneybag:
Tendo em vista que {dicionario_mes[str(mes)]} chegou ao fim, segue o farol mensal. Em  {dicionario_mes[str(mes)]} fechamos com `R$ {valores[0][mes - 1]}` de entradas de projetos, o que nos deixou em `{(float((valores[0][mes - 1][3:].replace(".","").replace(",",".")))/meta)*100:.2f} %` da meta mensal de `R$ {meta}` em caixa.
Segue na thred o resumo das entradas e saidas do mês'''

        response = client.chat_postMessage(
                                        channel="D0733SHSJBA",
                                        text=texto
                                        )
        ts = response["ts"]
        channel_id = response["channel"]
        client.chat_postMessage(
                            channel=channel_id,
                            text=mensagem,
                            thread_ts=ts
                            )

  # Caso de erro(vem por definição da função principal)
    except HttpError as err:
          print(err)
# ---Fim da fução principal---

if __name__ == '__main__':
    main()
    '''app.run(debug=True)'''