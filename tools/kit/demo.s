; ROM de demonstracao propria (homebrew): carrega o conjunto grafico e move o Tuim.
; ca65 demo.s -o demo.o && ld65 -C demo.cfg demo.o -o demo.sfc 
.p816
.smart
.segment "ZEROPAGE"
px:      .res 2
py:      .res 2
vy:      .res 2
tempo:   .res 2
nmi_ok:  .res 1
face:    .res 1
quadro:  .res 1
joy:     .res 2
ex:      .res 1
.segment "BSS"
oam:     .res 544

.macro DMA_VRAM origem, destino, tamanho
        ldx #destino
        stx $2116
        ldx #$1801
        stx $4300
        ldx #.loword(origem)
        stx $4302
        lda #^origem
        sta $4304
        ldx #tamanho
        stx $4305
        lda #1
        sta $420B
.endmacro
.macro DMA_CGRAM origem, cor, tamanho
        lda #cor
        sta $2121
        ldx #$2200
        stx $4300
        ldx #.loword(origem)
        stx $4302
        lda #^origem
        sta $4304
        ldx #tamanho
        stx $4305
        lda #1
        sta $420B
.endmacro

.segment "CODE"
reset:  sei
        clc
        xce
        rep #$38                ; A, X e Y de 16 bits, sem modo decimal
        ldx #$1FFF
        txs
        lda #0
        tcd
        sep #$20
        phk
        plb
        lda #$8F
        sta $2100               ; tela apagada
        stz $4200
        stz $420B
        stz $420C
        ldx #$2101              ; zera os registradores graficos
limpa:  stz a:$0000,x
        stz a:$0000,x
        inx
        cpx #$2134
        bne limpa
        ldx #0
ram:    stz a:$0000,x
        inx
        cpx #$1F00
        bne ram
        lda #$80
        sta $2115
        DMA_VRAM cen_chr, $0000, (cen_fim - cen_chr)
        DMA_VRAM cena,    $1000, 2048
        DMA_VRAM spr_chr, $4000, (spr_fim - spr_chr)
        DMA_CGRAM cen_pal, 0, 32
        DMA_CGRAM tuim_pal, 128, 32
        DMA_CGRAM cri_pal, 144, 32
        lda #$62
        sta $2101
        lda #$01
        sta $2105
        lda #$10
        sta $2107
        lda #$11
        sta $212C               ; BG1 e sprites
        lda #$FF
        sta $210E
        stz $210E
        ldx #0
        lda #$F0
esc:    sta oam,x               ; esconde todos os sprites
        inx
        cpx #512
        bne esc
        ldx #32
        stx px
        ldx #114
        stx py
        lda #$81
        sta $4200               ; NMI e leitura automatica do controle
        lda #$0F
        sta $2100
        cli

laco:   wai
        lda nmi_ok
        beq laco
        stz nmi_ok
        rep #$20
        inc tempo
        lda joy
        bit #$0200              ; esquerda
        beq nesq
        lda px
        beq nesq
        dec px
        sep #$20
        lda #$40
        sta face
        rep #$20
.a16
nesq:   lda joy
        bit #$0100              ; direita
        beq ndir
        lda px
        cmp #224
        bcs ndir
        inc px
        sep #$20
        stz face
        rep #$20
.a16
ndir:   lda py
        cmp #114
        bcc noar
        lda #114
        sta py
        stz vy
        lda joy
        bit #$8000              ; B pula
        beq fisica
        lda #$FFF9
        sta vy
        bra fisica
.a16
noar:   lda tempo
        and #3
        bne fisica
        inc vy
.a16
fisica: clc
        lda py
        adc vy
        sta py
        cmp #114
        bcc animar
        lda #114
        sta py
.a16
animar: lda py
        cmp #114
        bcs chao
        lda vy
        bmi subir
        sep #$20
        lda #72                 ; cair
        bra pronto
.a16
subir:  sep #$20
        lda #68                 ; pular
        bra pronto
.a16
chao:   lda joy
        bit #$0300
        beq parado
        lda tempo
        lsr
        lsr
        lsr
        and #3
        tax
        sep #$20
        lda f:passos,x
        bra pronto
.a16
parado: lda tempo
        and #$0070
        sep #$20
        beq pisca
        lda #0
        bra pronto
.a8
pisca:  lda #4
.a8
pronto: sta quadro
        lda px
        sta oam
        lda py
        sta oam+1
        lda quadro
        sta oam+2
        lda face
        ora #$20                ; prioridade 2, paleta OBJ 0
        sta oam+3
        rep #$20
        lda tempo
        lsr
        and #$007F
        cmp #$0040
        bcc vai
        eor #$007F
        sep #$20
        sta ex
        lda #$62                ; volta: espelhado, paleta OBJ 1
        bra ini
.a16
vai:    sep #$20
        sta ex
        lda #$22
.a8
ini:    sta oam+7
        lda ex
        clc
        adc #150
        sta oam+4
        lda #114
        sta oam+5
        lda tempo
        lsr
        lsr
        lsr
        lsr
        and #1
        asl
        asl
        ora #$80
        sta oam+6
        lda #$0A                ; os dois sprites em 32x32
        sta oam+512
        jmp laco

nmi:    rep #$30
        pha
        phx
        phy
        sep #$20
        lda $4210
        ldx #0
        stx $2102
        ldx #$0400
        stx $4300
        ldx #.loword(oam)
        stx $4302
        stz $4304
        ldx #544
        stx $4305
        lda #1
        sta $420B
espera: lda $4212
        lsr
        bcs espera
        ldx $4218
        stx joy
        lda #1
        sta nmi_ok
        rep #$30
        ply
        plx
        pla
        rti
vazio:  rti
passos: .byte 8, 12, 64, 12

.segment "DADOS"
cen_chr: .incbin "graficos/cenario.chr"
cen_fim:
cena:    .incbin "graficos/cena.map"
spr_chr: .incbin "graficos/sprites.chr"
spr_fim:
cen_pal: .incbin "graficos/cenario.pal"
tuim_pal: .incbin "graficos/tuim.pal"
cri_pal: .incbin "graficos/cristalho.pal"

.segment "HEADER"
        .byte "TUIM DEMO            "
        .byte $20, $00, $06, $00, $01, $00, $00
        .word $FFFF, $0000
        .word 0, 0, vazio, vazio, vazio, nmi, 0, vazio
        .word 0, 0, vazio, 0, vazio, vazio, reset, vazio
