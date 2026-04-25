from fastapi import FastAPI, HTTPException, Path

app = FastAPI()

@app.get("/")
async def root():
    return {"mensage": "Hello World!"}

@app.get("/burguer/{qtd_burguer}")
async def burguer(qtd_burguer: int = Path(gt=0, description="Hamburguer quantity")):
    return {
            "burguer": "Tome seus hamburguers",
            "quantidade": qtd_burguer
            }

