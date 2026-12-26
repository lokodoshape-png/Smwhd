# Testes da tela inicial e dos 3 saves (26/12/2026)

Rodados com `ferramentas/ui.sh "1 2"`, em Godot 4.4.1 no Linux, com teclado, controle e toque simulados. A parte 1 cria as campanhas e fecha o jogo; a parte 2 abre de novo e confere.

Resultado: 31 + 18 verificações, nenhuma falha.

1. START por teclado e por toque; menu com foco e CONTINUAR desligado sem saves.
2. Opções e créditos abrem, funcionam e voltam.
3. SAVE 01 criado por teclado, SAVE 02 por controle, SAVE 03 por toque.
4. Cada campanha avançou para um ponto, poder, vidas e moedas diferentes.
5. Depois de fechar e abrir, os três arquivos eram idênticos e cada um recuperou o seu progresso.
6. Novo jogo em arquivo ocupado pede confirmação; CANCELAR e ESC não alteram nada.
7. Excluir ou copiar um arquivo não altera os outros; copiar nunca sobrescreve.
8. Arquivo cortado é recuperado pela cópia de segurança; danificado aparece como tal, sem fechar o jogo.

Não testado: Windows real, aparelho Android real e controle físico.
