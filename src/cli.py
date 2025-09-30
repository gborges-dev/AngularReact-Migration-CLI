# src/cli.py
import argparse
from .analise import angular_parser
from .validacao import react_validator

def setup_arg_parser():
    """Configura e retorna o parser de argumentos."""
    parser = argparse.ArgumentParser(description='Ferramenta de Migração AngularJs para React.')
    subparsers = parser.add_subparsers(dest='comando', help='Comando a ser executado')

    # Subparser para o comando 'analisar'
    parser_analisar = subparsers.add_parser('analisar', help='Analisa o código AngularJs.')
    parser_analisar.add_argument('--caminho', required=True, help='Caminho para o diretório de código AngularJs.')
    parser_analisar.add_argument('--saida', default='angular_summary.json', help='Nome do arquivo de saída JSON.')

    # Subparser para o comando 'validar'
    parser_validar = subparsers.add_parser('validar', help='Valida a migração para React.')
    parser_validar.add_argument('--angular-resumo', required=True, help='Caminho para o arquivo JSON de resumo do Angular.')
    parser_validar.add_argument('--react-caminho', required=True, help='Caminho para o diretório de componentes React.')
    
    return parser

def main():
    """Função principal da CLI."""
    parser = setup_arg_parser()
    args = parser.parse_args()

    if not args.comando:
        parser.print_help()
        return

    if args.comando == 'analisar':
        angular_parser.analisar_projeto(args.caminho, args.saida)
    elif args.comando == 'validar':
        react_validator.validar_migracao(args.angular_resumo, args.react_caminho)

if __name__ == '__main__':
    main()