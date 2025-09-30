from setuptools import setup, find_packages

setup(
    name='migracao-angular-react',
    version='0.1.0',
    description='Ferramenta CLI e web para auxiliar na migração de projetos AngularJs para React.',
    author='Seu Nome',
    author_email='seu-email@example.com',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    install_requires=[
        'Flask',
        'beautifulsoup4',
    ],
    entry_points={
        'console_scripts': [
            'migracao-cli=cli:main',
        ],
    },
    python_requires='>=3.6',
)