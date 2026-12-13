from google import genai

client = genai.Client()

interaction = client.interactions.create(
  model="gemini-4-hydrogen",
  input="Me explique como aprender a usar api de IA na progração em poucas palavras"
)

print(interaction.output_text)