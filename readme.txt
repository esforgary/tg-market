---------------------------------------

Запустить фронтенд:

cd TgApp/frontend 
npm run dev

---------------------------------------

Запустить бекенд:

cd TgBot
source venv/bin/activate 
python -m uvicorn main:app --reload 

---------------------------------------

Запустить бота:

cd TgBot
source venv/bin/activate 
python -m app.bot 

---------------------------------------