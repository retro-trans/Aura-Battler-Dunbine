; Combat viewer (overlay ov2, loads at 0x80154200)
.psx
.open OV_IN, OV_OUT, 0x80154200
; enemy unit name: right edge at x = 304. Half the text width was subtracted, which pushed long names off the screen.
.org 0x80157de4
  sll   v0, v0, 3
.close
