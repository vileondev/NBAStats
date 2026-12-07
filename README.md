# NBAStats

## Deploy na Vercel

O projeto usa Flask e é servido pela função Python em `api/index.py`. Para publicar:

1. Importe este repositório no painel da Vercel e mantenha a raiz do projeto como diretório raiz.
2. A Vercel detecta o runtime Python e instala as dependências de `requirements.txt`.
3. Faça o deploy. A rota `/` renderiza o relatório e `/static/...` serve o CSS e os gráficos.

O CSV e os seis gráficos PNG usados pela página estão versionados no repositório e incluídos na função. Como o filesystem das funções Vercel não é persistente, o relatório não regenera os gráficos em produção; ao atualizar o dataset, gere os gráficos localmente com `python app.py` e envie os PNGs atualizados junto com a alteração.

## Execução local

```bash
pip install -r requirements.txt
python app.py
```

Abra `http://127.0.0.1:5000`.
