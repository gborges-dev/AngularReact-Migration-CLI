# src/analise/html_parser.py

from bs4 import BeautifulSoup
import re

def analisar_html(html_code):
    """
    Analisa o código HTML de uma view AngularJs para extrair
    diretivas, bindings e eventos.
    
    Args:
        html_code (str): O código-fonte HTML da view.

    Returns:
        dict: Um dicionário com o resumo da análise do HTML.
    """
    # Cria uma instância do BeautifulSoup para fazer o parsing do HTML
    soup = BeautifulSoup(html_code, 'html.parser')

    # Dicionário para armazenar o resultado da análise
    resumo_html = {
        'diretivas_de_fluxo': [],
        'eventos_de_interacao': [],
        'bindings_de_dados': []
    }

    # --- 1. Extração de Diretivas de Fluxo e Condicionais ---
    # Busca por atributos como ng-if, ng-show, ng-hide, ng-repeat
    
    # Exemplo: Encontrando ng-if
    for tag in soup.find_all(attrs={'ng-if': True}):
        resumo_html['diretivas_de_fluxo'].append({
            'tipo': 'ng-if',
            'expressao': tag['ng-if'],
            'elemento': tag.name
        })

    # Exemplo: Encontrando ng-repeat
    for tag in soup.find_all(attrs={'ng-repeat': True}):
        # A regex captura a variável de iteração (ex: 'modulo' em 'modulo in vm.modulos')
        match = re.search(r'^\s*(\w+)\s+in\s+.*$', tag['ng-repeat'])
        item = match.group(1) if match else 'item_desconhecido'

        resumo_html['diretivas_de_fluxo'].append({
            'tipo': 'ng-repeat',
            'expressao': tag['ng-repeat'],
            'elemento': tag.name,
            'variavel_de_iteracao': item
        })
    
    # Você pode adicionar mais buscas para `ng-show`, `ng-hide` etc.
    # ...

    # --- 2. Extração de Eventos de Interação ---
    # Busca por atributos como ng-click, ng-submit
    for tag in soup.find_all(attrs={'ng-click': True}):
        # A regex captura o nome da função e os argumentos
        match = re.search(r'vm\.(.*?)\((.*)\)', tag['ng-click'])
        if match:
            resumo_html['eventos_de_interacao'].append({
                'tipo': 'ng-click',
                'funcao': match.group(1),
                'parametros': [p.strip() for p in match.group(2).split(',')] if match.group(2) else [],
                'elemento': tag.name
            })

    # Exemplo: Encontrando ng-submit
    for tag in soup.find_all(attrs={'ng-submit': True}):
        resumo_html['eventos_de_interacao'].append({
            'tipo': 'ng-submit',
            'funcao': tag['ng-submit'].replace('vm.', ''),
            'elemento': tag.name
        })

    # --- 3. Extração de Bindings de Dados (Two-way e One-way) ---
    # Busca por atributos como ng-model, {{ }}, ng-bind
    for tag in soup.find_all(attrs={'ng-model': True}):
        resumo_html['bindings_de_dados'].append({
            'tipo': 'ng-model',
            'variavel': tag['ng-model'],
            'elemento': tag.name
        })

    # Exemplo: Encontrando expressões {{ }}
    # Esta parte é mais complexa e pode exigir uma análise de texto mais detalhada
    # ...

    return resumo_html

if __name__ == '__main__':
    # Exemplo de uso
    html_de_exemplo = """
    <div ng-if="vm.sugestaoEnviada" ng-click="vm.close()">
        <span>{{vm.mensagem}}</span>
        <div ng-repeat="item in vm.lista">...</div>
        <form ng-submit="vm.enviarDados()">
            <input ng-model="vm.usuario.nome">
        </form>
    </div>
    """
    analise = analisar_html(html_de_exemplo)
    print(analise)