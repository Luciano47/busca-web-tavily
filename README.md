# 🔎 Busca na Web com Tavily — Ferramenta para Agentes LangChain

Ferramenta (`@tool`) de busca na web para agentes LangChain: busca com a API Tavily e devolve o conteúdo completo das páginas encontradas, convertido para Markdown e pronto pro agente usar como contexto.

## Instalação e configuração

```bash
pip install -r requirements.txt
export TAVILY_API_KEY="sua-chave-tavily"
```

## Uso

Como ferramenta de agente: importe `tavily_search` e inclua na lista de `tools` do seu agente.

Teste rápido pelo terminal:

```bash
python3 busca_web_tavily.py "sua pergunta aqui"
```

## Correções nesta versão

- **Importar o arquivo quebrava sem a chave:** o cliente Tavily era criado na hora da importação lendo `os.environ["TAVILY_API_KEY"]` — qualquer import sem a variável definida derrubava o programa com um `KeyError` seco. Agora o cliente é criado na primeira busca, com mensagem clara de como configurar a chave
- **Páginas com redirecionamento voltavam vazias/erro:** a captura não seguia redirects. Corrigido com `follow_redirects=True`
- **Página gigante estourava o contexto do agente:** o conteúdo completo era devolvido sem limite. Agora cada página é truncada em 8.000 caracteres
- Import da ferramenta atualizado pro caminho atual (`langchain_core.tools`, em vez do `langchain.tools`, descontinuado)
- Resposta da busca sem a chave `results` não quebra mais; busca vazia retorna mensagem própria
- Adicionados `requirements.txt` e um modo de teste pelo terminal
- Arquivo renomeado de `deepseek_python_20261205_88104c.py` para `busca_web_tavily.py`

## Estrutura

- `busca_web_tavily.py` — ferramenta completa (`get_client`, `fetch_webpage_content`, `tavily_search`)
- `requirements.txt` — dependências (httpx, markdownify, tavily-python, langchain-core)
