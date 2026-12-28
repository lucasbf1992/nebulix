# nebulix

Temas para GNOME/Ubuntu, *nebulosa + \*nix*: **Nebulix** (roxo escuro), **macOS Dark**, **macOS Light**, **Nebulix Light** e os 4 sabores da **Catppuccin**. Personalizável ao vivo, com dock e ícones estilo macOS, e fácil de desfazer.
Testado no Ubuntu 26.04 LTS (GNOME 50, Wayland). Alvo: 26.10 (GNOME 51).

![desktop](images/design/desktop.png)

**Inclui:** apps GTK 3/4 e libadwaita, GNOME Shell (barra flutuante, menus), dock estilo macOS, ícones WhiteSur + pastas Nebulix, Ptyxis/GNOME Terminal (transparência, cursor e fonte por tema), Starship, fastfetch, btop, VS Code, Neovim, wallpapers.

| | | | |
|---|---|---|---|
| ![orbit](images/wallpapers/nebulix-orbit.png) | ![horizon](images/wallpapers/nebulix-horizon.png) | ![circuit](images/wallpapers/nebulix-circuit.png) | ![code](images/wallpapers/nebulix-code.png) |

## Instalar

```bash
sudo apt install ./nebulix_0.5.0-1_all.deb    # ou o .tar.xz: ./install.sh
nebulix apply --dry-run                      # mostra o que mudaria, sem alterar nada
nebulix apply                                # aplica ao seu usuário
nebulix                                      # abre o app de personalização
```
Recomendado: `sudo apt install gnome-shell-extensions papirus-icon-theme` (tema do Shell e fallback de ícones) e `nebulix icons install` (baixa o WhiteSur, ~7 MB, com verificação sha256). `nebulix doctor` diz o que falta e como instalar.

## Temas

| Tema | Visual | Pacote aplicado ao escolher |
|---|---|---|
| `nebulix` | roxo escuro neon (padrão) | destaque roxo, botões GNOME, barra flutuante, cantos 14 px, ícones WhiteSur roxos + pastas Nebulix, dock macOS |
| `macos-dark` | cinzas neutros `#161616`…`#3A3A3C`, azul `#0A84FF` | semáforo à esquerda, barra translúcida, cantos 10 px, ícones WhiteSur azuis, Inter |
| `macos-light` | cinzas claros `#F5F5F7`/`#FFFFFF`, azul `#007AFF` | igual ao macOS Dark, com ícones WhiteSur para fundo claro |
| `nebulix-light` | brancos lilás, roxo `#6B3DD9` | como o Nebulix, em claro |
| `catppuccin-mocha` | Catppuccin Mocha, o sabor mais escuro | destaque mauve, botões GNOME, barra flutuante, cantos 12 px, ícones WhiteSur + pastas Nebulix, dock macOS, wallpaper `gen-orbit` |
| `catppuccin-macchiato` | Catppuccin Macchiato | como a Mocha |
| `catppuccin-frappe` | Catppuccin Frappé | como a Mocha |
| `catppuccin-latte` | Catppuccin Latte, o sabor claro | como a Mocha, com o terminal opaco |

```bash
nebulix theme                 # lista os temas
nebulix theme macos-dark      # aplica o tema e o pacote (alias: macos, claro = macos-light)
nebulix theme catppuccin-mocha
```
Escolher um tema define destaque (`accent = "auto"`, o padrão do tema), botões da janela, barra, cantos, ícones, dock e fonte; depois cada item continua ajustável. Os temas claros usam `color-scheme = prefer-light`, o stylesheet claro do GTK e do Shell, e o terminal, VS Code (`uiTheme: vs`), Neovim (`background=light`), Starship e btop acompanham a paleta. Os wallpapers existentes são usados como estão; os "gerados" usam a versão escura da paleta (na Latte, a da Mocha). Sem desfoque real na barra e na dock (o Shell não tem filtro de fundo sem extensão).

### Catppuccin

Porte não oficial da [Catppuccin](https://github.com/catppuccin/palette) 1.8.0. Cada sabor oferece os 14 destaques (`mauve` é o padrão) e não tem a variante darker. As cores são as oficiais, com piso de contraste AA; só a Latte tem dois desvios, para o texto continuar legível (original → usado):

| Cor | Desvio |
|---|---|
| amarelo | `#DF8E1D` → `#B77615` |
| verde | `#40A02B` → `#3C9829` |

Os destaques `yellow` e `green` da Latte continuam com o hex oficial. O texto apagado da Latte usa o `subtext0` oficial (`#6C6F85`) no lugar do `overlay1` dos outros sabores, que não teria contraste suficiente; não é um desvio, só outro papel para uma cor da paleta.

## Personalizar

No app **Nebulix** ou pela CLI (aplica ao salvar):

```bash
nebulix config set accent=magenta variant=darker radius=10      # accent do tema ativo
nebulix config set window_buttons=mac topbar=solid dock_position=left
nebulix config set wallpaper=gen-orbit        # versões geradas seguem a cor de destaque
```
Chaves: `theme` (nebulix, macos-dark, macos-light, nebulix-light, catppuccin-mocha, catppuccin-macchiato, catppuccin-frappe, catppuccin-latte), `accent` (`auto`, um nome do tema ou `#RRGGBB`; Nebulix: nebulix, magenta, cyan, blue, green, amber; macOS: blue, purple, pink, red, orange, yellow, green, graphite; Catppuccin: rosewater, flamingo, pink, mauve, red, maroon, peach, yellow, green, teal, sky, sapphire, blue, lavender), `variant` (dark, darker; darker só em `nebulix` e `macos-dark`), `radius` (6 a 20), `window_buttons` (gnome, mac), `topbar` (floating, solid, translucent), `font` (auto, keep), `vscode_theme` (keep, follow ou o id de um tema), `dock` (macos, ubuntu), `dock_position` (bottom, left, right), `dock_icon_size`, `dock_opacity`, `dock_zoom` (off, on), `dock_zoom_factor` (120 a 200, em %), `terminal_opacity` (do mínimo do tema a 100, em %), `terminal_cursor` (block, ibeam, underline), `terminal_font` (auto, keep), `terminal_font_size` (8 a 20), `terminal_padding` (on, off), `terminal_line_height` (100 a 140, em %), `terminal_columns` (80 a 240), `terminal_rows` (24 a 80), `icons` (whitesur, mactahoe, mcmojave, papirus, keep), `icon_folders` (auto, nebulix, conjunto), `wallpaper`, `components`. O arquivo fica em `~/.config/nebulix/config.toml`.

## Conjuntos de ícones

O Nebulix usa conjuntos de ícones de terceiros, baixados sob demanda (tarball fixado por versão, com verificação sha256) e instalados em `~/.local/share/icons`:

| Valor de `icons` | Conjunto | Tamanho |
|---|---|---|
| `whitesur` | WhiteSur (padrão dos temas macOS) | ~7 MB |
| `mactahoe` | MacTahoe | ~10 MB |
| `mcmojave` | McMojave-circle | ~6 MB |
| `papirus` | Papirus, sem baixar nada (`sudo apt install papirus-icon-theme`) | |
| `keep` | não mexe no tema de ícones | |

```bash
nebulix icons install                  # baixa o conjunto configurado, na cor do destaque
nebulix icons install mactahoe         # ou um conjunto específico
nebulix config set icons=mactahoe      # troca o conjunto e aplica
```
**A cor segue o destaque.** Cada conjunto tem a sua lista de cores; o Nebulix escolhe a mais próxima do destaque do tema (cinza para destaques sem cor) e instala só essa, nas variantes escura e clara. Trocar o destaque para uma cor que o conjunto ainda não tem usa a cor instalada mais parecida e o `nebulix doctor` avisa qual comando baixa a certa.

**Pastas.** `icon_folders` (`auto`, `nebulix`, `conjunto`) decide quem desenha as pastas. `nebulix` põe as pastas squircle do Nebulix por cima do conjunto (camada `Nebulix-Icons`, que herda o resto dele); `conjunto` usa as pastas do próprio conjunto; `auto` (padrão) segue o tema: squircle nos temas Nebulix, as pastas do conjunto nos temas macOS.

**Cache.** O tarball verificado fica em `~/.cache/nebulix/icons`, então trocar de cor, ou voltar a um conjunto já baixado, não precisa de rede.

**Desfazer e remover.** `nebulix undo` devolve o tema de ícones que você tinha antes e `nebulix reset` volta ao padrão; os dois deixam os conjuntos baixados no disco. Para apagá-los:
```bash
nebulix reset --remove-icons           # remove WhiteSur, MacTahoe, McMojave-circle, Nebulix-Icons e o cache
```
Só as pastas que o Nebulix gera são apagadas (todas as cores e variantes dos três conjuntos, mais os nomes de uma instalação antiga do WhiteSur); Papirus, Yaru e qualquer outro tema seu ficam como estão.

## Terminal
Cada tema traz o seu visual para o terminal, aplicado ao **Ptyxis** (perfil próprio "Nebulix", que vira o padrão) e ao **GNOME Terminal** (perfil "Nebulix", reescrito a cada aplicação):

| Tema | Opacidade | Cursor |
|---|---|---|
| `nebulix` | 90% | bloco |
| `macos-dark` | 95% | barra |
| `macos-light`, `nebulix-light` | 100% (transparência em fundo claro atrapalha a leitura) | barra / bloco |
| `catppuccin-mocha`, `-macchiato`, `-frappe` | 95% | bloco |
| `catppuccin-latte` | 100% | bloco |

A paleta do Ptyxis leva as duas variantes do mesmo par (Nebulix e Nebulix Light, macOS Dark e Light, o sabor escuro da Catppuccin e a Latte), então o terminal acompanha o esquema claro/escuro do sistema. A fonte é JetBrainsMono Nerd Font ou JetBrains Mono, o que estiver instalado (`sudo apt install fonts-jetbrains-mono`), senão a fonte do sistema. Também dá para ajustar margem interna, altura da linha e tamanho inicial da janela, na aba **Terminal** do app (com prévia) ou assim:
```bash
nebulix config set terminal_opacity=80 terminal_cursor=underline terminal_font_size=12
```
O texto continua com contraste de pelo menos 4.5:1 mesmo na opacidade mínima, sobre fundo branco ou preto. A opacidade mínima é por tema: 70% nos temas Nebulix, macOS e na Mocha, 72% na Macchiato, 77% na Frappé e 81% na Latte; abaixo disso a CLI recusa e o controle do app não desce. O Ptyxis não desfoca o fundo; só há transparência.

## Voltar ao padrão

| Comando | O que faz |
|---|---|
| `nebulix undo` | volta ao que estava antes do Nebulix (usa o backup em `~/.local/share/nebulix`) |
| `nebulix reset` | padrão de fábrica do Ubuntu (`gsettings reset` nas chaves tocadas, arquivos removidos/restaurados) |
| `nebulix reset --remove-icons` | o mesmo, e apaga também os conjuntos de ícones baixados e o cache |

Os dois também estão na aba **Restaurar** do app. Depois, `sudo apt remove nebulix` remove o pacote.

## Limitações
- libadwaita só aceita troca de cores; apps Qt/KDE e snaps podem ignorar o tema GTK.
- O Ubuntu Dock não tem desfoque como o macOS (o `doctor` sugere a extensão Blur my Shell). O zoom ao passar o mouse é opcional (`dock_zoom=on`): extensão `nebulix-dock-zoom` do Nebulix, que exige o Ubuntu Dock e, na primeira ativação, sair e entrar na sessão. A parte ampliada do ícone que passa da borda da dock não recebe cliques.
- O CSS do Shell passa no parser do St, mas ainda não foi conferido visualmente num Shell real; abra uma issue com screenshot se algo ficar estranho.
- O VS Code recebe uma extensão com os 8 temas em `~/.vscode/extensions` (também Insiders e VSCodium, se existirem). Com `vscode_theme = follow` (ou um tema específico) o Nebulix define `workbench.colorTheme` no `settings.json`, editando só essa chave (comentários e o resto ficam intactos); `undo` restaura o valor anterior e `reset` remove a chave. O padrão `keep` não mexe no `settings.json`. Reinicie o editor.

## Desenvolver
`python3 -m unittest discover -s tests` (tudo em HOME descartável), `python3 build.py` (contraste WCAG para cada tema, destaque e variante), `./package.sh` (gera `release/`). Veja `CONTRIBUTING.md`.

Licenças: código GPL-3.0-or-later (`LICENSE`), arte CC BY-SA 4.0 (`LICENSE-ART`), tema VS Code e Neovim MIT.
