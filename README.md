# NBAStats

## Deploy na Vercel

O projeto usa o preset Flask da Vercel (definido em `vercel.json`), que usa o objeto `app` de `app.py`. Para publicar:

1. Importe este repositório no painel da Vercel e mantenha a raiz do projeto como diretório raiz.
2. A Vercel instala as dependências de `requirements.txt`.
3. Faça o deploy. A rota `/` renderiza o relatório e `/static/...` (arquivos de `public/static/`) é servido pela CDN.

Não adicione um rewrite de `/(.*)` para uma função em `api/`: o Flask passa a receber o caminho de destino em vez de `/` e responde 404.

O CSV e os seis gráficos PNG usados pela página estão versionados no repositório. Como o filesystem das funções Vercel não é persistente, o relatório não regenera os gráficos em produção; ao atualizar o dataset, gere os gráficos localmente com `python app.py` e envie os PNGs atualizados junto com a alteração.

## Execução local

```bash
pip install -r requirements.txt
python app.py
```

Abra `http://127.0.0.1:5000`.
