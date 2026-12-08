# Algoritmos e Estruturas de Dados

Duas questões investigam como uma decisão local afeta o resultado de um sistema. Na Operação Sentinela, um filtro decide quais consultas chegam ao banco de dados. Na Operação Conecta Brasil, o programa decide quais ligações de fibra comprar para interligar municípios pelo menor custo.

## Reproduzir os exemplos

Execute os comandos na raiz do repositório em um terminal Linux com Python 3.8 ou posterior. Os dois programas usam apenas a biblioteca padrão. O experimento de memória da rede usa também GNU time em `/usr/bin/time`. Crie a pasta das saídas uma vez.

```bash
mkdir -p dados
python3 PBAlg/EX1/main.py --historico PBAlg/EX1/exemplos/historico.txt --capacidade 5 --taxa 0.01 --consultas PBAlg/EX1/exemplos/consultas.txt > dados/classificacoes.txt 2> dados/metricas.json
python3 PBAlg/EX1/main.py --historico PBAlg/EX1/exemplos/historico.txt --capacidade 5 --taxa 0.01 --id USR-92AC110F
```

O primeiro comando grava uma classificação por consulta e as métricas da execução em arquivos separados. No segundo, o ID consta no histórico e o SQLite confirma sua presença. O banco é temporário e é reconstruído a cada execução. Em caso de falha, o diagnóstico também sai pelo fluxo de erros. Cada arquivo de entrada contém um identificador por linha. Ajuste a capacidade ao volume de IDs únicos e informe a taxa em forma decimal.

```bash
python3 PBAlg/EX2/ex2.py PBAlg/EX2/rede.txt --historico dados/historico.txt --consultar 1 7
python3 PBAlg/EX2/ex2.py PBAlg/EX2/rede_desconectada.txt --historico dados/historico-desconectado.txt --consultar 1 3 --consultar 3 6
python3 -m unittest discover -s PBAlg/EX2 -v
```

No primeiro arquivo, seis conexões custam 33, frente a 88 para construir todas. No segundo, a consulta 1–3 retorna SIM e a consulta 3–6 retorna NÃO. O programa aceita vários pares na mesma execução. A primeira linha da entrada informa N e M. Cada uma das M linhas seguintes contém origem, destino e custo inteiro positivo. Os IDs vão de 1 a N. O histórico de decisões é gravado no caminho passado a `--historico` ou em `historico.txt` no diretório de execução.

## Repetir os experimentos

```bash
python3 PBAlg/EX1/gerar_dados.py dados/sentinela
for taxa in 0.05 0.01 0.001; do
  python3 PBAlg/EX1/main.py --historico dados/sentinela/historico.txt --consultas dados/sentinela/consultas.txt --capacidade 2000000 --taxa "$taxa" > /dev/null 2> "dados/sentinela/medidas-$taxa.json"
done
python3 PBAlg/EX2/experimentos.py dados/redes > dados/medidas-redes.json
```

A primeira rotina gera o mesmo conjunto de dois milhões de registros e 500 mil consultas para as três configurações. A saída individual é direcionada a `/dev/null` para evitar três arquivos de texto extensos. A segunda rotina gera três redes, executa o programa principal em processos separados e guarda em `dados/redes` a entrada, o histórico e o relatório de cada tamanho. Os tempos e o pico de memória podem variar entre máquinas.
