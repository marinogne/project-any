> ## AI Agent Context
> - Full documentation index: https://aistudio.google.com/llms.txt
> - Gemini Docs MCP server (consistent live info): https://gemini-api-docs-mcp.dev
> - Coding agent skills & setup guide: https://aistudio.google.com/docs/coding-agents.md
> - Step-by-step agent setup instructions: https://aistudio.google.com/docs/agent-setup-prompt.md

# Function calling with the Gemini API

Function calling lets you connect models to external tools and APIs.
Instead of generating text responses, the model determines when to call specific
functions and provides the necessary parameters to execute real-world actions.
This allows the model to act as a bridge between natural language and real-world
actions and data. Function calling has 3 primary use cases:

- [**Take Actions:**](/docs/function-calling#meeting) Interact with external systems using APIs, such as
  scheduling appointments, creating invoices, sending emails, or controlling
  smart home devices.
- [**Augment Knowledge:**](/docs/function-calling#weather) Access information from external sources like
  databases, APIs, and knowledge bases.
- [**Extend Capabilities:**](/docs/function-calling#chart) Use external tools to perform computations and
  extend the limitations of the model, such as using a calculator or creating
  charts.

## How function calling works  {% id="how-it-works" %}

![](https://www.gstatic.com/cloud-cms/6fae8435a773b720d5db0c8746efb318.png)

Function calling involves a structured interaction between your application, the
model, and external functions. Here's a breakdown of the process:

1. **Define function declaration:** Define the function declaration in your
   application code. Function Declarations describe the function's name,
   parameters, and purpose to the model.
2. **Call API with function declarations:** Send user prompt along with the
   function declaration(s) to the model. It analyzes the request and determines
   if a function call would be helpful. If so, it responds with a structured
   JSON object containing the function name, arguments, and a unique `id`
   (this `id` is now always returned by the API for Gemini 3 models*).
3. **Execute function code (your responsibility):** The Model *doesn't*
   execute the function itself. It's your application's responsibility to
   process the response and check for a function call. If
   *  **Yes**: Extract the name, args, and `id` of the function and execute
      the corresponding function in your application.
   *  **No:** The model has provided a direct text response to the prompt
      (this flow is less emphasized in the example but is a possible outcome).

4. **Create user friendly response:** If a function was executed, capture the
   result and send it back to the model, ensuring you include the matching
   `id`, in a subsequent turn of the conversation. It will use the result to
   generate a final, user-friendly response that incorporates the information
   from the function call.

This process can be repeated over multiple turns, allowing for complex
interactions and workflows. The model also supports calling multiple functions
in a single turn ([parallel function calling](/docs/function-calling#parallel_function_calling)), in
sequence ([compositional function calling](/docs/function-calling#compositional_function_calling)),
and with built-in Gemini tools ([multi-tool use](/docs/function-calling#native-tools)).

* **Always map function IDs:** Gemini 3 now always returns a unique
`id` with every `functionCall`. Include this exact `id` in your
`functionResponse` so the model can accurately map your result back to the
original request.

### Step 1: Define a function declaration  {% id="step-1" %}

Define a function and its declaration within your application code that allows
users to set light values and make an API request. This function could call
external services or APIs.

{% tabs %}
  {% tab filename="sample.py" label="Python" %}
  ```python
  # Define a function that the model can call to control smart lights
  set_light_values_declaration = {
      "name": "set_light_values",
      "description": "Sets the brightness and color temperature of a light.",
      "parameters": {
          "type": "object",
          "properties": {
              "brightness": {
                  "type": "integer",
                  "description": "Light level from 0 to 100. Zero is off and 100 is full brightness",
              },
              "color_temp": {
                  "type": "string",
                  "enum": ["daylight", "cool", "warm"],
                  "description": "Color temperature of the light fixture, which can be `daylight`, `cool` or `warm`.",
              },
          },
          "required": ["brightness", "color_temp"],
      },
  }
  
  # This is the actual function that would be called based on the model's suggestion
  def set_light_values(brightness: int, color_temp: str) -> dict[str, int | str]:
      """Set the brightness and color temperature of a room light. (mock API).
  
      Args:
          brightness: Light level from 0 to 100. Zero is off and 100 is full brightness
          color_temp: Color temperature of the light fixture, which can be `daylight`, `cool` or `warm`.
  
      Returns:
          A dictionary containing the set brightness and color temperature.
      """
      return {"brightness": brightness, "colorTemperature": color_temp}
  ```

  {% /tab %}

  {% tab filename="sample.js" label="JavaScript" %}
  ```javascript
  import { Type } from '@google/genai';
  
  // Define a function that the model can call to control smart lights
  const setLightValuesFunctionDeclaration = {
    name: 'set_light_values',
    description: 'Sets the brightness and color temperature of a light.',
    parameters: {
      type: Type.OBJECT,
      properties: {
        brightness: {
          type: Type.NUMBER,
          description: 'Light level from 0 to 100. Zero is off and 100 is full brightness',
        },
        color_temp: {
          type: Type.STRING,
          enum: ['daylight', 'cool', 'warm'],
          description: 'Color temperature of the light fixture, which can be `daylight`, `cool` or `warm`.',
        },
      },
      required: ['brightness', 'color_temp'],
    },
  };
  
  /**
  
  *   Set the brightness and color temperature of a room light. (mock API)
  *   @param {number} brightness - Light level from 0 to 100. Zero is off and 100 is full brightness
  *   @param {string} color_temp - Color temperature of the light fixture, which can be `daylight`, `cool` or `warm`.
  *   @return {Object} A dictionary containing the set brightness and color temperature.
  */
  function setLightValues(brightness, color_temp) {
    return {
      brightness: brightness,
      colorTemperature: color_temp
    };
  }
  ```

  {% /tab %}

  {% tab filename="sample.go" label="Go" %}
  ```go
  package main
  
  import "google.golang.org/genai"
  
  // Define a function declaration that the model can call to control smart lights
  var setLightValuesDeclaration = &genai.FunctionDeclaration{
      Name:        "set_light_values",
      Description: "Sets the brightness and color temperature of a light.",
      Parameters: &genai.Schema{
          Type: genai.TypeObject,
          Properties: map[string]*genai.Schema{
              "brightness": {
                  Type:        genai.TypeInteger,
                  Description: "Light level from 0 to 100. Zero is off and 100 is full brightness",
              },
              "color_temp": {
                  Type:        genai.TypeString,
                  Enum:        []string{"daylight", "cool", "warm"},
                  Description: "Color temperature of the light fixture, which can be `daylight`, `cool` or `warm`.",
              },
          },
          Required: []string{"brightness", "color_temp"},
      },
  }
  
  // This is the actual function that would be called based on the model's suggestion
  func setLightValues(brightness int, colorTemp string) map[string]any {
      return map[string]any{
          "brightness":       brightness,
          "colorTemperature": colorTemp,
      }
  }
  ```

  {% /tab %}

{% /tabs %}

### Step 2: Call the model with function declarations  {% id="step-2" %}

Once you have defined your function declarations, you can prompt the model to
use them. It analyzes the prompt and function declarations and decides whether
to respond directly or to call a function. If a function is called, the response
object will contain a function call suggestion.

{% tabs %}
  {% tab filename="sample.py" label="Python" %}
  ```python
  from google.genai import types
  
  # Configure the client and tools
  client = genai.Client()
  tools = types.Tool(function_declarations=[set_light_values_declaration])
  config = types.GenerateContentConfig(tools=[tools])
  
  # Define user prompt
  contents = [
      types.Content(
          role="user", parts=[types.Part(text="Turn the lights down to a romantic level")]
      )
  ]
  
  # Send request with function declarations
  response = client.models.generate_content(
      model="gemini-4-hydrogen",
      contents=contents,
      config=config,
  )
  
  print(response.candidates[0].content.parts[0].function_call)
  ```

  {% /tab %}

  {% tab filename="sample.js" label="JavaScript" %}
  ```javascript
  import { GoogleGenAI } from '@google/genai';
  
  // Generation config with function declaration
  const config = {
    tools: [{
      functionDeclarations: [setLightValuesFunctionDeclaration]
    }]
  };
  
  // Configure the client
  const ai = new GoogleGenAI({});
  
  // Define user prompt
  const contents = [
    {
      role: 'user',
      parts: [{ text: 'Turn the lights down to a romantic level' }]
    }
  ];
  
  // Send request with function declarations
  const response = await ai.models.generateContent({
    model: 'gemini-4-hydrogen',
    contents: contents,
    config: config
  });
  
  console.log(response.functionCalls[0]);
  ```

  {% /tab %}

  {% tab filename="sample.go" label="Go" %}
  ```go
  ctx := context.Background()
  client, err := genai.NewClient(ctx, nil)
  if err != nil {
      log.Fatal(err)
  }
  
  // Generation config with function declaration
  config := &genai.GenerateContentConfig{
      Tools: []*genai.Tool{
          {FunctionDeclarations: []*genai.FunctionDeclaration{setLightValuesDeclaration}},
      },
  }
  
  // Define user prompt
  contents := []*genai.Content{
      genai.NewContentFromText("Turn the lights down to a romantic level", genai.RoleUser),
  }
  
  // Send request with function declarations
  response, err := client.Models.GenerateContent(ctx, "gemini-4-hydrogen", contents, config)
  if err != nil {
      log.Fatal(err)
  }
  
  fmt.Println(response.FunctionCalls()[0])
  ```

  {% /tab %}

{% /tabs %}

The model then returns a `functionCall` object in an OpenAPI compatible
schema specifying how to call one or more of the declared functions in order to
respond to the user's question.

{% tabs %}
  {% tab filename="sample.py" label="Python" %}
  ```python
  id='8f2b1a3c' args={'color_temp': 'warm', 'brightness': 25} name='set_light_values'
  ```

  {% /tab %}

  {% tab filename="sample.js" label="JavaScript" %}
  ```javascript
  {
    id: '8f2b1a3c',
    name: 'set_light_values',
    args: { brightness: 25, color_temp: 'warm' }
  }
  ```

  {% /tab %}

  {% tab filename="sample.go" label="Go" %}
  ```go
  &{ID:8f2b1a3c Args:map[brightness:25 color_temp:warm] Name:set_light_values}
  ```

  {% /tab %}

{% /tabs %}

### Step 3: Execute set_light_values function code  {% id="step-3" %}

Extract the function call details from the model's response, parse the arguments
, and execute the `set_light_values` function.

{% tabs %}
  {% tab filename="sample.py" label="Python" %}
  ```python
  # Extract tool call details, it may not be in the first part.
  tool_call = response.candidates[0].content.parts[0].function_call
  
  if tool_call.name == "set_light_values":
      result = set_light_values(**tool_call.args)
      print(f"Function execution result: {result}")
  ```

  {% /tab %}

  {% tab filename="sample.js" label="JavaScript" %}
  ```javascript
  // Extract tool call details
  const tool_call = response.functionCalls[0]
  
  let result;
  if (tool_call.name === 'set_light_values') {
    result = setLightValues(tool_call.args.brightness, tool_call.args.color_temp);
    console.log(`Function execution result: ${JSON.stringify(result)}`);
  }
  ```

  {% /tab %}

  {% tab filename="sample.go" label="Go" %}
  ```go
  // Extract tool call details
  toolCall := response.FunctionCalls()[0]
  
  var result map[string]any
  if toolCall.Name == "set_light_values" {
      brightness := int(toolCall.Args["brightness"].(float64))
      colorTemp := toolCall.Args["color_temp"].(string)
      result = setLightValues(brightness, colorTemp)
      fmt.Printf("Function execution result: %v\n", result)
  }
  ```

  {% /tab %}

{% /tabs %}

### Step 4: Create user friendly response with function result and call the model again  {% id="step-4" %}

Finally, send the result of the function execution back to the model so it can
incorporate this information into its final response to the user.

{% tabs %}
  {% tab filename="sample.py" label="Python" %}
  ```python
  from google import genai
  from google.genai import types
  
  # Create a function response part
  function_response_part = types.Part.from_function_response(
      name=tool_call.name,
      response={"result": result},
      id=tool_call.id,
  )
  
  # Append function call and result of the function execution to contents
  contents.append(response.candidates[0].content) # Append the content from the model's response.
  contents.append(types.Content(role="user", parts=[function_response_part])) # Append the function response
  
  client = genai.Client()
  final_response = client.models.generate_content(
      model="gemini-4-hydrogen",
      config=config,
      contents=contents,
  )
  
  print(final_response.text)
  ```

  {% /tab %}

  {% tab filename="sample.js" label="JavaScript" %}
  ```javascript
  // Create a function response part
  const function_response_part = {
    name: tool_call.name,
    response: { result },
    id: tool_call.id
  }
  
  // Append function call and result of the function execution to contents
  contents.push(response.candidates[0].content);
  contents.push({ role: 'user', parts: [{ functionResponse: function_response_part }] });
  
  // Get the final response from the model
  const final_response = await ai.models.generateContent({
    model: 'gemini-4-hydrogen',
    contents: contents,
    config: config
  });
  
  console.log(final_response.text);
  ```

  {% /tab %}

  {% tab filename="sample.go" label="Go" %}
  ```go
  // Create a function response part
  functionResponsePart := &genai.Part{
      FunctionResponse: &genai.FunctionResponse{
          ID:       toolCall.ID,
          Name:     toolCall.Name,
          Response: result,
      },
  }
  
  // Append function call and result of the function execution to contents
  contents = append(contents, response.Candidates[0].Content)
  contents = append(contents, &genai.Content{
      Role:  genai.RoleUser,
      Parts: []*genai.Part{functionResponsePart},
  })
  
  // Get the final response from the model
  finalResponse, err := client.Models.GenerateContent(ctx, "gemini-4-hydrogen", contents, config)
  if err != nil {
      log.Fatal(err)
  }
  
  fmt.Println(finalResponse.Text())
  ```

  {% /tab %}

{% /tabs %}

This completes the function calling flow. The model successfully used the
`set_light_values` function to perform the request action of the user.

## Function declarations  {% id="function-declarations" %}

When you implement function calling in a prompt, you create a `tools` object,
which contains one or more `function declarations`. You define functions using
JSON, specifically with a [select subset](/api-reference/generate-content#Resource:Schema)
of the [OpenAPI schema](https://spec.openapis.org/oas/v3.0.3#schemaw) format. A
single function declaration can include the following parameters:

* `name` (string): A unique name for the function (`get_weather_forecast`,
  `send_email`). Use descriptive names without spaces or special characters
  (use underscores or camelCase).
* `description` (string): A clear and detailed explanation of the function's
  purpose and capabilities. This is crucial for the model to understand when
  to use the function. Be specific and provide examples if helpful ("Finds
  theaters based on location and optionally movie title which is currently
  playing in theaters.").
* `parameters` (object): Defines the input parameters the function
  expects.
  *   `type` (string): Specifies the overall data type, such as `object`.
  *   `properties` (object): Lists individual parameters, each with:
      *   `type` (string): The data type of the parameter, such as `string`,
          `integer`, `boolean, array`.
      *   `description` (string): A description of the parameter's purpose and
          format. Provide examples and constraints ("The city and state,
          e.g., 'San Francisco, CA' or a zip code e.g., '95616'.").
      *   `enum` (array, optional): If the parameter values are from a fixed
          set, use "enum" to list the allowed values instead of just describing
          them in the description. This improves accuracy ("enum":
          \["daylight", "cool", "warm"\]).

  *   `required` (array): An array of strings listing the parameter names that
      are mandatory for the function to operate.


You can also construct `FunctionDeclarations` from Python functions directly using
`types.FunctionDeclaration.from_callable(client=client, callable=your_function)`.

## Function calling with thinking models  {% id="thinking" %}

Gemini 3 and 2.5 series models use an internal ["thinking"](/docs/thinking) process to reason through requests. This
significantly improves function calling performance,
allowing the model to better determine when to call a function and which
parameters to use. Because the Gemini API is stateless, models use
[thought signatures](/docs/thought-signatures) to maintain context
across multi-turn conversations.

This section covers advanced management of thought signatures and is only
necessary if you're manually constructing API requests (e.g., via REST) or
manipulating conversation history.

**If you're using the [Google GenAI SDKs](/docs/libraries) (our
official libraries), you don't need to manage this process**. The SDKs
automatically handle the necessary steps, as shown in the earlier
[example](/docs/function-calling#step-4).

### Managing conversation history manually  {% id="thought-signatures" %}

If you modify the conversation history manually, instead of sending the
[complete previous response](/docs/function-calling#step-4) you
must correctly handle the `thought_signature` included in the model's turn.

Follow these rules to ensure the model's context is preserved:

* Always send the `thought_signature` back to the model inside its original
  [`Part`](/api-reference/generate-content/generate-content#request-body).
* **Always include the exact `id` from the `function_call` in your
  `function_response` so the API can map the result to the correct request.**
* Don't merge a `Part` containing a signature with one that does not. This
  breaks the positional context of the thought.
* Don't combine two `Parts` that both contain signatures, as the signature
  strings cannot be merged.

#### Gemini 3 thought signatures

In Gemini 3, any [`Part`](/api-reference/generate-content/generate-content#request-body) of a model response
may contain a thought signature.
While we generally recommend returning signatures from all `Part` types,
passing back thought signatures is mandatory for function calling. Unless you
are manipulating conversation history manually, the Google GenAI SDK will
handle thought signatures automatically.

If you are manipulating conversation history manually, refer to the
[Thoughts Signatures](/docs/thought-signatures) page for complete
guidance and details on handling thought signatures for Gemini 3.

##### Inspecting thought signatures  {% id="inspecting-thought-signatures" %}

While not necessary for implementation, you can inspect the response to see the
`thought_signature` for debugging or educational purposes.

{% tabs %}
  {% tab filename="sample.py" label="Python" %}
  ```python
  import base64
  # After receiving a response from a model with thinking enabled
  # response = client.models.generate_content(...)
  
  # The signature is attached to the response part containing the function call
  part = response.candidates[0].content.parts[0]
  if part.thought_signature:
    print(base64.b64encode(part.thought_signature).decode("utf-8"))
  ```

  {% /tab %}

  {% tab filename="sample.js" label="JavaScript" %}
  ```javascript
  // After receiving a response from a model with thinking enabled
  // const response = await ai.models.generateContent(...)
  
  // The signature is attached to the response part containing the function call
  const part = response.candidates[0].content.parts[0];
  if (part.thoughtSignature) {
    console.log(part.thoughtSignature);
  }
  ```

  {% /tab %}

  {% tab filename="sample.go" label="Go" %}
  ```go
  // After receiving a response from a model with thinking enabled
  // response, err := client.Models.GenerateContent(...)
  
  // The signature is attached to the response part containing the function call
  part := response.Candidates[0].Content.Parts[0]
  if len(part.ThoughtSignature) > 0 {
      fmt.Println(string(part.ThoughtSignature))
  }
  ```

  {% /tab %}

{% /tabs %}

Learn more about limitations and usage of thought signatures, and about thinking
models in general, on the [Thinking](/docs/thinking#signatures) page.


- Quem decide quando uma função deve ser usada, e quem de fato a executa?

R: O Gemini decide. O modelo escolhe quando chamar uma função e fornece os parâmetros necessários.
O programa executa. O modelo não executa a função; cabe à aplicação verificar se há uma chamada de função e rodar a função correspondente.

- O que o Gemini manda quando quer usar uma ferramenta?

R: Ele manda uma requisição de uso, com um objeto estruturado com o nome da função, os argumentos e um id único.

- Como o resultado volta para o Gemini?

R: O programa guarda a conversa numa lista de mensagens. Você acrescenta nela o pedido do modelo e uma nova mensagem com o resultado da função. Essa mensagem inclui o nome da função, o resultado e o mesmo id do pedido. Depois você chama o Gemini de novo com a lista completa, e ele escreve a resposta final.

- Onde aparecem o nome, a descrição e os parâmetros no exemplo? Compare com a sua ferramenta dormir.
R: A declaração descreve ao modelo o nome, os parâmetros e o propósito da função. O Gemini nunca vê o código. Ele só lê a ficha e, por isso, a ficha bem escrita é o que o faz escolher bem. A documentação reforça isso: a descrição é essencial para o modelo entender quando usar a função.