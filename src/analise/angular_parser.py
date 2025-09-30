import os
import json
import subprocess
import re

def run_js_parser(js_code):
    """Executa o script Node.js para parsear o código JavaScript."""
    parser_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'scripts', 'parser_js.js')
    
    temp_js_path = 'temp_js_code.js'
    with open(temp_js_path, 'w') as f:
        f.write(js_code)
    
    try:
        result = subprocess.run(
            ['node', parser_path, temp_js_path],
            capture_output=True, text=True, check=True
        )
        return json.loads(result.stdout)
    except (subprocess.CalledProcessError, json.JSONDecodeError) as e:
        print(f"Erro ao parsear o código JavaScript com Node.js: {e}")
        return None
    finally:
        os.remove(temp_js_path)


def extract_angular_info(ast):
    """Navega pela AST para extrair informações de estado, métodos e serviços injetados."""
    component_info = {
        "estado_inicial": [],
        "metodos": [],
    }

    if not ast:
        return component_info

    # Lógica para percorrer a AST e extrair informações
    for node in ast.get('program', {}).get('body', []):
        if node['type'] == 'ExportNamedDeclaration':
            declaration = node.get('declaration', {})
            if declaration.get('type') == 'ClassDeclaration':
                for method in declaration.get('body', {}).get('body', []):
                    # Extrai os nomes dos métodos da classe
                    if method.get('kind') == 'method' and method.get('key', {}).get('type') == 'Identifier':
                        component_info['metodos'].append(method['key']['name'])
                        
                    # Analisa o construtor para encontrar o estado inicial
                    if method.get('kind') == 'constructor':
                        for expression in method.get('body', {}).get('body', []):
                            if expression['type'] == 'ExpressionStatement':
                                expr = expression['expression']
                                if expr['type'] == 'AssignmentExpression':
                                    if expr.get('left', {}).get('object', {}).get('type') == 'ThisExpression':
                                        # Captura o nome da variável de estado
                                        state_var = expr['left']['property']['name']
                                        component_info['estado_inicial'].append(state_var)
    
    # Remove métodos da lista de estado inicial (que podem ser capturados por engano)
    component_info['estado_inicial'] = [item for item in component_info['estado_inicial'] if item not in component_info['metodos']]
    
    return component_info

def analisar_js(js_code):
    """Análise do código JavaScript."""
    # Extrai os serviços injetados
    injected_services = []
    match = re.search(r'constructor\((.*?)\)', js_code)
    if match:
        services_string = match.group(1)
        injected_services = [s.strip() for s in services_string.replace('\n', '').split(',') if s.strip()]

    # Limpa o construtor para a análise da AST
    if injected_services:
        js_code = js_code.replace(f'constructor({match.group(1)})', 'constructor()')

    ast = run_js_parser(js_code)
    if not ast:
        return None
    
    resumo = extract_angular_info(ast)
    resumo['servicos_injetados'] = injected_services
    
    return resumo