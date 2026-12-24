from google import genai
from google.genai import types

MODEL = "gemini-3.5-flash-lite"

with open("any_system_instructions.md", "r", encoding="utf-8") as f:
  alma = f.read() # Le o arquivo onde está salvo system-instructions da any

dormir_function = {
  "name": "dormir",
  "description": "Durma na cama. Use quando estiver cansada ou teve um dia longo. Depois disso, você fica descansada e com energia renovada.",
}

# configrua o cliente e as ferramentas
client = genai.Client()
tools = types.Tool(function_declarations=[dormir_function])
config = types.GenerateContentConfig(tools=[tools], system_instruction=alma) #aqui ele recebe as instrucoes que estao no arquivo da variavel alma



# função dormir
def dormir():
  return "Você dormiu por um tempo e acordou descansada."

ferramentas = {
  "dormir": dormir, # "dormir" é um texto e dormir é a função
  }

# Passo 3: ferramenta com erro não derruba o programa. Hoje o executar só trata o nome inexistente. Se o modelo mandar um argumento a mais ou a menos, o ** causa TypeError e o programa cai. Envolva a chamada da ferramenta num try/except e devolva o erro como texto: o modelo lê o aviso e se corrige, como no caso do nome inexistente. Pesquise “python try except Exception as”. Confira, sem API: dormir chamado com args={"x": 1} devolve um texto de erro, sem cair.
def executar(chamada):
  if chamada.name not in ferramentas:
    return "Essa ferramenta não existe: " + chamada.name
  
  ferramenta = ferramentas[chamada.name] # vai selecionar a ferramenta com base na chamada
  try:
    return ferramenta(**chamada.args or {}) # ** são kwargs, é o desempacotar de um dicionario dos argumentos para uma função, se a função tiver argymentos vazios tambem ira funcionar se for {} ao inves de None. Por isso o or, : ele escolhe o primeiro valor que o Python considera "verdadeiro". None e {} contam como "vazio", então None or {} vira {}. É isso que protege o seu código quando args não vem.
  
  except Exception as erro:
      return f"Erro ao usar {chamada.name}: {erro}"
  

  # try/except é usado para tratar erros, no try escreve o código que pode ocorrer erros e no except, caso ocorra algum erro, except que será executado


falsa = types.FunctionCall(name="dormir", id="teste-1") #chamada sem api com a funcao dormir
falsa2 = types.FunctionCall(name="voar", args={}, id="teste-2") #chamada sem api 2 com funcao inexistente

# resposta fixa, para testar as parts dos candidatos de respostas
parte1 = types.Part(text="Estive")
parte2 = types.Part(text=" pesquisando tanta coisa no computador que minhas patinhas estão pesando uma tonelada. Acho que preciso mesmo de um bom descanso.")
parte3 = types.Part(function_call=types.FunctionCall(name="dormir", args={}, id="x"))
mensagem = types.Content(role="model", parts=[parte1, parte2, parte3])
candidatos = types.Candidate(content=mensagem)
resposta_falsa = types.GenerateContentResponse(candidates=[candidatos])


def juntar_texto(resposta):
  pedacos = []
  for part in resposta.candidates[0].content.parts: #laço que percorre parte por parte da resposta
    if part.text:
      pedacos.append(part.text) # acrescenta cada parte ao final da lista
  return "".join(pedacos) # pega os pedacos e junta em um texto só

def montar_resultado(chamada, resultado):
  result = {
    "result": resultado,
  }
  funcao_ferramenta = types.FunctionResponse(id=chamada.id, name=chamada.name, response=result) # A função recebe o texto e monta o dicionário {"result": ...} dentro dela.
  parte = types.Part(function_response= funcao_ferramenta)
  
  return parte
  
def chamar_modelo(historico):
  response = client.models.generate_content(
    model=MODEL,
    contents=historico,
    config=config,
  )
  
  return response

 

if __name__ == "__main__": # quando esse arquivo é importado, esse bloco não roda. Tambem utilizado para teste, pois esse bloco só roda quando esse arquivo é executado diretamente
  
  # print(executar(falsa2))
  # print(repr(juntar_texto(resposta_falsa))) #repr mostra aspas e deixa visivel os espacos a mais no inicio ou fim   
  #   id -	De qual pedido é este resultado?	 - chamada.id
  #   name-	De qual ferramenta?	- chamada.name
  #   response -	O que a ferramenta devolveu? -	O que o executar devolveu, dentro de um dicionário 

  # Ciclo das ferramentas
  # 1. Criar historico com a mensagem "Está exausta." (veja no "Step 2" da documentação como se cria um Content de usuário).

  historico = [
    types.Content(role="user", parts=[types.Part(text="Você fez muitas coisas hoje, desenhou, twittou, lacrou demais, e agora está exausta.")])
  ]
  
  # 2. Chamar o Gemini passando historico em contents .
  response_inicial = chamar_modelo(historico)
  
  # 3. Imprimir a fala da Any (etapa 4).
  fala = juntar_texto(response_inicial)
  print("Fala: ", fala)
  
  for part in response_inicial.candidates[0].content.parts:
    if part.function_call:
      print(f"Ferramenta: {part.function_call.name}\nArgs: {part.function_call.args}\nID: {part.function_call.id}")
      
  # 4. Guardar no histórico response.candidates[0].content , o objeto original.
  historico.append(response_inicial.candidates[0].content)      
  
   
  # 5. Percorrer as partes e separar os pedidos de função.
  pedidos = []
  for part in response_inicial.candidates[0].content.parts:
    if part.function_call:
      pedidos.append(part.function_call)
  
  # 6. Se não houver pedido, parar aqui: não há segundo pedido à API.
  if not pedidos:
    print("Nada a fazer")
# 7. Para cada pedido, executar (etapa 3) e montar o resultado (etapa 5).

  else:
    partes = []
    for pedido in pedidos:
      resultado = executar(pedido)
      parte = montar_resultado(pedido, resultado)
        # 8. Guardar o resultado no histórico.
      partes.append(parte)
    
    conteudo = types.Content(role="user", parts=partes)
    
    historico.append(conteudo)
    
  
  # 9. Chamar o Gemini de novo com o histórico completo.
    response_final = chamar_modelo(historico)
  
  # 10. Imprimir o texto final.
    fala_final=juntar_texto(response_final)
    print("Fala final: ", fala_final) 