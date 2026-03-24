import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from matplotlib.ticker import MaxNLocator

import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime, timedelta

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
id_fluxo_de_caixa = '1pcjew0U_YievGH3FUVZ0SS-lptQtmnDCEgv0hubCOZE'

def main():
  # inicialização padrão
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

  # pegar valores na planilha na página de acompanhamento e coloca em "valores"
  service = build('sheets', 'v4', credentials=creds)
  sheet = service.spreadsheets()
  result = sheet.values().get(spreadsheetId = id_fluxo_de_caixa,
                              range ='Farol do caixa!C3:I53').execute()
  valores = result.get('values', [])
  return valores

# ---CRIA GRÁFICO DO FAROL SEMANAL---
def semanal(dado:list):
  # ---remover gráfico anterior---
  if 'Farol Semanal.png' in os.listdir():
    os.remove("Farol Semanal.png")

  # ---configuração dos dados---
  dia = [i[0] for i in dado] 
  caixa = [i[1].replace(".","").replace(",",".") for i in dado]
  caixa = [i if i == "" else float(i) for i in caixa]
  caixa = [i for i in caixa if i != '']
  meses12 = [float(i[2].replace(".","").replace(",",".")) for i in dado]
  meses9 = [float(i[3].replace(".","").replace(",",".")) for i in dado]
  meses6 = [float(i[4].replace(".","").replace(",",".")) for i in dado]
  tendencia = [float(i[5].replace(".","").replace(",",".")) for i in dado if i[5] != '']
  tendencia = [i for i in tendencia if i >= 0]
  caixaP = [float(i[6].replace(".","").replace(",",".")) for i in dado]

  # ---montagem dos gráficos---
  plt.figure(figsize=(16, 9))
  plt.fill_between(dia,meses12,color=(106/255,168/255,79/255,0.5),label="12 Meses")
  plt.fill_between(dia,meses9,color=(244/255,180/255,0/255,0.5),label="9 Meses")
  plt.fill_between(dia,meses6,color=(204/255,0/255,0/255,0.5),label="6 Meses")
  plt.plot(dia,caixaP,color=(39/255,78/255,200/255,0.25),marker='o',markersize=4,label="caixa passado")
  dia = [dia[i] for i in range(len(tendencia))]
  plt.plot(dia,tendencia,color=(0,0,1,0.5),label="Tendência")
  dia = [dia[i] for i in range(len(caixa))]
  plt.plot(dia,caixa,color=(39/255,78/255,19/255),marker='o',markersize=4,label="Caixa")


  # ---estética do gráfico---
  plt.title("Farol Semanal",fontsize=20)
  plt.legend()

  plt.grid(True, which='major', axis='y', linestyle='-', linewidth=0.75, color='gray')
  plt.minorticks_on()  
  plt.grid(True, which='minor', axis='y', linestyle=':', linewidth=0.5, color='lightgray')

  def formatar_real(x, _):
      return f'R$ {x:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
  plt.gca().yaxis.set_major_formatter(mtick.FuncFormatter(formatar_real))
  plt.xticks(rotation=75,fontsize=7)

  for i,valor in enumerate(caixa):
    if i%2 == 1:
      plt.text(dia[i],caixa[i]-350,f'R$ {valor:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.'),ha='center',va='top',fontsize=6,fontweight='bold', color='black')

  #---salvar imagem---
  plt.savefig("Farol Semanal.png", dpi=300, bbox_inches='tight')

  return (caixa[-1],caixa[-2],dia[-1])


if __name__ == "__main__":
  semanal(main())