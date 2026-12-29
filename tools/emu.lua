-- Batch driver for PCSX-Redux, started by tools/emu.py. Runs EMU_CMDS (a Lua list) one step per vsync.
local ffi = require('ffi')
local cmds, i, wait, held = EMU_CMDS, 1, 0, nil
local B = PCSX.CONSTS.PAD.BUTTON
local pad = PCSX.SIO0.slots[1].pads[1]
pcall(function() local s = PCSX.settings.spu s.Mute = true s.Volume = 0 s.Speed = EMU_SPEED or 20 end)
local function out(s) print('@@' .. s) end
local function shot(path)
  local s = PCSX.GPU.takeScreenShot()
  local f = Support.File.open(path, 'TRUNCATE')
  f:writeU32(s.width) f:writeU32(s.height) f:writeU32(tonumber(s.bpp))
  f:writeMoveSlice(s.data) f:close()
end
local function step()
  if wait > 0 then wait = wait - 1 return end
  if held then for _, b in ipairs(held) do pad.clearOverride(B[b]) end held = nil wait = EMU_GAP or 4 EMU_GAP = nil return end
  local c = cmds[i]
  if not c then out('done') PCSX.quit(0) return end
  i = i + 1
  local k = c[1]
  if k == 'wait' then wait = c[2]
  elseif k == 'press' then
    held = c[3] for _, b in ipairs(held) do pad.setOverride(B[b]) end wait = c[2]
  elseif k == 'shot' then shot(c[2])
  elseif k == 'vram' then
    local f = Support.File.open(c[2], 'TRUNCATE') f:writeMoveSlice(PCSX.GPU.getVRAM()) f:close()
  elseif k == 'ram' then
    local f = Support.File.open(c[2], 'TRUNCATE') f:write(PCSX.getMemPtr(), 0x200000) f:close()
  elseif k == 'save' then
    local f = Support.File.open(c[2], 'TRUNCATE') f:writeMoveSlice(PCSX.createSaveState()) f:close()
  elseif k == 'load' then
    out('load ' .. tostring(PCSX.loadSaveState(Support.File.open(c[2], 'READ')))) wait = 2
  elseif k == 'poke' then
    local m = PCSX.getMemPtr() for n = 1, #c[3] do m[c[2] % 0x200000 + n - 1] = c[3]:byte(n) end
  elseif k == 'mash' then                                   -- Circle every c[3] frames, at most c[2] times, until no enemy unit is alive
    local m, alive = PCSX.getMemPtr(), 0
    for n = -1, 23 do local o = 0x112106 + 70 * n if m[o + 3] ~= 255 and m[o + 2] ~= 255 and m[o + 10] + m[o + 11] > 0 and m[o + 8] + m[o + 9] > 0 then alive = alive + 1 end end
    if alive == 0 or c[2] <= 0 then out('mash end, enemies ' .. alive .. ', presses left ' .. c[2])
    else c[2] = c[2] - 1 i = i - 1 held = {'CIRCLE'} pad.setOverride(B.CIRCLE) wait = 4 c.gap = true end
    if c.gap then EMU_GAP = c[3] end
  elseif k == 'lua' then local ok, e = pcall(loadstring(c[2])) if not ok then out('lua error ' .. tostring(e)) end
  end
end
EMU_L = PCSX.Events.createEventListener('GPU::Vsync', function()
  local ok, e = pcall(step) if not ok then out('ERR ' .. tostring(e)) PCSX.quit(1) end
end)
