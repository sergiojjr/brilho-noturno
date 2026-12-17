# 🌙 Brilho Noturno & Anti Luz Azul

Aplicativo moderno, sem bordas (*frameless*) e ultra leve para Windows para controle real de hardware do monitor via **DDC/CI**, ajuste de temperatura de cor (Anti Luz Azul / Ganho RGB) e integração com a **Bandeja do Sistema (System Tray)**.

---

## 🌟 Funcionalidades

* ⏰ **Alternância Automática ao Anoitecer:** Ajusta automaticamente a intensidade do brilho e a proteção de luz azul ao longo do dia e da noite:
  * **05:40:** 100% Brilho / 0% Calor (Modo Dia Claro)
  * **19:00:** 75% Brilho / 0% Calor (Modo Padrão)
  * **23:00:** 45% Brilho / 35% Calor (Modo Leitura)
  * **00:00:** 20% Brilho / 70% Calor (Modo Noturno)
  * **01:00:** 5% Brilho / 85% Calor (Modo Mínimo / Madrugada)
* ☀️ **Controle Real de Brilho (DDC/CI):** Ajusta diretamente o brilho físico da lâmpada/painel do monitor externo via protocolo VESA DDC/CI (Win32 `dxva2.dll`).
* 🌙 **Anti Luz Azul Real por Hardware:** Redução física do canal azul (Blue Gain VCP 0x1A) no próprio painel do monitor, mantendo contraste nítido e sem impacto de performance.
* ⚡ **Prevenção de Travamentos (Debounce de 150ms):** Proteção inteligente contra bombardeamento do barramento I2C, evitando *timeouts* no driver da placa de vídeo (AMD Radeon / Intel / NVIDIA).
* 🔲 **Interface Moderna sem Bordas (*Frameless*):** Tema escuro contemporâneo, cabeçalho personalizado e janela arrastável com cantos arredondados.
* 📌 **Bandeja do Sistema (*System Tray*):** Ícone personalizado de Sol/Lua perto do relógio com menu rápido de modos pré-definidos e toggle do modo automático.
* 🚀 **Iniciar com o Windows:** Caixa de seleção integrada para inicialização automática com o sistema.
* 📌 **Minimizar Direto para a Bandeja:** Ao clicar em `✕` ou `—`, o aplicativo minimiza direto para a bandeja do sistema (para encerrar totalmente, use `❌ Sair` no ícone da bandeja).

---

## 🎛️ Modos Pré-definidos

* ☀️ **100% Dia (05:40):** Brilho máximo (100%) e temperatura neutra (0% calor).
* 💻 **75% 19h:** Nível balanceado para o início da noite.
* 📖 **45% 23h:** Luz moderada com toque suave de calor (35%) para leitura prolongada.
* 🌙 **20% 00h:** Luz baixa com forte corte de luz azul (70%) para ambientes escuros.
* 🌑 **5% 01h:** Nível ultra baixo e máximo corte de azul (85%) para a madrugada.

---

## 🚀 Como Executar

### Pré-requisitos
* Windows 10 ou 11
* Python 3.10+ (ou usar o executável compilado)

### Instalação das dependências
```bash
pip install -r requirements.txt
```

### Executar diretamente
```bash
python main.py
```
*(ou clique em `iniciar_sem_terminal.vbs` para abrir silenciosamente sem janela preta de terminal)*

### Compilar para Executável (.exe)
```bash
pyinstaller --noconfirm --onefile --windowed --name "ControleBrilho" --icon "app_icon.ico" --add-data "app_icon.ico;." main.py
```

### Gerar o Instalador Setup (`ControleBrilho_Setup.exe`)
Com o [Inno Setup 6](https://jrsoftware.org/isinfo.php) instalado no Windows, execute após compilar o `.exe`:
```bash
"C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer.iss
```
O instalador será gerado em `dist/ControleBrilho_Setup.exe` (também compilado automaticamente nas [Releases do GitHub](https://github.com/sergiojjr/brilho-noturno/releases)).

---

## 📄 Licença
Distribuído sob a licença MIT.
