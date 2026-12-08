"""
Ferramenta de busca na web para agentes LangChain, usando Tavily.

Busca na web e devolve o conteúdo completo (em Markdown) das páginas
encontradas, pronto para um agente de IA usar como contexto.

Instalação:
    pip install -r requirements.txt

Configuração:
    export TAVILY_API_KEY="sua-chave-tavily"

Uso como ferramenta de agente: importe `tavily_search` e passe na lista
de tools do seu agente LangChain.

Uso direto (teste rápido):
    python3 busca_web_tavily.py "sua pergunta aqui"
"""

import os
import sys

import httpx
from markdownify import markdownify
from tavily import TavilyClient
from langchain_core.tools import tool

MAX_CHARS_POR_PAGINA = 8000

_client: TavilyClient | None = None


def get_client() -> TavilyClient:
    """Cria o cliente Tavily na primeira utilização (e não na importação).

    Assim, importar este módulo nunca quebra: o erro por falta de chave
    só aparece quando a busca é realmente chamada, com mensagem clara.
    """
    global _client
    if _client is None:
        api_key = os.environ.get("TAVILY_API_KEY")
        if not api_key:
            raise RuntimeError(
                "Variável de ambiente TAVILY_API_KEY não definida. "
                'Defina com: export TAVILY_API_KEY="sua-chave-tavily"'
            )
        _client = TavilyClient(api_key=api_key)
    return _client


def fetch_webpage_content(url: str, timeout: float = 10.0,
                          max_chars: int = MAX_CHARS_POR_PAGINA) -> str:
    """Captura o conteúdo da página e converte para Markdown (limitado)."""
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    try:
        # follow_redirects: sem isso, páginas que redirecionam voltam vazias/erro
        response = httpx.get(url, headers=headers, timeout=timeout,
                             follow_redirects=True)
        response.raise_for_status()
        texto = markdownify(response.text)
        if len(texto) > max_chars:
            texto = texto[:max_chars] + "\n\n[... conteúdo truncado ...]"
        return texto
    except Exception as e:
        return f"Erro ao capturar {url}: {e}"


@tool
def tavily_search(query: str, max_results: int = 3) -> str:
    """Busca na web e retorna o conteúdo completo das páginas"""
    search_results = get_client().search(query, max_results=max_results)
    result_texts = []
    for result in search_results.get("results", []):
        url = result["url"]
        title = result["title"]
        content = fetch_webpage_content(url)  # Captura o texto completo da página
        result_texts.append(f"## {title}\n**URL:** {url}\n\n{content}\n---")
    if not result_texts:
        return f"Nenhum resultado encontrado para: {query}"
    return f"Encontrados {len(result_texts)} resultados:\n\n" + "\n".join(result_texts)


if __name__ == "__main__":
    pergunta = " ".join(sys.argv[1:]) or "O que é a API Tavily?"
    print(tavily_search.invoke({"query": pergunta}))
