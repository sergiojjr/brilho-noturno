# 🌙 Brilho Noturno & Anti Luz Azul

Aplicativo moderno, sem bordas (*frameless*) e ultra leve para Windows para controle real de hardware do monitor via **DDC/CI**, ajuste de temperatura de cor (Anti Luz Azul / Ganho RGB) e integração com a **Bandeja do Sistema (System Tray)**.

---

## 🌟 Funcionalidades

* ☀️ **Controle Real de Brilho (DDC/CI):** Ajusta diretamente o brilho físico da lâmpada/painel do monitor externo via protocolo VESA DDC/CI (Win32 `dxva2.dll`).
* 🌙 **Anti Luz Azul Real por Hardware:** Redução física do canal azul (Blue Gain VCP 0x1A) no próprio painel do monitor, mantendo contraste nítido e sem impacto de performance.
* ⚡ **Prevenção de Travamentos (Debounce de 150ms):** Proteção inteligente contra bombardeamento do barramento I2C, evitando *timeouts* no driver da placa de vídeo (AMD Radeon / Intel / NVIDIA).
* 🔲 **Interface Moderna sem Bordas (*Frameless*):** Tema escuro contemporâneo, cabeçalho personalizado e janela arrastável com cantos arredondados.
* 📌 **Bandeja do Sistema (*System Tray*):** Ícone personalizado de Sol/Lua perto do relógio com menu rápido de modos pré-definidos.
* 🚀 **Iniciar com o Windows:** Caixa de seleção integrada para inicialização automática com o sistema.
* 🛡️ **Confirmação Inteligente ao Fechar:** Ao clicar em `✕`, permite escolher entre **Minimizar** para a bandeja ou **Fechar** (restaurando as cores originais de fábrica).

---

## 🎛️ Modos Pré-definidos

* ☀️ **100% Dia Claro:** Brilho máximo (100%) e temperatura neutra (0% calor).
* 💻 **75% Padrão:** Nível balanceado para trabalho diário no PC.
* 📖 **45% Leitura:** Luz moderada com toque suave de calor (35%) para leitura prolongada.
* 🌙 **20% Noturno:** Luz baixa com forte corte de luz azul (70%) para ambientes escuros.
* 🌑 **5% Mínimo:** Nível ultra baixo e máximo corte de azul (85%) para a madrugada.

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

---

## 📄 Licença
Distribuído sob a licença MIT.
