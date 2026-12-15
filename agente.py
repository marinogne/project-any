from google import genai
from google.genai import types

MODEL = "gemini-3.5-flash-lite"

with open("any_system_instructions.md", "r", encoding="utf-8") as f:
  alma = f.read() # Le o arquivo onde está salvo system-instructions da any

dormir_function = {
  "name": "dormir",
  "description": "Vai para a cama dormir. Use quando estiver cansada ou depois de fazer muitas coisas seguidas. Ao acordar, você está descansada.",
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

def executar(chamada):
  if chamada.name not in ferramentas:
    return "Essa ferramenta não existe: " + chamada.name 
  ferramenta = ferramentas[chamada.name] # vai selecionar a ferramenta com base na chamada
  return ferramenta(**chamada.args or {}) # ** são kwargs, é o desempacotar de um dicionario dos argumentos para uma função, se a função tiver argymentos vazios tambem ira funcionar se for {} ao inves de None. Por isso o or, : ele escolhe o primeiro valor que o Python considera "verdadeiro". None e {} contam como "vazio", então None or {} vira {}. É isso que protege o seu código quando args não vem.

falsa = types.FunctionCall(name="dormir", id="teste-1") #chamada sem api com a funcao dormir
falsa2 = types.FunctionCall(name="voar", args={}, id="teste-2") #chamada sem api 2 com funcao inexistente

if __name__ == "__main__": # quando esse arquivo é importado, esse bloco não roda. Tambem utilizado para teste, pois esse bloco só roda quando esse arquivo é executado diretamente
  print(executar(falsa))
  print(executar(falsa2))
