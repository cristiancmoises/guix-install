# Instalador GNU Guix

**Um lançador. Uma GUI nativa e um assistente no terminal. Escolha entre o Guix junto ao Linux atual ou o Guix System completo.**

[English — idioma padrão](README.md) · [Segurança e limitações](SECURITY.md)

![GUI real em português, com tema preto, dourado e laranja](docs/screenshots/gui-pt-BR.png)

Os módulos opcionais de integração Security Ops mantêm seus avisos AGPL-3.0-or-later e o [texto da licença](LICENSE-AGPL-3.0). O instalador independente mantém sua licença GPL existente.

## Novidades da versão 0.5.7

O catálogo autenticado agora contém Guix, Nonguix e SecurityOps. SecurityOps requer Nonguix; a instalação Linux-libre somente com Guix continua disponível. Canais retirados são recusados. A release da distribuição continua sujeita à homologação completa.

## Novidades da versão 0.5.6

O instalador protege a mídia óptica somente leitura, usa o wrapper sudo confiável do Guix, prioriza Konsole no KDE, preserva as opções do assistente e evita terminais duplicados de instalação. O adaptador live opcional do Security Ops inclui COW protegido e perfil autenticado fixado; requer o provedor da release correspondente. A Desktop r19 concluiu a instalação e o primeiro boot. A homologação completa de Secure Boot e instalação lado a lado com Windows ainda está pendente.

## Novidades da versão 0.5.5

Esta atualização aplica os padrões escolhidos de navegador e terminal aos novos diretórios pessoais, torna a inicialização do River executável e tenta um segundo espelho HTTPS quando o download do gerenciador falha. A verificação de assinatura continua obrigatória.

O instalador System agora oferece quatro kernels. Por padrão, os três com blobs acompanham a última versão estável do kernel.org (resolvida ao montar o plano
e fixada por SHA-256 na configuração gerada; 7.3.4 nesta versão):

| Kernel | Base | Fonte | Extras |
|---|---|---|---|
| **linux-libre** | padrão do GNU Guix | fixada pelo canal Guix | nenhum |
| **linux** | configuração ampla de drivers do Nonguix | última stable do kernel.org | firmware proprietário |
| **zen** | Nonguix + patches oficiais do Zen | última stable do kernel.org | firmware proprietário |
| **securityops** | Nonguix + a defconfig endurecida do mantenedor | última stable do kernel.org | `kernel-arguments` endurecidos |

Resolver a versão mais recente exige rede; sem rede, selecione explicitamente uma versão suportada.

Todo kernel aceita uma defconfig opcional via `--kernel-config`, que agora é
aplicada de verdade pelo `customize-linux` em vez de ser ignorada.
`--kernel-version 7.3` fixa uma versão exata; vazio significa a última
stable. Canais opcionais do `channels.guix` autenticado do mantenedor
(Nonguix e Security Ops)
podem ser escolhidos na GUI, no assistente ou com `--channel`, cada um com
uma descrição curta. As dependências são fechadas automaticamente; o XLibre
vem dentro do canal Security Ops.

Os ambientes agora incluem KDE Plasma, Sway, XMonad com XLibre e
River + XMonad no Wayland, além de GNOME, XFCE e mínimo. Os terminais são
selecionáveis em conjunto entre Wezterm, Kitty, Foot e Alacritty, com um
definido como padrão. As preferências geradas cobrem GNOME, XFCE, KDE e
XMonad, além dos atalhos do Sway e do River. O Foot exige Wayland e não pode
ser o padrão nos perfis XFCE e XMonad/XLibre, que usam X11; ele pode ser
instalado como terminal adicional. Os navegadores
também permitem múltipla seleção (Tor Browser, LibreWolf, Chromium e Zen
Browser) com um padrão; eles vêm do canal autenticado Security Ops, que é
adicionado automaticamente.
O navegador escolhido recebe os links da web e os arquivos HTML. Essas
preferências são criadas nos novos diretórios pessoais durante a instalação
do sistema.

Usuários de Windows podem baixar os artefatos de compilação deste repositório
(`GuixInstall.exe` e `GuixInstall.msi`, gerados pelo CI em windows-latest): o
programa baixa a imagem do GNU Guix e a grava em um disco USB sob bloqueio de
volume, permitindo migrar uma máquina Windows para o Guix System.

## Novidades da versão 0.3.0

A GUI e o terminal agora incluem o símbolo oficial do GNU Guix, atribuído a Luis Felipe López Acevedo sob CC BY-SA 4.0. A GUI usa imagem transparente e ícone da janela; a CLI usa uma adaptação ASCII da mesma silhueta e o nome em terminais estreitos. Não é necessário instalar biblioteca de imagens nem baixar o logo durante a execução. Veja a [origem e licença da arte](assets/README.md).

Esta atualização corrige o estado desconhecido de disco somente leitura, confere novamente partições e identidade das montagens antes de acesso/limpeza, limita o tempo das consultas e substitui a enumeração completa de objetos mortos da store por uma conexão ao daemon. Consultas da GUI rodam em segundo plano e descartam resultados antigos quando os campos mudam. O lançador verifica até quatro downloads simultâneos e tenta o próximo espelho em timeouts de transporte; qualquer falha de integridade continua impedindo a execução.


## Comece com um comando

Execute como usuário comum em um terminal GNU/Linux:

```sh
bash -o pipefail -c 'curl --proto "=https" --tlsv1.2 -fsSL https://raw.githubusercontent.com/cristiancmoises/guix-install/main/bootstrap.sh | bash'
```

O lançador abre a GUI quando há uma sessão gráfica e o Python Tk está disponível; caso contrário, abre o assistente do terminal. Ele baixa fontes fixadas por commit com até quatro requisições simultâneas e verifica cada arquivo de execução com SHA-256 embutido. As fontes ficam em um diretório temporário privado, permitindo que o terminal de instalação continue depois que a GUI for fechada. Remova o diretório informado somente depois de fechar todos os terminais de instalação.

Para escolher explicitamente o terminal em português:

```sh
bash -o pipefail -c 'curl --proto "=https" --tlsv1.2 -fsSL https://raw.githubusercontent.com/cristiancmoises/guix-install/main/bootstrap.sh | bash -s -- wizard --lang pt-BR'
```

O lançador baixado é código executável: inspecione `bootstrap.sh` antes de executar se precisar auditá-lo. HTTPS protege o download inicial; os hashes protegem o conteúdo fixado, mas não um lançador ou uma conta de hospedagem comprometidos. Dependências da distribuição nunca são instaladas automaticamente.

## Instale um pacote nativo

Os pacotes pré-compilados da versão 0.5.5 ficam anexados à página da versão
no GitHub, no Codeberg e no
[git.securityops.com.br](https://git.securityops.com.br/cristiancmoises/guix-install/releases/tag/v0.5.5),
junto com os `GuixInstall.exe` e `GuixInstall.msi` do Windows. No host da
Security Ops os seis formatos estão disponíveis juntos em
[`guix-install-0.5.5-all-platforms.tar.xz`](https://git.securityops.com.br/cristiancmoises/guix-install/releases/tag/v0.5.5), com os nomes originais
e os hashes SHA-256.

Debian, Ubuntu e derivados:

```sh
sudo apt install ./guix-install_0.5.5-1_all.deb
```

Fedora, RHEL, openSUSE e demais distribuições RPM:

```sh
sudo dnf install ./guix-install-0.5.5-1.noarch.rpm
```

Arch Linux e derivados (compile a partir do PKGBUILD em `packaging/arch`):

```sh
cd packaging/arch
makepkg -si
```

Qualquer outra distribuição: extraia o tarball portátil e adicione o
diretório `bin` ao `PATH`:

```sh
tar -xzf guix-install-0.5.5-linux-x86_64.tar.gz
export PATH="$PWD/guix-install-0.5.5-linux-x86_64/bin:$PATH"
guix-install gui
```

Todos os pacotes instalam o mesmo programa: o comando `guix-install` abre a
GUI quando o Python Tk e uma tela estão disponíveis; caso contrário, abre o
assistente do terminal. Assim como no lançador de um comando, os pacotes
nunca instalam dependências da distribuição automaticamente; eles exigem
Python 3.10+ e recomendam tk, sudo, curl, wget, gnupg e xz.

## Escolha o que instalar

| Modo | Alterações | Requisitos |
|---|---|---|
| **Gerenciador de pacotes Guix** — padrão | Adiciona o Guix à distribuição atual pelo instalador oficial interativo incluído. Cria a store, contas, daemon e integração com o shell; pergunta sobre substitutos oficiais. Sem particionamento. | GNU/Linux, Python 3.10+, Bash, wget, GnuPG, xz, utilitários de contas; sudo/root para instalar. Arquiteturas e sistemas de inicialização seguem o instalador oficial incluído. |
| **Guix System** | **Apaga um disco explicitamente selecionado**, cria GPT/ESP FAT/raiz ext4 e executa `guix time-machine … system init` com canais autenticados. | x86_64, UEFI, Secure Boot explicitamente desativado, disco separado ≥32 GiB, rede, daemon Guix já funcional e utilitários de particionamento/sistemas de arquivos. |

Esta versão é uma candidata à instalação. Instalação completa e primeiro boot independente passaram em uma VM x86-64 UEFI descartável com Linux-libre, modo mínimo e Foot, incluindo login do administrador, sudo, root bloqueado e DHCP. Pacotes Linux e Windows EXE/MSI passaram pelas verificações de instalação e execução em CI. Outros hardwares, combinações de desktop e compilação/boot de kernels personalizados ainda não estão qualificados. O modo de pacotes segue as verificações de compatibilidade oficiais.

Se o ambiente live não inclui Guix, instale primeiro o gerenciador de pacotes; depois execute novamente e escolha System. O programa recusa o disco do sistema em execução, partições montadas, swap ativa e dispositivos com dependentes RAID/LVM/device-mapper. Uma origem de boot ou um estado de Secure Boot desconhecido causa recusa. Faça backup e use um disco separado. Não existem opções `--yes` ou `--force` para ignorar essas verificações.

O ambiente Guix autenticado e fixado é preparado antes do particionamento.
Falhas de bootstrap, canais ou espaço no store nessa etapa mantêm o disco de
destino intacto. Ambientes live precisam de espaço gravável para store/cache;
um sistema de arquivos pequeno em RAM pode precisar de preparação adicional.

Escopo inicial do sistema: x86_64 UEFI sem criptografia, com GNOME, XFCE,
KDE Plasma, Sway, XMonad (XLibre), River + XMonad (Wayland) ou sistema mínimo;
Linux-libre como padrão. Os kernels `linux`, `zen` e `securityops` exigem
escolha explícita e usam canais autenticados e fixados. Resolvem por padrão a
última versão estável do kernel.org ou uma versão selecionada explicitamente; `zen` aplica os patches oficiais correspondentes do Zen, fixados por SHA-256 (atualmente 7.3.4-zen2). A ausência de uma versão Zen correspondente gera um erro, sem substituir silenciosamente por Linux mainline.
O perfil SecurityOps incluído passa pela geração Kconfig do Linux 7.3.4 e pela verificação de configuração do Guix. Compilação completa e boot dos kernels personalizados ainda não estão qualificados. Defconfigs personalizados precisam manter o suporte de boot, sistema de arquivos e hardware necessário.

Todo kernel aceita um `--kernel-config` opcional. BIOS, instalação System em
ARM, redimensionamento automático para dual boot, destinos RAID/LVM,
criptografia e recuperação de discos estão fora desta versão. Um disco
removível inteiro pode ser usado se passar pelas mesmas verificações;
dispositivos loop são recusados. O modo mínimo fornece DHCP por cabo, sem
assistente Wi-Fi.

## GUI e CLI

Em uma cópia do repositório:

```sh
git clone https://codeberg.org/berkeley/guix-install.git
cd guix-install
./installer.sh                      # GUI quando disponível; senão, terminal
./installer.sh gui --lang pt-BR      # assistente gráfico em português
./installer.sh wizard --lang pt-BR   # assistente do terminal
./installer.sh doctor               # requisitos do modo de pacotes
./installer.sh doctor --mode system
./installer.sh disks
./installer.sh plan --mode system --disk /dev/example --username alice
./installer.sh plan --mode system --disk /dev/example --kernel securityops \
    --channel securityops --channel nonguix
./installer.sh plan --kernel linux --kernel-version 7.3.4
./installer.sh plan --desktop sway --terminal kitty --terminal foot \
    --default-terminal foot --browser librewolf --default-browser librewolf
./installer.sh plan --json          # saída estruturada; sem instalar
./installer.sh gui --theme light
```

`/dev/example` é apenas um exemplo, nunca uma sugestão de disco. Use **Atualizar discos** para consultar os discos reais e **Revisar instalação** antes de continuar. Para editar os campos do sistema, selecione System primeiro. A GUI abre um terminal para sudo, entrada privada da senha, frase exata `ERASE /dev/…` e progresso. A GUI permanece sem privilégios. Terminais compatíveis: xterm, GNOME Terminal, Konsole, XFCE Terminal e MATE Terminal, WezTerm, Kitty, Foot e Alacritty.

O tema padrão usa **fundo preto, texto branco, amarelo dourado e laranja**, inspirado nas cores do Guix. Escolha **Claro** para fundo branco e texto preto. A CLI aceita `--theme dark|light`, colore planos interativos e respeita `NO_COLOR`; JSON e saídas redirecionadas ficam sem códigos de cor. O idioma padrão é inglês; use o seletor ou `--lang pt-BR`. As perguntas do instalador oficial incluído e erros de baixo nível podem permanecer em inglês.

### Windows: migre para o Guix System a partir do Windows

O CI gera `GuixInstall.exe` (arquivo único via PyInstaller) e
`GuixInstall.msi` (WiX) em windows-latest. Os artefatos do CI ficam anexados
à [release v0.5.5](https://github.com/cristiancmoises/guix-install/releases/tag/v0.5.5)
(espelhos: [Codeberg](https://codeberg.org/berkeley/guix-install/releases/tag/v0.5.5),
[git.securityops.com.br](https://git.securityops.com.br/cristiancmoises/guix-install/releases/tag/v0.5.5)).
Execute como Administrador:

```bat
GuixInstall.exe list                      # inspeciona os discos
GuixInstall.exe image --disk 2 --verify   # baixa o GNU Guix, grava no disco 2 e verifica
GuixInstall.exe image --disk 2 --image D:\guix.iso
GuixInstall.exe doctor
```

O gravador recusa discos de boot/sistema, desconhecidos, somente leitura,
offline ou menores que a imagem e mantém cada volume bloqueado
durante toda a gravação e pede para digitar o número do disco antes de
escrever. Reinicie pelo disco USB e o instalador oficial do Guix assume. A
imagem padrão é o instalador do Guix System em `ftp.gnu.org`. O SHA-256 fixado
foi obtido da imagem validada com a chave OpenPGP de lançamento do GNU Guix
`A28BF40C3E551372662D14F741AAE7DCCA3D8351`. URLs personalizadas exigem
`--sha256` de uma fonte confiável do publicador. Downloads precisam conferir
antes da gravação; a CLI Windows sempre verifica a leitura do disco gravado.
Arquivos locais com `--image` são escolhidos e considerados confiáveis pelo usuário.
Se o FTP GNU estiver indisponível, o download padrão tenta um espelho GNU e
continua exigindo o mesmo checksum fixado.

Os pacotes Debian, RPM e Arch exigem Python Tk para a GUI. Instalações portáveis ou pelo código-fonte exigem a extensão Tk real do Python, normalmente `python3-tk` no Debian/Ubuntu ou `python3-tkinter` no Fedora. Verifique com `python3 -c 'import tkinter'`. No Guix, inclua a saída `tk` do Python no ambiente. A CLI e os planos não precisam de Tk. Use Tab/Shift+Tab, Espaço e Enter; Ctrl+Enter revisa o plano. Há rolagem para janelas menores. O suporte a leitores de tela do Tk no Linux depende do ambiente; não há declaração de certificação completa de acessibilidade.

![Plano real da CLI, sem gravações em disco](docs/screenshots/cli-en.png)

<details>
<summary>Tema claro</summary>

![GUI com fundo branco e texto preto](docs/screenshots/gui-light-en.png)

</details>

As imagens são capturas do programa real. A CLI mostra um plano para um disco fictício; nenhuma imagem representa uma instalação concluída.

## Segurança e recuperação

O instalador registra a identidade do disco antes da confirmação, incluindo sequência do kernel, número major/minor, tamanho e identificadores de hardware, e confere novamente antes dos comandos destrutivos. Um bloqueio exclusivo pertence ao root. Essas verificações reduzem corridas, mas não protegem contra um processo root malicioso ou outros programas privilegiados alterando discos ao mesmo tempo. Não execute outro particionador durante a instalação.

Antes de apagar um disco, o instalador System prepara o ambiente Guix autenticado e fixado e pede ao Guix que derive a configuração planejada. Isso pode baixar ou compilar pré-requisitos e consumir espaço no store Guix de origem. Passar por essa preparação não comprova que a compilação ou o boot seguintes terão sucesso.

A senha do administrador é digitada de forma privada, enviada ao OpenSSL pela entrada padrão e nunca aparece em argumentos ou logs. O verificador SHA-512 com salt fica somente em `/etc/shadow` do destino, com modo 0600, escrito atomicamente após sucesso do Guix init. A configuração declarativa mantém as contas bloqueadas e não inclui o verificador na store; a ativação de contas do Guix preserva a entrada protegida no primeiro boot. O root permanece bloqueado. Nenhum serviço SSH ou reinício automático é adicionado.

Comandos e códigos de saída ficam em `/var/log/guix-install-*.log`, legível somente pelo root; a saída ao vivo dos subprocessos permanece no terminal. Em caso de falha, pare e inspecione o log e o disco. Somente montagens criadas pela execução são desmontadas. Falhas ao desmontar preservam o diretório de recuperação; a limpeza nunca remove recursivamente o sistema de arquivos de destino. O programa não desfaz alterações em partições. `install.sh` agora encaminha ao novo lançador e não reescreve `/mnt/etc/config.scm` existente.

## Origem e validação

Foram reaproveitadas **proteções específicas** do Security Ops OS: recusa de destinos inseguros, proteção de swap/dependentes, nova conferência de identidade, estado privado, canais autenticados e fixados, firmware opcional e ausência de reinício automático. Não são copiados o conjunto de pacotes da ISO, suas declarações de hardening, chaves de substitutos ou resultados de gates de compilação.

O instalador é baseado no [commit GNU Guix 94bbecec](https://codeberg.org/guix/guix/src/commit/94bbecec92475689df5b9056720795d40e0198a3/etc/guix-install.sh); os hashes original e local e as alterações de verificação estão em [vendor/provenance.json](vendor/provenance.json). Os commits dos canais reproduzem o grafo `securityops-iso/channels.guix` do mantenedor nas revisões candidatas de três canais (Guix `6014a8bb`, Nonguix `c241d19f`, Security Ops `3bc183e`), preservando suas introduções publicadas. São escolhas de compatibilidade, sem promessa de serem versões mais recentes ou qualificadas para segurança. Este wrapper não autoriza chaves de substitutos personalizados.

```sh
python3 -m unittest discover -s tests -v
ruff check guix_installer tests scripts/prepare-bootstrap.py run.py
ruff format --check guix_installer tests scripts/prepare-bootstrap.py run.py
pyright guix_installer run.py scripts/prepare-bootstrap.py windows_main.py
shellcheck installer.sh install.sh bootstrap.sh
./scripts/check-guix.sh  # verifica registros, serviços e defconfig; exige Guix existente
```


Referências oficiais: [Guix em outra distribuição](https://guix.gnu.org/manual/en/html_node/Binary-Installation.html) e [instalação do Guix System](https://guix.gnu.org/manual/en/html_node/Proceeding-with-the-Installation.html).

## Espelhos e licença

[Codeberg](https://codeberg.org/berkeley/guix-install) · [GitHub](https://github.com/cristiancmoises/guix-install) · [Security Ops BR](https://git.securityops.com.br/cristiancmoises/guix-install) · [Security Ops CO](https://git.securityops.co/cristiancmoises/guix-install)

GNU GPL; veja [LICENSE](LICENSE) e os termos completos em [COPYING](COPYING). Os avisos acompanham todos os pacotes; o executável Windows avulso também oferece `--license`. O arquivo oficial incluído preserva seu aviso GPL-3.0-or-later. Este projeto comunitário não é uma versão oficial do instalador GNU Guix.
