# Fluxo de Funcionamento da Aplicação

## 1. Requisitos funcionais e não funcionais
### Requisitos Funcionais
- Capturar movimentos das mãos do usuário por meio da câmera em tempo real.
- Interpretar os gestos capturados e compará-los com sinais de Libras.
- Fornecer feedback em tempo real sobre a correção do gesto feito.
- Converter palavras digitadas pelo usuário em animações de sinais de Libras.

### Requisitos Não Funcionais
- Precisão de reconhecimento de gestos deve ser de pelo menos 70%.
- A resposta do sistema ao gesto deve ocorrer em até 5 segundos (desempenho).
- Os dados do usuário devem ser armazenados em buckets para retroalimentação.
- Interface deve ser simples, acessível e intuitiva (usabilidade).

## 2. Primeira interação
Na primeira interação o usuário é apresentado a uma tela única que tem o espaço de chat, vídeo (câmera) semelhante a videochamada e uma barra horizontal em que aparecerá sequências de gestos de maneira animada. Os principais passos para a primeira interação são:
1. Inserir um input (texto/palavra) via chat;
2. Esperar a IA indicar que as imagens foram geradas;
3. Esperar o cronômetro para a atividade começar;
4. Posicionar as mãos e repetir o gesto conforme a ordem sequencial apresentada;
5. Esperar o feedback do sistema via sinalização por cores nas imagens, símbolos e via texto (chat) após terminar toda sequência.

Cada imagem é ordenada, há um intervalo de tempo de uma imagem para a outra em que o gesto deve ser repetido.
![Tela1](/docs/docs/assets/plataforma1.png)


## 3. Feedbacks
Há 3 tipos de feedbacks:
1. Feedback de análise/carregamento: indicada pela cor laranja e pela mensagem de “Analisando gesto/posicionamento” ou “Carregando/gerando…”
![Tela2](/docs/docs/assets/Plataforma2.png)

No caso da análise de posicionamento, pode aparecer em determinadas situações em que é de difícil detecção, como baixa iluminação ou qualidade da câmera do usuário ou quando o sistema realmente está demorando para identificar o sinal feito. Esse feedback também pode aparecer quando o sistema não identifica nada ou possui dificuldade por não conseguir “enxergar”, como fazer gestos e eles saírem cortados (fora da câmera), não estando no meio da captura frame como é mostrado abaixo:

![Tela3](/docs/docs/assets/plataforma3.png)

Nesse exemplo, seria indicado fazer o gesto dentro desse frame para melhor identificação.

2. Feedback de aprovação: se o gesto/sinal é feito de maneira correta, o sinal de check aparece e o gesto da sequência fica verde indicando que está correto.

![Tela4](/docs/docs/assets/plataforma4.png)

3. Feedback de erro: quando o gesto é feito de maneira errada, é mostrado o símbolo de “X”, há duas chances para repetir, caso erre na segunda vez, a imagem da sequência aparece como errada e com a cor vermelha. Esse indicador também vale para quando o sinal não é feito no tempo determinado. O gesto que não foi feito corretamente e que esgotou as duas chances, vai para o final da sequência, sendo isolado para um momento de repetição para todos aqueles feitos incorretamente.
![Tela5](/docs/docs/assets/plataforma5.png)

