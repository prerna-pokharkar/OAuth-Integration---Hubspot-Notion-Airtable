from fastapi import FastAPI

app = FastAPI()

@app.get('/')
def read_root():
    return {'test': 'working'}

@app.post('/test')
def test_post():
    return {'test': 'post working'}
