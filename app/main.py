from fastapi import FastAPI
from app.service.LLM import LLM
from app.utils.utils import system_propmt  # Certifique-se que está importando certo

app = FastAPI()

@app.post("/sendMessage/{user_prompt}")
def send_message(user_prompt: str):
    llm = LLM("llama3.1", system_prompt=system_propmt)
    llm.send_prompt(user_prompt)
    return {"status": "OK"}
