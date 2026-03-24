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
# para gráfico
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import gráfico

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

  # pegar valores na planilha na página de "Farol do caixa" e coloca em "dados"
  service = build('sheets', 'v4', credentials=creds)
  sheeto = service.spreadsheets()
  result = sheeto.values().get(spreadsheetId= id_fluxo_de_caixa,
                                range= "Farol do caixa!C3:I54").execute()
  dados = result.get('values', [])

  try:
      UltimoCaixa,PenultimoCaixa,data = gráfico.semanal(dados)
      response = client.files_upload(
          channels="#gg-finaceiro",
          file="Farol Semanal.png",
          title=" ",
          initial_comment=f'''[Farol do Caixa]  <!channel>
Buongiorno, Tilos :gg_coruja: :moneybag:
Segue o Farol Semanal. No dia {data} tínhamos `R$ {float(UltimoCaixa):.2f}` em caixa, com um saldo de `R$ {( UltimoCaixa - PenultimoCaixa):.2f}` em relação à última semana.'''
      )

      # Verifica se a mensagem foi enviada com sucesso
      if response["ok"]:
        print("Imagem enviada com sucesso!")
      else:
        print("Erro ao enviar imagem:", response["error"])
        
  # Caso de erro(vem por definição da função principal)
  except HttpError as err:
          print(err)
# ---Fim da fução principal---

# chama função principal
if __name__ == '__main__':
    main()
    '''app.run(debug=True)'''