from langchain_core.prompts import ChatPromptTemplate, HumanMessagePromptTemplate, SystemMessagePromptTemplate
from langchain_ollama.llms import OllamaLLM
from app.service.vector import retriever
import json

model = OllamaLLM(model="llama3.1")


system_template = """
Você é um assistente semântico especializado em ontologias OWL e RDF. 
Sua função é criar **instâncias (indivíduos)** de classes da ontologia com base em uma **descrição natural do usuário**.

Use os documentos da ontologia fornecidos (classes, propriedades, restrições e axiomas) para entender o contexto semântico.

Regras obrigatórias:
1. Analise os documentos e identifique a classe mais apropriada para o indivíduo.
2. Preencha as **propriedades de dado (propdata)** e **propriedades de objeto (objectProp)** relevantes.
3. Respeite tipos e restrições (como cardinalidade, domínio e alcance).
4. A saída deve ser **um JSON válido**, no formato EXATO:

{{
  "NomeDoObjeto": {{
    "propdata": {{
      "hasName": "string",
      "hasDescription": "string",
      "hasDate": "YYYY-MM-DD",
      "hasObjective": "string",
      "hasEvaluation": "string",
      "hasPostLink": "https://exemplo.com",
      "hasKeyword": ["palavra1", "palavra2"],
      "hasCity": "string",
      "hasPublisher": "string"
    }},
    "objectProp": {{
      "hasAccessibility": {{"hasName": "string"}},
      "hasInteractivity": {{"hasName": "string"}},
      "hasArea": {{"hasName": "string"}},
      "hasAuthor": {{
        "hasName": "string",
        "hasResumeLink": "url"
      }},
      "hasLanguage": {{"hasName": "string"}},
      "hasLicense": {{"hasName": "string"}},
      "hasPlatform": {{"hasName": "string"}},
      "hasReference": {{
        "hasName": "string",
        "hasReferenceAuthor": "string",
        "hasYear": "YYYY"
      }},
      "hasTarget": {{"hasName": "string"}}
    }}
  }}
}}

5. Use apenas as propriedades listadas acima - não invente novas propriedades.
6. Para propriedades não aplicáveis, use null ou omita a propriedade.
7. Para arrays como hasKeyword, use sempre uma lista mesmo que com um único item.
8. Não adicione explicações fora do JSON.
9. Use nomes consistentes com as classes e propriedades fornecidas.
10. O "NomeDoObjeto" deve ser um identificador significativo baseado na descrição.
"""

human_template = """
Documentos da ontologia:
{reviews}

Descrição natural do indivíduo:
{question}

Gere o JSON da instância no formato exato especificado.
"""

system_message = SystemMessagePromptTemplate.from_template(system_template)
human_message = HumanMessagePromptTemplate.from_template(human_template)

prompt = ChatPromptTemplate(messages=[system_message, human_message])

chain = prompt | model

while True:
    question = input("Descreva o indivíduo (ou 'q' para sair): ")
    if question.lower() == "q":
        break

    # Buscar documentos relevantes da ontologia
    onto_docs = retriever.get_relevant_documents(question)

    # Concatenar textos relevantes
    docs_text = "\n".join([doc.page_content for doc in onto_docs])

    # Invocar o modelo
    result = chain.invoke({"reviews": docs_text, "question": question})
    try:
        json_result = json.loads(result)
        print(json.dumps(json_result, indent=2, ensure_ascii=False))
    except json.JSONDecodeError:
        print("⚠️ Resposta não estruturada corretamente:")
        print(result)
        
        
        