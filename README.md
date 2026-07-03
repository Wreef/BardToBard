# BardToBard

**EN:** Desktop tool to edit and adapt MIDI files for playing as a Bard in Final Fantasy XIV, via Bard Music Player / Midibard2 — fixes chords, pitch bend, drums and voices the in-game instrument can't handle, with a built-in audio preview.
**PT:** Ferramenta desktop para editar e adaptar arquivos MIDI antes de tocá-los como Bard em Final Fantasy XIV, via Bard Music Player / Midibard2 — corrige acordes, pitch bend, bateria e vozes que o instrumento in-game não reproduz, com preview de áudio integrado.

Ferramenta desktop para editar e adaptar arquivos MIDI antes de tocá-los como Bard em **Final Fantasy XIV**, via **Bard Music Player / Midibard2**.

Um MIDI qualquer (exportado de um DAW, baixado por aí, tirado de outro jogo etc.) quase sempre tem coisas que o instrumento in-game não consegue reproduzir bem: acordes com mais notas do que o Bard toca ao mesmo tempo, pitch bend que o jogo ignora, baterias com várias peças numa track só, vozes empilhadas numa mesma linha. O BardToBard automatiza os ajustes desses problemas e ainda deixa ouvir o resultado antes de levar pro jogo, simulando como o Midibard2 vai reproduzir o arquivo — sem precisar abrir o FFXIV pra testar.

Construído em Python com [Flet](https://flet.dev) para a interface gráfica.

## Download

Baixe a última versão pronta pra usar (executável + soundfont) na página de releases:

**[BardToBard v1.0.0](https://github.com/Wreef/BardToBard/releases/tag/v1.0.0)**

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
git clone https://github.com/Wreef/BardToBard.git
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

Se você quiser rodar a partir do código-fonte, baixe o `.sf2` na página de [Releases] e coloque na raiz do projeto (ou aponte o app pra ele).