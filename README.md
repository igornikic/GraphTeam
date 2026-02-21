Full Backend setup \
cd backen \
python -m venv ven \
Windows: venv\Scripts\activate | Linux: source venv/bin/activate \
pip install -r requirements.txt \
python db/seeder.py \
uvicorn main:app --reload \

Frontend setup \
cd frontend \
npm install \
npm run dev \

Just Seeder \
cd backend \
python db/seeder.py \
