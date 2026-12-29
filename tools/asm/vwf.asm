; Variable-width text renderer for Aura Battler Dunbine - Seisenshi Densetsu (SLPS-02390 Rev 1)
; Replaces the three glyph drawing routines in place. Text may mix one-byte ASCII (proportional) and Shift-JIS
; pairs (13 px advance as in the original). Runs are drawn as strips into the 256x252 4bpp glyph sheet and shown
; with one sprite + one shadow sprite per strip (the original used two sprites per character).
.psx
.fixloaddelay
.open EXE_IN, EXE_OUT, 0x8000f800

SHEET    equ 0x80112880      ; 4bpp sheet in RAM, 128 bytes per line, uploaded once per frame
COUNTER  equ 0x8011a880      ; was glyph count; now row*256 + x (still 0 = nothing to upload)
LUT      equ 0x80080800      ; nibble -> 4 pixels, 32 bytes per colour
GLYPH    equ 0x80021464      ; Shift-JIS glyph lookup, unchanged
SPRITE_A equ 0x80016fd8
SPRITE_B equ 0x8001dde0
FONT     equ 0x8006fc8c      ; over the unused Greek/Cyrillic/box glyphs, ends before 0x80070918
WIDTHS   equ FONT + 95*11

FRAME    equ 0x68
; frame: 10..1b call args, 20 rect(8), 28 y, 2c z, 30 colour pointer flag, 38.. saved registers

;---- DrawString(x, y, z, mode, colour, str) ----
.org 0x80020d38
.area 0x80020fbc - ., 0
  addiu sp, sp, -0x28
  sw    ra, 0x24(sp)
  lw    t0, 0x38(sp)
  lw    t1, 0x3c(sp)
  li    t2, 0x7fff
stub_tail:
  sw    t0, 0x10(sp)
  sw    t1, 0x14(sp)
  sw    t2, 0x18(sp)
  jal   core
  sw    zero, 0x1c(sp)
  lw    ra, 0x24(sp)
  nop
  jr    ra
  addiu sp, sp, 0x28

; core(x, y, z, mode, [10] colour, [14] str, [18] slots, [1c] per-slot colours)
core:
  addiu sp, sp, -FRAME
  sw    ra, 0x64(sp)
  sw    fp, 0x60(sp)
  sw    s7, 0x5c(sp)
  sw    s6, 0x58(sp)
  sw    s5, 0x54(sp)
  sw    s4, 0x50(sp)
  sw    s3, 0x4c(sp)
  sw    s2, 0x48(sp)
  sw    s1, 0x44(sp)
  sw    s0, 0x40(sp)
  move  s7, a0                  ; s7 screen x
  sw    a1, 0x28(sp)
  sw    a2, 0x2c(sp)
  move  fp, a3                  ; fp sprite mode
  lw    t0, FRAME+0x10(sp)
  lw    s0, FRAME+0x14(sp)      ; s0 text
  lw    t1, FRAME+0x18(sp)
  lw    s2, FRAME+0x1c(sp)      ; s2 colours come from the line buffer
  sll   t1, t1, 1
  blez  t1, core_ret
  addu  s1, s0, t1              ; s1 text end
  sll   t0, t0, 5
  li    s3, LUT
  addu  s3, s3, t0              ; s3 colour table
  jal   strip_begin
  nop
core_next:
  sltu  t0, s0, s1
  beqz  t0, core_end
  lbu   a0, 0(s0)
  nop
  beqz  a0, core_end
  nop
  beqz  s2, @@colour_ok
  li    t0, -2
  and   t0, t0, s0
  lh    t0, -0x3c(t0)
  nop
  sll   t0, t0, 5
  li    s3, LUT
  addu  s3, s3, t0
@@colour_ok:
  sltiu t0, a0, 0x80
  beqz  t0, core_wide
  sltiu t0, a0, 0x20
  bnez  t0, core_next           ; filler byte
  addiu s0, s0, 1
  addiu a0, a0, -0x20
  li    t0, WIDTHS
  addu  t0, t0, a0
  lbu   a2, 0(t0)
  sll   t0, a0, 3
  sll   t1, a0, 1
  addu  t0, t0, t1
  addu  t0, t0, a0
  li    t1, FONT
  addu  s6, t1, t0              ; s6 glyph rows
  jal   strip_fit
  move  a0, a2
  move  a0, s6
  jal   draw8
  li    a1, 1
  b     core_next
  nop
core_wide:
  jal   GLYPH
  move  a0, s0
  addiu s0, s0, 2
  bgez  v0, @@none
  li    t0, -2
  beq   v0, t0, @@none
  li    t0, -1
  bne   v0, t0, @@have
  nop
@@none:
  li    v0, BLANK
@@have:
  move  s6, v0
  jal   strip_fit
  li    a0, 13
  move  a0, s6
  li    a1, 2
  jal   draw8
  li    a2, 8
  addiu a0, s6, 1
  li    a1, 2
  jal   draw8
  li    a2, 5
  b     core_next
  nop
core_end:
  jal   strip_flush
  nop
core_ret:
  j     core_exit
  nop
.endarea

;---- DrawStringN(x, y, z, mode, colour, str, slots) ----
.org 0x80020fbc
.area 0x8002122c - ., 0
  addiu sp, sp, -0x28
  sw    ra, 0x24(sp)
  lw    t0, 0x38(sp)
  lw    t1, 0x3c(sp)
  lw    t2, 0x40(sp)
  j     stub_tail
  nop

; start a strip after the last one: s5 = row, s4 = pen x (8 px aligned), strip start is kept in rect.u
strip_begin:
  lui   t2, hi(COUNTER)
  lw    t0, lo(COUNTER)(t2)
  nop
  srl   s5, t0, 8
  andi  s4, t0, 0xff
  addiu s4, s4, 7
  srl   s4, s4, 3
  sll   s4, s4, 3
  sltiu t0, s4, 224
  bnez  t0, @@row_ok
  nop
  addiu s5, s5, 1
  move  s4, zero
@@row_ok:
  sltiu t0, s5, 21
  bnez  t0, @@clear
  sh    s4, 0x20(sp)
  move  s1, s0                  ; sheet full: stop drawing instead of overrunning it
  li    s5, 20
  li    s4, 248
  li    t0, 0x7fff
  jr    ra
  sh    t0, 0x20(sp)            ; negative width: strip_flush shows nothing
@@clear:
  addiu t9, ra, 0
  bal   sheet_ptr               ; t8 = address of the word under the pen
  li    t1, 11
@@loop:
  sw    zero, 0(t8)
  addiu t1, t1, -1
  bnez  t1, @@loop
  addiu t8, t8, 128
  jr    t9
  nop

sheet_ptr:                      ; t8 = SHEET + s5*12*128 + (s4>>3)*4   (keeps everything else but t0)
  sll   t0, s5, 1
  addu  t0, t0, s5
  sll   t0, t0, 9
  li    t8, SHEET
  addu  t8, t8, t0
  srl   t0, s4, 3
  sll   t0, t0, 2
  jr    ra
  addu  t8, t8, t0

; make sure a glyph of a0 pixels fits into this strip, otherwise show the strip and start another one
strip_fit:
  addu  t0, s4, a0
  sltiu t0, t0, 249
  bnez  t0, @@ok
  nop
  addiu sp, sp, -0x10
  sw    ra, 0xc(sp)
  sw    a2, 0x8(sp)
  jal   strip_flush2
  nop
  jal   strip_begin2
  nop
  lw    a2, 0x8(sp)
  lw    ra, 0xc(sp)
  addiu sp, sp, 0x10
@@ok:
  jr    ra
  nop

; draw 11 rows of 8 pixels at the pen: a0 rows, a1 step, a2 advance. The word after the pen is always overwritten,
; so nothing has to be cleared except the first word of a strip.
draw8:
  addiu t9, ra, 0
  bal   sheet_ptr
  andi  t7, s4, 7
  sll   t7, t7, 2               ; t7 bit shift
  li    t6, 31
  subu  t6, t6, t7
  li    t5, 11
@@row:
  lbu   t0, 0(a0)
  addu  a0, a0, a1
  srl   t1, t0, 4
  sll   t1, t1, 1
  addu  t1, t1, s3
  lhu   t1, 0(t1)
  andi  t2, t0, 15
  sll   t2, t2, 1
  addu  t2, t2, s3
  lhu   t2, 0(t2)
  lw    t3, 0(t8)
  sll   t2, t2, 16
  or    t1, t1, t2
  sllv  t2, t1, t7
  or    t3, t3, t2
  sw    t3, 0(t8)
  srl   t1, t1, 1
  srlv  t1, t1, t6
  sw    t1, 4(t8)
  addiu t5, t5, -1
  bnez  t5, @@row
  addiu t8, t8, 128
  jr    t9
  addu  s4, s4, a2
.endarea

;---- DrawLine(x, y, z, line, slots): colour per slot at +0, text at +0x3c ----
.org 0x8002122c
.area 0x80021464 - ., 0
  addiu sp, sp, -0x28
  sw    ra, 0x24(sp)
  lw    t2, 0x38(sp)
  addiu t1, a3, 0x3c
  li    a3, 1
  sw    zero, 0x10(sp)
  sw    t1, 0x14(sp)
  sw    t2, 0x18(sp)
  li    t0, 1
  jal   core
  sw    t0, 0x1c(sp)
  lw    ra, 0x24(sp)
  nop
  jr    ra
  addiu sp, sp, 0x28

; show the finished strip. Runs on core's stack frame; a0..a3, t0..t9 are lost
strip_flush:
  addiu sp, sp, -0x10
  sw    ra, 0xc(sp)
  jal   strip_flush2
  nop
  lw    ra, 0xc(sp)
  jr    ra
  addiu sp, sp, 0x10
strip_flush2:                   ; core frame is at sp+0x10
  addiu sp, sp, -0x20
  sw    ra, 0x1c(sp)
  lhu   t0, 0x50(sp)            ; strip start
  nop
  subu  t1, s4, t0
  blez  t1, @@none
  sll   t2, s5, 1
  addu  t2, t2, s5
  sll   t2, t2, 2
  sh    t2, 0x52(sp)
  sh    t1, 0x54(sp)
  li    t2, 12
  sh    t2, 0x56(sp)
  sll   t0, s5, 8
  or    t0, t0, s4
  lui   t2, hi(COUNTER)
  sw    t0, lo(COUNTER)(t2)
  li    a0, 0x66
  jal   sprite
  move  a1, zero
  li    a0, 0x67
  jal   sprite
  li    a1, 1
  lhu   t1, 0x54(sp)
  nop
  addu  s7, s7, t1
@@none:
  lw    ra, 0x1c(sp)
  nop
  jr    ra
  addiu sp, sp, 0x20
sprite:                         ; a0 texture, a1 offset; frame of strip_flush2 at sp
  lw    a2, 0x58(sp)            ; y
  addu  t1, s7, a1
  addiu t3, sp, 0x50            ; rect
  bnez  fp, @@mode_b
  addu  t2, a2, a1
  lw    t0, 0x5c(sp)            ; z
  addiu sp, sp, -0x20
  sw    ra, 0x1c(sp)
  sw    t0, 0x10(sp)
  sw    zero, 0x14(sp)
  sw    t3, 0x18(sp)
  move  a1, a0
  move  a0, zero
  move  a2, t1
  jal   SPRITE_A
  move  a3, t2
  b     @@out
  nop
@@mode_b:
  addiu sp, sp, -0x20
  sw    ra, 0x1c(sp)
  sw    t3, 0x10(sp)
  move  a1, t1
  move  a2, t2
  jal   SPRITE_B
  move  a3, zero
@@out:
  lw    ra, 0x1c(sp)
  nop
  jr    ra
  addiu sp, sp, 0x20
strip_begin2:                   ; strip_begin called from strip_fit: core frame is 0x10 higher
  addiu t4, sp, 0
  addiu sp, sp, 0x10
  addiu t3, ra, 0
  jal   strip_begin
  nop
  move  sp, t4
  jr    t3
  nop
core_exit:
  lw    ra, 0x64(sp)
  lw    fp, 0x60(sp)
  lw    s7, 0x5c(sp)
  lw    s6, 0x58(sp)
  lw    s5, 0x54(sp)
  lw    s4, 0x50(sp)
  lw    s3, 0x4c(sp)
  lw    s2, 0x48(sp)
  lw    s1, 0x44(sp)
  lw    s0, 0x40(sp)
  jr    ra
  addiu sp, sp, FRAME
.endarea

;---- font, blank glyph, helpers ----
.org FONT
.area 0x80070918 - ., 0
  .incbin FONT_BIN
  .align 4
BLANK:
  .fill 24, 0
; name_copy(dst, fmt, src): copy a name into the line buffer; odd lengths get a filler byte so that text stays in slots
name_copy:
  move  t1, a0
@@loop:
  lbu   t0, 0(a2)
  addiu a2, a2, 1
  beqz  t0, @@end
  nop
  sb    t0, 0(t1)
  b     @@loop
  addiu t1, t1, 1
@@end:
  subu  t0, t1, a0
  andi  t0, t0, 1
  beqz  t0, @@even
  li    t0, 1
  sb    t0, 0(t1)
  addiu t1, t1, 1
@@even:
  sb    zero, 0(t1)
  jr    ra
  sb    zero, 1(t1)
.endarea

;---- control codes ff0d / ff0e (insert name): round the slot count up ----
.org 0x80023f58
  jal   name_copy
.org 0x80023f60
  addiu v0, s3, 1
  nop
.org 0x80024014
  jal   name_copy
.org 0x8002401c
  addiu v0, s3, 1
  nop
;---- attack forecast: Front/Side/Rear start at x = 8 instead of 12, so "Front" clears the hit rate ----
.org 0x8003668c
  addiu a0, zero, 8
.org 0x800366d0
  addiu a0, zero, 8
;---- same panel: ammunition count 4 pixels to the left, clear of the frame ----
.org 0x8003665c
  addiu a0, zero, 0x32
.close
