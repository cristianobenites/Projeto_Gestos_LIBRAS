# Como rodar o projeto

Requisitos: 
Node instalado e python12 ou menor
Se na hora de rodar o `pip install -r requirement.txt` do service model e der uma falha referente ao MidiaPipe, pode ser a versao do pyton que vc esta usando


## Chat service

```
cd src/backend/chatbot_service
python -m venv venv
source venv/Scripts/activate
pip install -r requirement.txt
uvicorn main:app --port 8000
```

## service Model

```
cd src/backend/service_model
python -m venv venv
source venv/Scripts/activate
pip install -r requirement.txt
uvicorn main:app --port 8080
```
## Frontend

```
cd src/frontend/librasFrontend
npm install
npm run dev
```