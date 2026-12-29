; Name entry for Latin names (overlay ov3, loads at 0x80154200).
; Letters are picked from full-width cells and stored as one ASCII byte each: 10 letters + 10 letters (was 5 + 5).
; Buffer NAME: 0..9 first name, 10..11 separator, 12..21 surname, padded with spaces.
.psx
.open OV_IN, OV_OUT, 0x80154200
NAME    equ 0x801703c0
POS     equ 0x801783d4          ; cursor, byte offset (halfword)
FWIDTHS equ 0x8006fc8c + 95*11
; moves by one byte instead of two
.org 0x8015648c
  addiu a0, zero, -1
.org 0x80156498
  addiu a0, zero, 1
.org 0x80156594                 ; no kana voicing marks: always take the plain path
  b     0x80156668
.org 0x80156688
  addiu a0, zero, -1
.org 0x801566dc
  jal   put_letter
.org 0x801566e8
  addiu a0, zero, 1
.org 0x8015671c
  addiu a0, zero, -1
.org 0x80156728
  addiu a2, zero, 1
.org 0x80156a50                 ; label row: draw English labels, the buttons still read the Japanese codes
  lui   v0, hi(labels)
  addiu v0, v0, lo(labels)
  sw    zero, 0x10(sp)
  b     0x80156a88
  sw    v0, 0x14(sp)
.org 0x80156a90
  nop
.org 0x80156c10                 ; arrow x = end of the letters before the cursor
  jal   arrow_x
  nop
  b     0x80156c34
  nop
.org 0x80156fc8
  addiu a2, zero, 1
.org 0x80156fe8
  addiu a0, zero, 1
.org 0x80156ff8
  addiu a0, zero, -1
.org 0x80157004
  addiu a2, zero, 1
; the unused kana voicing routine makes room for the new code
.org 0x80157050
.area 0x80157194 - ., 0
put_letter:                     ; a0 buffer, a1 full-width character
  lbu   t0, 0(a1)
  lbu   t1, 1(a1)
  li    t2, 0x82
  bne   t0, t2, @@punct
  sltiu t2, t1, 0x81
  bnez  t2, @@store
  addiu t3, t1, -0x1f           ; digits and capitals
  b     @@store
  addiu t3, t1, -0x20           ; small letters
@@punct:
  li    t3, 0x27
  li    t2, 0x66
  beq   t1, t2, @@store
  li    t2, 0x7c
  beq   t1, t2, @@store
  li    t3, 0x2d
  li    t3, 0x2e
@@store:
  jr    ra
  sb    t3, 0(a0)
arrow_x:                        ; returns a2
  lui   t0, hi(POS)
  lh    t0, lo(POS)(t0)
  li    t1, NAME
  addu  t0, t0, t1
  li    a2, -3                    ; the caller adds 0x86
@@loop:
  sltu  t2, t1, t0
  beqz  t2, @@end
  lbu   t3, 0(t1)
  addiu t1, t1, 1
  addiu t3, t3, -0x20
  bltz  t3, @@loop
  li    t4, FWIDTHS
  addu  t4, t4, t3
  lbu   t4, 0(t4)
  b     @@loop
  addu  a2, a2, t4
@@end:
  jr    ra
  nop
trim:                           ; a0 text, a1 length -> v0 length without trailing spaces; also ends the string there
  li    t0, 0x20
@@loop:
  blez  a1, @@end
  addu  t1, a0, a1
  lbu   t2, -1(t1)
  nop
  bne   t2, t0, @@end
  nop
  sb    zero, -1(t1)
  b     @@loop
  addiu a1, a1, -1
@@end:
  jr    ra
  move  v0, a1
.endarea
.org 0x8015731c
.area 0x80157390 - ., 0         ; move the cursor by a0
  lui   a1, hi(POS)
  lh    v0, lo(POS)(a1)
  nop
  addu  v0, v0, a0
  bgez  v0, @@low
  nop
  move  v0, zero
@@low:
  slti  v1, v0, 0x17
  bnez  v1, @@high
  addiu v1, v0, -10
  li    v0, 0x16
@@high:
  sltiu v1, v1, 2
  beqz  v1, @@store
  nop
  bgtz  a0, @@store
  li    v0, 12
  li    v0, 9
@@store:
  jr    ra
  sh    v0, lo(POS)(a1)
.endarea
.org 0x80157390
  j     trim
  nop
; label codes and pages
.org 0x80154204
  .sjis "空白　空白　空白　空白　削除　終了"
.org 0x80154540
  .db 0x20, 0, 0, 0
.org 0x80154544
  .fill 10, 0x20
  .db 0
.macro page, r1, r2, r3, r4, r5, r6
  .org 0x80154200 + r1
    .sjis "ＡＢＣＤＥ　ＦＧＨＩＪ　ＫＬＭＮＯ"
  .org 0x80154200 + r2
    .sjis "ＰＱＲＳＴ　ＵＶＷＸＹ　Ｚ－’．　"
  .org 0x80154200 + r3
    .sjis "ａｂｃｄｅ　ｆｇｈｉｊ　ｋｌｍｎｏ"
  .org 0x80154200 + r4
    .sjis "ｐｑｒｓｔ　ｕｖｗｘｙ　ｚ　　　　"
  .org 0x80154200 + r5
    .sjis "０１２３４　５６７８９　　　　　　"
  .org 0x80154200 + r6
    .sjis "空白　空白　空白　空白　削除　終了"
.endmacro
  page 0x31c, 0x2f8, 0x2d4, 0x2b0, 0x28c, 0x268
  page 0x244, 0x220, 0x1fc, 0x1d8, 0x1b4, 0x190
  page 0x16c, 0x148, 0x124, 0x100, 0x0dc, 0x0b8
.org 0x801703c0
  .ascii "Shunji    "
  .db 0x20, 0x01
  .ascii "Izawa       "
  .db 0
; page 3 (symbols) shows page 2
.org 0x8016fd68 
  .dw 0x8015436c
.org 0x8016fdf0
  .dw 0x80154348
.org 0x8016fe78
  .dw 0x80154324
.org 0x8016ff00
  .dw 0x80154300
.org 0x8016ff88
  .dw 0x801542dc
.org 0x801702bc                 ; "Is this right?" is read four bytes after where the original text starts
  .fill 28, 0
.org 0x801702b8
  .db 0,0,0,0
  .ascii "Is this right?"
  .db 0
; the symbol strings are no longer used
.org 0x80154228
labels:
  .ascii "              Space                 Del     End"
  .db 0
; Glossary list: titles not seen yet are masked. The game wrote two-byte question marks from the end, which breaks on odd lengths.
.org 0x8016eb60
  addiu s5, zero, '?'
.org 0x8016ec24
  addiu a0, a1, -1
.org 0x8016ec3c
  sb    s5, -1(v1)
.org 0x8016ec44
  nop
; Save and load screen: "Save"/"Load" 2 pixels up, the page counter 2 pixels down, so they no longer touch
.org 0x8016b1f0
  addiu a1, zero, 0x17
.org 0x8016b250
  addiu a1, zero, 0x26
.close
