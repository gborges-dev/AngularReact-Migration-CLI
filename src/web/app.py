from flask import Flask, render_template, request, jsonify
import os
import sys
import re
import json # Necessário para o debug

from bs4 import BeautifulSoup

# Adiciona o diretório raiz do projeto ao path para importar os módulos
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Importa as funções de análise dos módulos
from analise.angular_parser import analisar_js
from analise.html_parser import analisar_html

app = Flask(__name__)

# --- Rota Principal (Interface) ---
@app.route('/')
def index():
    return render_template('index.html')

# --- Rota de Análise (API) ---
@app.route('/analisar', methods=['POST'])
def analisar_codigo():
    html_code = request.json.get('html_code', '')
    js_code = request.json.get('js_code', '')
    
    if not html_code and not js_code:
        return jsonify({'erro': 'Por favor, forneça o código HTML, JavaScript, ou ambos.'}), 400

    # Inicializa as variáveis de resumo
    resumo_html = {}
    resumo_js = {}

    # 1. Análise do HTML
    if html_code:
        resumo_html = analisar_html(html_code)

    # 2. Análise do JavaScript
    if js_code:
        # A função analisar_js lida com a limpeza do construtor e o parsing da AST
        resumo_js = analisar_js(js_code)
        if not resumo_js:
            # Caso o parser do Node.js falhe mesmo com o pré-processamento
            return jsonify({'sucesso': False, 'erro': 'Erro ao analisar o código JavaScript. Verifique se a sintaxe está completa.'})

    # 3. Consolidação e Formatação
    resumo_completo = {
        'resumo_js': resumo_js,
        'resumo_html': resumo_html
    }

    # LINHA DE DEBUG: Imprime o resumo no console do servidor para inspeção
    print("RESUMO COMPLETO PARA DEBUG:", json.dumps(resumo_completo, indent=2)) 

    # Converta para o formato de checklist do Notion
    texto_checklist = formatar_para_checklist(resumo_completo)

    return jsonify({'sucesso': True, 'resumo_texto': texto_checklist})


# --- Função de Formatação para Checklist ---
def formatar_para_checklist(resumo):
    """
    Formata o resumo da análise em uma string de checklist Markdown,
    agrupando informações importantes e adicionando um resumo final.
    """
    if not resumo:
        return "Nenhum dado para migrar foi encontrado."

    texto_checklist = "## 📋 Checklist de Migração Crítica (AngularJs -> React)\n\n"
    checklist_vazia = True
    
    # Mapeamento Específico para Componentes da sua biblioteca: nextfitapps/sistema-academia
    COMPONENTE_MAP = {
        'md-button': 'SistemaButton',
        'md-dialog': 'SistemaModal',
        'select': 'SistemaSelect',
        'textarea': 'SistemaTextarea',
    }
    def map_tag(tag_name):
        return COMPONENTE_MAP.get(tag_name, tag_name.capitalize())

    # -----------------------------------------------------------
    # 1. SEÇÃO DE LÓGICA (CONTROLLER)
    # -----------------------------------------------------------
    servicos = resumo.get('resumo_js', {}).get('servicos_injetados', [])
    metodos_filtrados = [m for m in resumo.get('resumo_js', {}).get('metodos', []) if m != 'constructor']
    estado = resumo.get('resumo_js', {}).get('estado_inicial', [])

    if servicos or metodos_filtrados or estado:
        texto_checklist += "### 🛠️ Controller / Lógica de Negócio (JS)\n\n"

        # Serviços Injetados
        if servicos:
            texto_checklist += "#### 1. Serviços e Dependências:\n"
            texto_checklist += "Substituir os serviços injetados por Hooks ou Context API.\n"
            for item in servicos:
                texto_checklist += f"- [ ] `{item}`. `// Substituir por hook customizado ou utilitário.`\n"
            texto_checklist += "\n"
            checklist_vazia = False

        # Estado Inicial
        if estado:
            texto_checklist += "#### 2. Estado Inicial:\n"
            texto_checklist += "Declarar estas variáveis como estado no componente React (usando `useState`).\n"
            for item in estado:
                texto_checklist += f"- [ ] Estado: `{item}`. `// Mover para useState()`\n"
            texto_checklist += "\n"
            checklist_vazia = False

        # Métodos (Ações do Controller)
        if metodos_filtrados:
            texto_checklist += "#### 3. Métodos Críticos do Controller:\n"
            texto_checklist += "Migrar estes métodos para funções do componente React. Atenção à lógica assíncrona (`$save().then()`).\n"
            for item in metodos_filtrados:
                funcao_nome = item
                sugestao_codigo = f"""
```jsx
// Exemplo de função assíncrona no React:
const {funcao_nome} = async () => {{
  // Lógica do {funcao_nome} aqui...
}};
```
"""
                texto_checklist += f"- [ ] Método: `{item}`. `// Mover para função React.`\n"
                texto_checklist += sugestao_codigo
                texto_checklist += "\n"
            checklist_vazia = False


    # -----------------------------------------------------------
    # 2. SEÇÃO DE VIEW (HTML)
    # -----------------------------------------------------------
    if resumo.get('resumo_html'):
        html_data = resumo['resumo_html']
        
        # Cria um conjunto único de todas as ações no HTML
        acoes_criticas = {}
        
        # 2.1. Bindings de Dados (ng-model)
        for item in html_data.get('bindings_de_dados', []):
            expressao = item.get('expressao', '[EXPRESSÃO AUSENTE]')
            elemento = item.get('elemento', 'input')
            react_tag = map_tag(elemento)
            
            sugestao_codigo = f"""
```jsx
// Exemplo de uso do componente da NPM Lib:
const [modulo, setModulo] = useState(estadoInicial);
// ...
< {react_tag}
  value={{expressao.replace('vm.', '')}}
  onChange={{ (e) => setModulo(e.target.value) }}
/>
```
"""
            acoes_criticas[f"BINDING:{expressao}"] = {
                'tipo': 'ng-model',
                'expressao': expressao,
                'detalhe': f"Mover `{expressao}` para o estado local e usar o componente `{react_tag}` com binding de dois-caminhos.",
                'codigo': sugestao_codigo
            }

        # 2.2. Ações e Eventos (ng-click, ng-submit)
        for item in html_data.get('eventos_de_interacao', []):
            expressao = item.get('expressao', '[EXPRESSÃO AUSENTE]')
            elemento = item.get('elemento', 'button')
            react_tag = map_tag(elemento)
            
            # Tenta extrair o nome da função (ex: vm.close() -> close)
            match_func = re.match(r'vm\.(\w+)\(?(.*)\)?', expressao)
            funcao_nome = match_func.group(1) if match_func else 'handleAction'
            
            sugestao_codigo = f"""
```jsx
// No componente React:
const on{funcao_nome.capitalize()} = () => {{ /* lógica */ }};
// ...
< {react_tag} onClick={{on{funcao_nome.capitalize()}}} >
  Ação
</ {react_tag}>
```
"""
            acoes_criticas[f"EVENTO:{expressao}"] = {
                'tipo': item.get('tipo', 'EVENTO'),
                'expressao': expressao,
                'detalhe': f"Substituir `{expressao}` por um handler React (`onClick`/`onSubmit`). Componente usado: `{react_tag}`.",
                'codigo': sugestao_codigo
            }

        # 2.3. Lógica Condicional (ng-if, ng-repeat)
        for item in html_data.get('diretivas_de_fluxo', []):
            expressao = item.get('expressao', '[EXPRESSÃO AUSENTE]')
            tipo = item.get('tipo', 'DIRETIVA')
            
            if tipo == 'ng-if':
                # Remove 'vm.' para a sugestão de código React
                react_condition = expressao.replace('vm.', '') 
                
                sugestao_codigo = f"""
```jsx
{{ {react_condition} && (
  // Elementos filhos (por exemplo, a div do Spinner)
  <div className="conteudo-condicional" />
) }}
```
"""
            elif tipo == 'ng-repeat':
                match_repeat = re.search(r'\s*(\w+)\s+in\s+vm\.(\w+)', expressao)
                item_var = match_repeat.group(1) if match_repeat else 'item'
                lista_var = match_repeat.group(2) if match_repeat else 'lista'
                
                sugestao_codigo = f"""
```jsx
{{ {lista_var}.map(({item_var}, index) => (
  // Usa o componente da sua lib aqui
  <SistemaItem key={{{item_var}.id || index}} data={{{item_var}}} />
)) }}
```
"""
            else:
                sugestao_codigo = f"// Sugestão de código indisponível para {tipo}"


            acoes_criticas[f"FLUXO:{tipo}:{expressao}"] = {
                'tipo': tipo,
                'expressao': expressao,
                'detalhe': f"Migrar a lógica de `{expressao}` ({tipo}) para renderização condicional ou laço `.map()`.",
                'codigo': sugestao_codigo
            }

        # Imprime as ações agrupadas no checklist
        if acoes_criticas:
            texto_checklist += "\n### ⚛️ View / Templates (HTML)\n\n"
            texto_checklist += "#### 4. Ações da View (Agrupadas e Desduplicadas):\n"
            for key, acao in acoes_criticas.items():
                texto_checklist += f"- [ ] {acao['detalhe']}\n"
                texto_checklist += acao['codigo']
                texto_checklist += "\n"
            checklist_vazia = False
            
    # -----------------------------------------------------------
    # 3. RESUMO FINAL
    # -----------------------------------------------------------
    if not checklist_vazia:
        texto_checklist += "### ✨ Observação Final\n"
        
        servicos_str = ', '.join(servicos) if servicos else 'Nenhum serviço de injeção direta.'
        metodos_foco = ', '.join(metodos_filtrados) if metodos_filtrados else 'a estrutura da classe.'
        
        texto_checklist += (
            "Esta migração envolve transformar o padrão Controller/ViewModel em um Componente Funcional React.\n\n"
            f"**Foco Crítico:** Os serviços de injeção (`{servicos_str}`) devem ser substituídos por lógica externa ao componente (Context ou custom Hooks).\n"
            f"**Próxima Etapa:** O fluxo de dados deve ser reescrito usando a sintaxe JSX e Hooks. Comece migrando a estrutura de estado e os métodos mais críticos, como `{metodos_foco}`.\n"
        )
    else:
        return "Análise concluída, mas nenhum item migrável foi detectado no código fornecido."

    return texto_checklist

if __name__ == '__main__':
    app.run(debug=True)
