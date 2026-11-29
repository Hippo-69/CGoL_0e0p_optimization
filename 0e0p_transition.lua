local g = golly()
local gp = require "gplus"
local gpt = require "gplus.text"
local pattern = gp.pattern
local all = pattern()

local startX,startY = tonumber('10000',8),tonumber('10000',8)
startX,startY = startX+5199791,startY+5199791

local function process_gap_lane(lane,type)
  g.show(lane.."("..string.len(lane).."|"..string.sub(lane,6,6)..")")
  if string.sub(lane,1,2)=='--' then
    return
  end
  local shift = tonumber(string.sub(lane,1,4),8)*256
  local val = tonumber(string.sub(lane,6,6))
  if type < 2 then
    local text = gpt.maketext(lane,"mono")
    all = all + text.state(4).t(startX-shift+20,startY-shift)
  end
  for i=shift,shift+146 do
    g.setcell(startX-i+8,startY-i,1)
    g.setcell(startX-i+12+val,startY-i,1)
    if type==1 then
      g.setcell(startX-i+23,startY-i,1)
    end
  end
  if type==2 and val>0 then
    for i=shift,shift+24*(val-1),24 do
      -- we should check the glider phase %8 and correct it!
      g.setcell(startX-2-i,startY-i,1)
      g.setcell(startX-1-i,startY-i,1)
      g.setcell(startX-i,startY-i,1)
      g.setcell(startX-2-i,startY+1-i,1)
      g.setcell(startX-1-i,startY+2-i,1)
    end
  end
  g.setcell(startX-shift+16+8,startY-shift+16,1)
  g.setcell(startX-shift+16+10,startY-shift+16,1)
  g.setcell(startX-shift+16+12,startY-shift+16,1)
end

local function process_gap_file(filename,type)
  gapfile=io.open(filename,"r")
  local gaplane
  repeat
    gaplane=gapfile:read()
    if not gaplane then
      gapfile:close()
      return
    end
    process_gap_lane(gaplane,type)
  until false
end

g.setlayer(0)
g.setrule("LifeHistory64")
process_gap_file("TLife2Mid.txt",0)
process_gap_file("TMid2Life.txt",1)
-- ^ computes texts "all"

all.display("transition")

process_gap_file("TLife2Mid.txt",0)
process_gap_file("TMid2Life.txt",1)
process_gap_file("TSet.txt",2)
-- ^ adds graphic
transition = g.getcells(g.getrect())
if g.numlayers()<2 then
 g.addlayer()
end
g.setlayer(1)
g.new("transitionLF")
g.setrule("LifeHistory64")
g.putcells(transition)
g.setrule("LifeHistoriesToLife")
g.run(1)
g.setrule("Life")
transitionLF = g.getcells(g.getrect())
g.open("gen.mc", false)
g.putcells(transitionLF)
g.save("gen.mc", "mc", false)
