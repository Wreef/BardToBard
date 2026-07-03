# BardToBard

Ferramenta desktop para editar e adaptar arquivos MIDI antes de tocá-los como Bard em **Final Fantasy XIV**, via **Bard Music Player / Midibard2**.

Um MIDI qualquer (exportado de um DAW, baixado por aí, tirado de outro jogo etc.) quase sempre tem coisas que o instrumento in-game não consegue reproduzir bem: acordes com mais notas do que o Bard toca ao mesmo tempo, pitch bend que o jogo ignora, baterias com várias peças numa track só, vozes empilhadas numa mesma linha. O BardToBard automatiza os ajustes desses problemas e ainda deixa ouvir o resultado antes de levar pro jogo, simulando como o Midibard2 vai reproduzir o arquivo — sem precisar abrir o FFXIV pra testar.

Construído em Python com [Flet](https://flet.dev) para a interface gráfica.

## Funcionalidades

- **Ajustar Acordes** — reduz notas simultâneas em excesso numa track, mantendo só o máximo que o Bard consegue tocar ao mesmo tempo.
- **Gerador de Tracks** — separa o MIDI por canal, identificando o instrumento provável de cada um, pra facilitar montar as tracks finais.
- **Separador de Bateria** — quebra uma track de bateria em grupos por peça (bumbo, caixa, pratos, bongô etc.), já que no jogo cada peça costuma precisar de sua própria track.
- **Bateria Automática** — versão automática do separador de bateria: já limpa acordes e ajusta prioridade/transposição de cada peça sem trabalho manual.
- **Divisor de Vozes** — divide uma track polifônica (várias notas ao mesmo tempo) em múltiplas vozes monofônicas, uma nota por vez.
- **Pitch Bend** — converte o pitch bend em notas discretas (ou remove), já sugerindo o range semitonal adequado, pois o Bard não reproduz bend.
- **Ouvir Preview** — toca o MIDI em tempo real simulando o comportamento sonoro do Midibard2/FFXIV, e permite salvar esse preview como um novo arquivo MIDI.

## Requisitos

- Python 3.11+
- Um soundfont (`.sf2`) compatível com o mapeamento de instrumentos do FFXIV
- FluidSynth (`libfluidsynth-3.dll` no Windows, ou a lib do sistema no Linux/macOS)

## Instalação

```bash
git clone https://github.com/<seu-usuario>/BardToBard.git
cd BardToBard
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate # Linux/macOS

pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

A janela abre em `980x720` com um menu inicial dando acesso a cada uma das ferramentas acima.

## Gerando o executável (Windows)

O projeto já inclui um `main.spec` configurado para PyInstaller:

```bash
pip install pyinstaller
pyinstaller main.spec
```

O executável é gerado em `dist/`.

## Estrutura do projeto

```
main.py          # aplicação completa (UI + lógica de processamento MIDI)
main.spec        # configuração do PyInstaller
requirements.txt # dependências Python
icone.ico        # ícone do executável
```

## Nota sobre o soundfont

O arquivo de soundfont (`.sf2`) usado para o preview de áudio **não está incluído neste repositório** (veja `.gitignore`). Se ele foi extraído dos arquivos do jogo Final Fantasy XIV, ele é propriedade da Square Enix e não deve ser redistribuído publicamente — forneça o seu próprio soundfont localmente ou aponte o app para um já existente na sua máquina.

## Licença

Defina aqui a licença do projeto (ex.: MIT) antes de publicar, caso queira deixá-lo aberto para outros usarem/contribuírem.
