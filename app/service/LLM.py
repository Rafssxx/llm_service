from langchain_core.prompts import ChatPromptTemplate, HumanMessagePromptTemplate, SystemMessagePromptTemplate
from langchain_ollama.llms import OllamaLLM
from app.service.vector import retriever
import json

class LLM:
    def __init__(self, modelo, system_prompt):
        self.model_text = modelo
        self.system_prompt = system_prompt

    def define_model(self):
        return OllamaLLM(model=self.model_text)
    
    def send_prompt(self, user_input):
        human_template = """
        Documentos da ontologia:
        {reviews}

        Descrição natural do indivíduo:
        {question}

        Gere o JSON da instância no formato exato especificado.
        """

        # Usa o system_prompt definido
        system_message = SystemMessagePromptTemplate.from_template(self.system_prompt)
        human_message = HumanMessagePromptTemplate.from_template(human_template)

        prompt = ChatPromptTemplate(messages=[system_message, human_message])
        chain = prompt | self.define_model()
        
        # ✅ Recupera documentos relevantes (nova forma)
        onto_docs = retriever.invoke(user_input)
        docs_text = "\n".join([doc.page_content for doc in onto_docs])

        # Invoca o modelo
        result = chain.invoke({"reviews": docs_text, "question": user_input})
          
        try:
            json_result = json.loads(result)
            print(json.dumps(json_result, indent=2, ensure_ascii=False))
        except json.JSONDecodeError:
            print("⚠️ Resposta não estruturada corretamente:")
            print(result)
