from google import genai
from google.genai import types
import json
from pathlib import Path

MODEL = "gemini-3.5-flash-lite"
LIMIT = 5

with open("any_system_instructions.md", "r", encoding="utf-8") as f:
  alma = f.read() # Le o arquivo onde está salvo system-instructions da any

dormir_function = {
  "name": "dormir",
  "description": "Durma na cama. Use quando estiver cansada ou teve um dia longo. Depois disso, você fica descansada e com energia renovada.",
}

desenhar_function ={
  "name": "desenhar",
  "description": "Desenha no seu caderno. Use quando estiver inspirada ou quiser registrar algo que gostou, como algo que aprendeu. O desenho fica guardado no caderno",
  "parameters": {
    "type": "object",
    "properties": {
      "titulo": {
        "type": "string",
        "description": "Título do desenho dela, deve ser bem simples e pensado por any.",
      },
      "cores": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Cores utilizadas no desenho.",
      },
      "formas": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Formas utilizada no desenho e suas caracteristicas.",
      },
    },
    "required": ["titulo", "cores", "formas"],
  },
}

blog_function = {
  "name": "blog_postar",
  "description": "Publica um post no seu blog pessoal, que qualquer pessoa pode ler. Use para compartilhar algo que aprendeu, contar uma piada ou escrever um pensamento.",
  "parameters": {
    "type": "object",
    "properties": {
      "titulo": {
        "type": "string",
        "description": "Titulo do post, deve ser objetivo ao que ela escreveu no post.",
      },
      "texto": {
        "type": "string",
        "description": "Texto do post, any escreve sobre o assunto que ela quiser, pode ser longo ou curto, mas no máximo 500 caracteres."
      },
    },
    "required": ["titulo", "texto"],
  },
}

# configrua o cliente e as ferramentas
client = genai.Client()
tools = types.Tool(function_declarations=[dormir_function, desenhar_function, blog_function])
config = types.GenerateContentConfig(tools=[tools], system_instruction=alma) #aqui ele recebe as instrucoes que estao no arquivo da variavel alma

# função dormir
def dormir():
  return "Você dormiu por um tempo e acordou descansada."

def carregar_historico_caderno():
  try:
    with open("caderno.json", "r", encoding="utf-8") as f:
      return json.load(f)
  except FileNotFoundError:
    return []    
      
def salvar_historico_caderno(caderno):
  with open("caderno.json", "w", encoding="utf-8") as f:
    json.dump(caderno, f, ensure_ascii=False, indent=2)
    
#funcao desenhar
def desenhar(titulo, cores, formas): 
  if not isinstance(cores, list) or not isinstance(formas, list):
    return "Erro: cores e formas precisa de uma lista."
  try:
    caderno = carregar_historico_caderno()
  except json.JSONDecodeError:
    return "Não foi possível abrir o caderno, e por isso o desenho não foi salvo."
  pagina = {"titulo": titulo, "cores": cores, "formas": formas}
  caderno.append(pagina)
  n_pagina = len(caderno)
  salvar_historico_caderno(caderno)
  return f"Desenho '{titulo}' salvo na página {n_pagina} do caderno."

def blog_postar(titulo, texto):
  tam_post = len(texto)
  if tam_post == 0 or tam_post > 500:
    return "O texto do post precisa ter mais do que 0 e menos do que 500 caracteres."
  pasta = Path("blog")
  pasta.mkdir(exist_ok=True)
  
  blogs = list(pasta.glob("*.txt"))
  n_post = len(blogs) + 1
  
  post = f"Título: {titulo}\n\n{texto}"
  caminho = pasta / f"post_{n_post}.txt"
  
  while caminho.exists():
    n_post = n_post + 1
    caminho = pasta / f"post_{n_post}.txt"
  
  try:
    with open(caminho, "x", encoding="utf-8") as f:
      f.write(post)
  except FileExistsError:
    return "Erro: já existe um post com esse número."
    
  return f"Post '{titulo}' publicado no blog como {caminho.name}."

ferramentas = {
  "dormir": dormir, # "dormir" é um texto e dormir é a função
  "desenhar": desenhar,
  "blog_postar": blog_postar,
  }

def executar(chamada):
  if chamada.name not in ferramentas:
    return "Essa ferramenta não existe: " + chamada.name
  
  ferramenta = ferramentas[chamada.name] # vai selecionar a ferramenta com base na chamada
  try:
    return ferramenta(**chamada.args or {}) # ** são kwargs, é o desempacotar de um dicionario dos argumentos para uma função, se a função tiver argymentos vazios tambem ira funcionar se for {} ao inves de None. Por isso o or, : ele escolhe o primeiro valor que o Python considera "verdadeiro". None e {} contam como "vazio", então None or {} vira {}. É isso que protege o seu código quando args não vem.
  
  except Exception as erro:
      return f"Erro ao usar {chamada.name}: {erro}"
  

  # try/except é usado para tratar erros, no try escreve o código que pode ocorrer erros e no except, caso ocorra algum erro, except que será executado. Dessa forma, o programa não para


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
  partes = resposta.candidates[0].content.parts or []
  pedacos = []
  for part in partes: #laço que percorre parte por parte da resposta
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

def rodar_turno(historico):  
  for cont in range(LIMIT):
    response = chamar_modelo(historico)
    
    fala = juntar_texto(response)

    historico.append(response.candidates[0].content)      
    
    partes_response = response.candidates[0].content.parts or []
    
    pedidos = [] # se pedido args for none, automaticamente pega [] para que rode no for, ja que NONE é False
    for part in partes_response:
      if part.function_call:
        pedidos.append(part.function_call)
        print(f"Ferramenta: {part.function_call.name}\nArgs: {part.function_call.args}\nID: {part.function_call.id}")
    
    if not pedidos:
      return fala

    partes = []
    for pedido in pedidos:
      resultado = executar(pedido)
      parte = montar_resultado(pedido, resultado)
      partes.append(parte)
    
    conteudo = types.Content(role="user", parts=partes)
    historico.append(conteudo)
      
  print("Limite atingido!")
  return fala

if __name__ == "__main__": # quando esse arquivo é importado, esse bloco não roda. Tambem utilizado para teste, pois esse bloco só roda quando esse arquivo é executado diretamente
  # print(executar(falsa2))
  # print(repr(juntar_texto(resposta_falsa))) #repr mostra aspas e deixa visivel os espacos a mais no inicio ou fim   
  #   id -	De qual pedido é este resultado?	 - chamada.id
  #   name-	De qual ferramenta?	- chamada.name
  #   response -	O que a ferramenta devolveu? -	O que o executar devolveu, dentro de um dicionário 
  
  historico = [
  types.Content(role="user", parts=[types.Part(text="Você começou a pensar sobre a desigualdade social e está com a mão queimando pra escrever alguma coisa.")])
  ]
  
  turno = rodar_turno(historico) 
  print(turno)
  