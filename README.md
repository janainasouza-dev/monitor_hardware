# Monitor de Hardware

Programa leve para Windows que mostra em tempo real o uso de CPU, memória, disco e rede, além da temperatura da CPU. Feito em Python com `tkinter` e `psutil`, sem propagandas, sem coleta de dados e sem processos escondidos.

## Funcionalidades

- Uso da CPU em %, com número de núcleos/threads e frequência atual
- Gráfico do histórico da CPU (últimos 60 segundos)
- Temperatura da CPU (veja "Fontes de temperatura")
- Memória RAM usada e total
- Disco C: usado e total
- Velocidade de rede (download e upload)
- Sistema operacional e tempo ligado
- Opção "Sempre no topo"
- Barras que mudam de cor: verde (< 60%), amarelo (< 85%) e vermelho (≥ 85%)

## Estrutura do projeto

```
monitor_hardware.py   # código principal
icone.ico             # ícone da janela e do .exe
gerar_exe.bat         # gera o executável com PyInstaller
README.md             # este arquivo
```

## Requisitos

- Windows 10 ou superior
- Python 3.8+ (marcar **"Add Python to PATH"** na instalação)
- Bibliotecas:

| Biblioteca | Uso | Obrigatória |
|---|---|---|
| `psutil` | CPU, RAM, disco, rede | Sim |
| `wmi` | Leitura da temperatura | Só para temperatura |
| `pyinstaller` | Gerar o `.exe` | Só para gerar o `.exe` |

O `tkinter` já vem com o Python.

## Como executar

### Pelo VS Code ou terminal

```bash
pip install psutil wmi
python monitor_hardware.py
```

Para a temperatura funcionar, abra o VS Code (ou o terminal) **como administrador**.

### Pelo executável

1. Deixe `monitor_hardware.py`, `icone.ico` e `gerar_exe.bat` na mesma pasta
2. Dê duplo clique em `gerar_exe.bat`
3. O programa estará em `dist\MonitorHardware.exe`

O `.exe` já pede permissão de administrador ao abrir (`--uac-admin`).

Para abrir junto com o Windows: `Win+R` → `shell:startup` → coloque um atalho do `.exe` na pasta.

## Fontes de temperatura

O Windows não oferece a temperatura da CPU de forma simples, então o programa tenta três fontes, nesta ordem:

1. **LibreHardwareMonitor** (namespace WMI `root\LibreHardwareMonitor`), o mais preciso. Precisa estar aberto como administrador.
2. **OpenHardwareMonitor** (namespace WMI `root\OpenHardwareMonitor`), alternativa mais antiga.
3. **Sensor ACPI nativo** (`MSAcpi_ThermalZoneTemperature`), que não exige instalar nada. Depende da placa-mãe e mede uma "zona térmica", que nem sempre é a da CPU. O valor vem em décimos de Kelvin e é convertido com `valor / 10 - 273.15`.

Se nenhuma fonte responder, o programa mostra **N/D** no lugar da temperatura e continua funcionando normalmente.

## Como o código está organizado

| Parte | O que faz |
|---|---|
| `_conectar()`, `_temp_monitor()`, `temperatura_cpu()` | Conexão com o WMI e leitura da temperatura |
| `cor_nivel()` | Define a cor da barra conforme o uso |
| `fmt_bytes()` | Converte bytes em KB/MB/GB legíveis |
| `class Medidor` | Caixinha com título, valor, barra e detalhe (reutilizada para CPU, temperatura, RAM e disco) |
| `class Grafico` | Gráfico de linha com histórico, usando `deque(maxlen=60)` |
| `class App` | Janela principal; monta a interface e roda o loop de atualização |
| `App.atualizar()` | Lê todos os dados e se reagenda com `self.after(1000, ...)` |

Pontos importantes:

- A velocidade de rede é calculada pela diferença entre duas leituras dividida pelo tempo decorrido.
- A primeira chamada de `psutil.cpu_percent()` sempre retorna 0, por isso há uma chamada "descartável" antes do loop.
- O ícone é localizado via `sys._MEIPASS` (pasta temporária do PyInstaller) ou pela pasta do script, para funcionar nos dois casos.

## Personalização rápida

| Quero mudar... | Onde |
|---|---|
| Cores do tema | Constantes `BG`, `CARD`, `TEXTO`, `SUAVE`, `TRILHA`, `VERDE`, `AMARELO`, `VERMELHO`, `AZUL` |
| Intervalo de atualização | `self.after(1000, self.atualizar)` (valor em milissegundos) |
| Tamanho da janela | `self.geometry("460x720")` e `self.minsize(...)` |
| Tempo do gráfico | `Grafico(self, pontos=60)` (1 ponto por segundo) |
| Disco monitorado | `psutil.disk_usage("C:\\")` |
| Faixa da barra de temperatura | `(t - 30) / 70 * 100` (30 °C = vazia, 100 °C = cheia) |
| Limites de cor | Função `cor_nivel()` |

## Problemas comuns

| Problema | Solução |
|---|---|
| `python` não é reconhecido | Use `py monitor_hardware.py` ou reinstale o Python marcando o PATH |
| Temperatura mostra N/D | Rode como administrador, instale o `wmi` e confira se o PC expõe o sensor ACPI. Se não expor, use o LibreHardwareMonitor |
| Temperatura não muda | O sensor ACPI pode não refletir a CPU. Teste com carga alta (jogo ou teste de estresse) e, se ficar parada, use o LibreHardwareMonitor |
| Antivírus bloqueia o `.exe` | Falso positivo comum em executáveis do PyInstaller. Adicione o arquivo às exceções |
| Janela não fica no topo em um jogo | Jogos em tela cheia exclusiva cobrem tudo. Use modo janela ou janela sem bordas |
| Ícone não aparece no `.exe` | Confirme que `icone.ico` estava na mesma pasta ao rodar o `gerar_exe.bat` |

## Ideias para próximas versões

- [ ] Lista dos processos que mais consomem CPU e RAM
- [ ] Uso e temperatura da GPU
- [ ] Alerta (som ou cor) quando a temperatura passar de um limite
- [ ] Uso por núcleo da CPU
- [ ] Salvar histórico em CSV e gerar gráfico do dia
- [ ] Ícone na bandeja do sistema (`pystray`)
- [ ] Modo compacto (janela mínima sempre no topo)
- [ ] Escolher o disco a monitorar
- [ ] Leitura dos dados em thread separada
- [ ] Visual mais moderno com `customtkinter`

## Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.