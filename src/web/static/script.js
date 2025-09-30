document.getElementById('btn-analisar').addEventListener('click', async () => {
    const htmlCode = document.getElementById('codigo-html').value;
    const jsCode = document.getElementById('codigo-js').value;
    const resultadoDiv = document.getElementById('resultado');
    const resultadoPre = document.getElementById('json-resultado');

    // 1. Limpa e mostra o status de carregamento
    resultadoPre.textContent = 'Analisando... Por favor, aguarde.';
    resultadoDiv.style.display = 'block';

    try {
        const response = await fetch('/analisar', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                html_code: htmlCode,
                js_code: jsCode
            })
        });

        const data = await response.json();

        if (response.ok) {
            if (data.sucesso) {
                // SUCESSO: O back-end envia 'resumo_texto'
                resultadoPre.textContent = data.resumo_texto;
                
                // NOTA: Para garantir que o Markdown seja bem visualizado (com quebras de linha)
                // estamos usando o elemento <pre> no HTML.

            } else {
                // ERRO do lado da lógica (ex: Babel falhou)
                resultadoPre.textContent = `Erro de Análise: ${data.erro}`;
            }
        } else {
            // ERRO HTTP (ex: 500 Internal Server Error)
            resultadoPre.textContent = `Erro no Servidor: Status ${response.status}. Verifique o console do Flask.`;
        }
    } catch (error) {
        // ERRO de rede (Failed to fetch)
        resultadoPre.textContent = `Ocorreu um erro na requisição (Rede): ${error.message}`;
    }
});

document.getElementById('btn-copy').addEventListener('click', () => {
    const resultadoPre = document.getElementById('json-resultado');
    const feedbackMessage = document.getElementById('feedback-message');
    
    // Copia o conteúdo do resultado para a área de transferência
    navigator.clipboard.writeText(resultadoPre.textContent)
        .then(() => {
            feedbackMessage.textContent = 'Checklist copiado para a área de transferência!';
            feedbackMessage.style.color = 'green';
            setTimeout(() => {
                feedbackMessage.textContent = '';
            }, 3000);
        })
        .catch((error) => {
            console.error('Erro ao copiar para a área de transferência:', error);
            feedbackMessage.textContent = 'Erro ao copiar para a área de transferência.';
            feedbackMessage.style.color = 'red';
            setTimeout(() => {
                feedbackMessage.textContent = '';
            }, 3000);
        });
});
