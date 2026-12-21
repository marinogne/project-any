from google import genai
from google.genai import types

with open("any-system-instructions.md", "r", encoding="utf-8") as f:
  alma = f.read() # Le o arquivo onde está salvo system-instructions da any
  
dormir_function = {
  "name": "dormir",
  "description": "Vai para a cama dormir. Use quando estiver cansada ou depois de fazer muitas coisas seguidas. Ao acordar, você está descansada.",
}

# configrua o cliente e as ferramentas
client = genai.Client()
tools = types.Tool(function_declarations=[dormir_function])
config = types.GenerateContentConfig(tools=[tools], system_instruction=alma) #aqui ele recebe as instrucoes que estao no arquivo da variavel alma

#  envia requisicao com a function declarations
response = client.models.generate_content(
  model="gemini-3.5-flash-lite",
  contents="Está exausta.",
  config=config,
)


# print(response) # retorna um bloco com as informações da chama pedida

# print(response.function_calls) # mostra apenas as chamadas de função separadas em uma lita
    
for part in response.candidates[0].content.parts: # um laço que percorre parte por parte da resposta do gemini
  if part.text:
    print("Pensamentos:", part.text) # mostra apenas se for uma resposta de apenas texto e nao chamada de funcao
  if part.function_call:
    print("A Any pediu a ferramenta:", part.function_call.name)
    print("Argumentos:", part.function_call.args)
    print("ID:", part.function_call.id)
  # print("Pensamento:", response.text) o response.text não mostra toda a resposta do gemini