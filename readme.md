# Laboratório Prático de Cibersegurança — Ransomware e Keylogger Simulados em Python

> **Aviso:** Este projeto foi desenvolvido exclusivamente para fins de aprendizado, pesquisa defensiva e demonstração técnica em ambiente local e isolado (`C:\_TMP`). Nunca utilize estes scripts em sistemas de terceiros, redes corporativas ou fora de cenários controlados sem autorização expressa.

---

## Sumário

- [Objetivo do Laboratório](#objetivo-do-laboratório)
- [Arquitetura e Estrutura do Projeto](#arquitetura-e-estrutura-do-projeto)
- [Fase 2 — Ransomware Simulado (`cryptography` / Fernet)](#fase-2--ransomware-simulado-cryptography--fernet)
- [Fase 3 — Keylogger Simulado (`pynput`)](#fase-3--keylogger-simulado-pynput)
- [Fase 4 — Defesas, Detecção e Mitigações](#fase-4--defesas-detecção-e-mitigações)
- [Fase 5 — Higiene do Repositório e Publicação](#fase-5--higiene-do-repositório-e-publicação)

---

## Objetivo do Laboratório

Simular de forma segura e reversível dois comportamentos clássicos de ameaças em *endpoints*:
1. **Criptografia simétrica de arquivos apresentando nota de resgate** em um diretório de testes isolado, seguida de restauração completa dos arquivos.
2. **Captura de eventos de teclado com registro temporal** e simulação segura de exfiltração via SMTP controlada por variáveis de ambiente.

A partir da observação prática de cada comportamento, o laboratório conecta os achados ofensivos a **controles preventivos, detectivos e de recuperação** aplicáveis a ambientes reais de infraestrutura e segurança.

---

## Arquitetura e Estrutura do Projeto

O ambiente foi estruturado em um diretório isolado para evitar qualquer impacto fora da massa de testes:

```text
_TMP/
├── arquivos_teste/     # 6 arquivos fictícios de teste (.txt, .xlsx, .docx)
├── images/             # Evidências visuais das execuções
├── keylogger/
│   └── keylogger_sim.py
├── ransomware/
│   ├── encrypt_sim.py
│   └── decrypt_sim.py
├── .gitignore
└── README.md
```

![Estrutura do laboratório e arquivos iniciais](images/1_estrutura_lab.jpg)

---

## Fase 2 — Ransomware Simulado (`cryptography` / Fernet)

### Funcionamento Técnico
- **`ransomware/encrypt_sim.py`:** Exige a flag explícita `--executar`, gera uma chave simétrica Fernet, percorre exclusivamente `arquivos_teste/`, cifra o conteúdo dos arquivos alvo e cria o arquivo `LEIA_ME_RESGATE.txt` com a relação dos itens afetados.
- **`ransomware/decrypt_sim.py`:** Carrega a chave de simulação, restaura o conteúdo original dos arquivos em `arquivos_teste/` e remove `LEIA_ME_RESGATE.txt`.

### Evidências de Execução

| Etapa | Descrição | Evidência |
| :--- | :--- | :--- |
| Estado inicial | Conteúdo original de `_Cafes.txt` antes da simulação | ![Arquivo original](images/2_arquivo_original.jpg) |
| Criptografia | Execução de `python ransomware/encrypt_sim.py --executar` | ![Execução da criptografia](images/3_ransomware_encrypt.jpg) |
| Conteúdo cifrado | Alteração do conteúdo de `_Cafes.txt` após criptografia Fernet | ![Arquivo cifrado](images/4_ransomware_decrypt.jpg) |
| Nota de resgate | Geração de `LEIA_ME_RESGATE.txt` listando os 6 arquivos | ![Nota de resgate](images/5_nota_resgate.jpg) |
| Restauração | Execução de `python ransomware/decrypt_sim.py` restaurando os arquivos | ![Restauração dos arquivos](images/6_ransomware_decrypt.jpg) |

---

## Fase 3 — Keylogger Simulado (`pynput`)

### Funcionamento Técnico
- **`keylogger/keylogger_sim.py`:** Utiliza `pynput.keyboard.Listener` para registrar teclas digitadas em um arquivo local (`captura_teclas.txt`) com marcação de início e fim de sessão, mapeando teclas especiais (`[BACKSPACE]`, `[TAB]`, `[ALT]`, `[CMD]`, etc.) e encerrando de forma limpa ao pressionar **ESC**.
- **Simulação segura de exfiltração SMTP:** Lê parâmetros (`LAB_SMTP_HOST`, `LAB_SMTP_PORT`, `LAB_SMTP_USER`, `LAB_SMTP_PASS`, `LAB_EMAIL_DESTINO`) apenas de variáveis de ambiente. Quando não configuradas, executa apenas um registro informativo `[SIMULAÇÃO SMTP]` sem realizar envio externo ou expor credenciais no código.

### Evidências de Execução
- **Execução e encerramento no terminal:** Captura controlada até `ESC` e saída `[SIMULAÇÃO SMTP]`.

![Execução do keylogger no terminal](images/7_keylogger_terminal.jpg)

- **Registro em `captura_teclas.txt`:** Exibição de timestamps, correções com `[BACKSPACE]`, trocas de janela e encerramento da sessão.

![Registro de teclas no arquivo de log](images/8_keylogger_log.jpg)

---

## Fase 4 — Defesas, Detecção e Mitigações

A tabela abaixo relaciona os comportamentos observados na simulação com medidas defensivas recomendadas em ambientes produtivos:

| Comportamento Simulado | Risco em Ambiente Real | Controles de Prevenção e Detecção | Mitigação e Resiliência |
| :--- | :--- | :--- | :--- |
| Criptografia em massa de arquivos (`encrypt_sim.py`) | Indisponibilidade de dados críticos e impacto operacional | Antivírus/EDR com análise comportamental, alertas de alterações rápidas em diretórios e controle de execução de scripts (`AppLocker` / políticas de aplicação) | Backups **3-2-1** com cópias *offline* ou imutáveis e testes periódicos de restauração |
| Geração de nota e execução com privilégio de usuário | Propagação lateral ou alteração de arquivos acessíveis ao perfil | Princípio do **menor privilégio** (evitar uso de contas administrativas no dia a dia) e segmentação de rede | Planos de resposta a incidentes, isolamento imediato do *host* e validação de integridade |
| Captura contínua de teclas (`keylogger_sim.py`) | Exposição de credenciais, sessões e informações sensíveis | Monitoramento de *hooks* de teclado/API de entrada via EDR, inventário de softwares/scripts e alertas em SIEM | MFA resistente a *phishing*, *password managers* e conscientização contínua contra engenharia social |
| Exfiltração via SMTP / canais externos | Vazamento de dados corporativos para destinos não autorizados | *Firewall* e *egress filtering* bloqueando saída SMTP não autorizada e inspeção/telemetria de conexões externas anômalas | Classificação da informação, DLP (*Data Loss Prevention*) e revisão contínua de regras de perímetro |

---

## Fase 5 — Higiene do Repositório e Publicação

- **Sanitização via `.gitignore`:** Exclusão de chaves de simulação (`chave_simulacao.key`), logs capturados (`captura_teclas.txt`), caches (`__pycache__/`) e arquivos temporários do sistema.
- **Segurança do ambiente local:** Após concluir os testes e capturas no laboratório local, reativar a proteção em tempo real do **Windows Defender**.