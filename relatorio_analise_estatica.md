# Prática sobre Análise Estática

## 1. Introdução
A análise estática é uma técnica de revisão de código que busca identificar possíveis problemas sem executar o software. Diferentemente dos testes dinâmicos, ela é realizada diretamente sobre o código-fonte, permitindo encontrar vulnerabilidades, erros lógicos, problemas de segurança e más práticas de programação ainda na fase de desenvolvimento.

Nesse contexto, ferramentas de análise estática tornam o processo mais rápido e confiável, pois verificam automaticamente padrões que, em muitos casos, seriam difíceis de ser percebidos manualmente. No presente trabalho, foi utilizada a ferramenta Semgrep para realizar a varredura de um código Python com vulnerabilidades intencionais, com o objetivo de observar como a análise estática pode auxiliar na identificação de riscos de segurança.

## 2. Objetivo Geral
Realizar uma prática de análise estática utilizando o Semgrep para identificar problemas de segurança e qualidade em um código Python simples.

## 3. Objetivos Específicos
- compreender o conceito de análise estática;
- instalar e configurar a ferramenta Semgrep;
- criar um exemplo de código com vulnerabilidades propositalmente inseridas;
- executar a análise estática;
- interpretar os resultados obtidos;
- relacionar os achados com boas práticas de segurança.

## 4. Requisitos
- Python 3.11 instalado;
- Pip instalado;
- Terminal ou prompt de comando;
- Semgrep instalado.

## 5. Passo a Passo da Prática

### Etapa 1: Instalação do Semgrep
Abra o terminal e execute os comandos abaixo:

```bash
python -m pip install --upgrade pip
python -m pip install semgrep
```

Para verificar se a instalação ocorreu corretamente, utilize:

```bash
semgrep --version
```

### Etapa 2: Criação do Código de Exemplo
Foi criado um arquivo chamado app_vulneravel.py contendo uma aplicação Flask com diversas vulnerabilidades intencionais, com o objetivo de servir como exemplo para a análise estática. O código apresenta problemas como SQL Injection, XSS, Command Injection, Path Traversal, uso inseguro de pickle e YAML, credenciais hardcoded e debug habilitado no Flask.

```python
import sqlite3
import subprocess
import hashlib
import pickle
import yaml
from flask import Flask, request, render_template_string

app = Flask(__name__)

app.secret_key = "minha_senha_super_secreta_123"
DB_PASSWORD = "admin123"
API_KEY = "sk-prod-abc123xyz789"

@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    query = "SELECT * FROM users WHERE username='" + username + "' AND password='" + password + "'"
    cursor.execute(query)
    user = cursor.fetchone()
    conn.close()
    if user:
        return "Login bem-sucedido!"
    return "Credenciais inválidas"

@app.route("/greet")
def greet():
    name = request.args.get("name", "visitante")
    template = "<h1>Olá, " + name + "!</h1>"
    return render_template_string(template)

@app.route("/ping")
def ping():
    host = request.args.get("host", "localhost")
    result = subprocess.run("ping -c 1 " + host, shell=True, capture_output=True, text=True)
    return result.stdout

@app.route("/file")
def read_file():
    filename = request.args.get("name", "")
    with open("/var/data/" + filename, "r") as f:
        return f.read()


def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()

@app.route("/load_session", methods=["POST"])
def load_session():
    data = request.data
    session_data = pickle.loads(data)
    return str(session_data)

@app.route("/config", methods=["POST"])
def load_config():
    config_text = request.data.decode()
    config = yaml.load(config_text)
    return str(config)

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
```

### Etapa 3: Criação das Regras de Segurança
Para realizar a varredura, foi criado o arquivo regras_seguranca.yaml, contendo regras personalizadas para detectar os padrões de vulnerabilidade presentes no código. Entre as regras destacadas, estão aquelas relacionadas a subprocess com shell=True, SQL Injection, deserialização insegura com pickle, uso inseguro de yaml.load(), senhas e chaves hardcoded, MD5, debug=True no Flask, Path Traversal e XSS em render_template_string.

```yaml
rules:
  - id: subprocess-shell-true
    patterns:
      - pattern: subprocess.$FUNC(..., shell=True, ...)
    message: >
      subprocess chamado com shell=True detectado em $FUNC.
    languages: [python]
    severity: ERROR

  - id: sql-injection-string-concat
    patterns:
      - pattern: $CURSOR.execute($QUERY + ...)
    message: >
      Query SQL construída por concatenação de strings.
    languages: [python]
    severity: ERROR

  - id: pickle-loads-unsafe
    patterns:
      - pattern: pickle.loads(...)
    message: >
      pickle.loads() com dados externos permite execução de código arbitrário.
    languages: [python]
    severity: ERROR
```

### Etapa 4: Execução da Análise Estática
No terminal, execute o comando:

```bash
semgrep --config=regras_seguranca.yaml app_vulneravel.py
```

Esse comando realiza a varredura do arquivo da aplicação e retorna os alertas encontrados com base nas regras definidas.

### Etapa 5: Análise dos Resultados
Ao executar a verificação, o Semgrep gera alertas que indicam trechos do código que podem representar riscos de segurança ou más práticas de programação. No exemplo analisado, os alertas puderam apontar para:
- execução de comandos do sistema de forma insegura;
- uso de algoritmos de hash fracos;
- armazenamento de credenciais diretamente no código;
- uso inseguro de deserialização e parsing de arquivos YAML;
- rotas com entradas não validadas e possíveis vulnerabilidades de injeção e XSS.

Esses resultados demonstram como a análise estática é útil para identificar riscos antes da implantação do software.

## 6. Interpretação dos Resultados
Os resultados obtidos com o Semgrep mostram que pequenas decisões de implementação podem gerar problemas significativos. Embora os alertas não indiquem, necessariamente, um erro absoluto, eles destacam trechos do código que merecem revisão.

No exemplo analisado, foi possível observar que:
- o uso de shell em subprocess pode facilitar a injeção de comandos;
- o uso de MD5 não é recomendado para senhas ou dados sensíveis;
- valores como senhas fixados diretamente no código são considerados inadequados.

Essas observações reforçam a importância de revisar constantemente o código e aplicar boas práticas de segurança.

## 7. Importância da Análise Estática
A análise estática é essencial no ciclo de desenvolvimento de software, pois permite:
- reduzir riscos de segurança;
- melhorar a qualidade do código;
- facilitar a manutenção futura;
- evitar retrabalho e custos posteriores;
- aumentar a confiança no produto desenvolvido.

Além disso, pode ser utilizada em conjunto com testes unitários, testes de integração e testes de segurança, formando uma estratégia mais completa de garantia de qualidade.

## 8. Conclusão
A prática realizada com o Semgrep demonstrou que a análise estática é uma ferramenta importante para a identificação precoce de problemas no código-fonte. Por meio dessa técnica, foi possível observar como pequenas decisões de implementação podem comprometer a segurança e a qualidade de um sistema.

Portanto, a análise estática deve ser considerada uma etapa fundamental no desenvolvimento de software, principalmente em projetos que lidam com dados sensíveis ou que precisam atender a requisitos de segurança.

## 9. Referências
- OWASP Foundation. OWASP Top 10. Disponível em: https://owasp.org/www-project-top-ten/
- Semgrep Documentation. Disponível em: https://semgrep.dev/docs/
- Pressman, Roger S. Engenharia de Software.
- Sommerville, Ian. Engenharia de Software.
