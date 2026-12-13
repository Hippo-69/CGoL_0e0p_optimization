local g = golly()
local gp = require "gplus"
local gpt = require "gplus.text"
local pattern = gp.pattern
local all = pattern()

local startX,startY = tonumber('10000',8),tonumber('10000',8)
startX,startY = startX+5199791,startY+5199791

local ruleName = g.getstring("Enter required rulename, if file TMid2<rulename>.txt does not exist, Life rules would be used", "")

local RuleUsed = {}
local xorpatterns = {}
if g.numlayers()<2 then
 g.addlayer()
end

rulepartfile = nil
 
local noChangeWrite=True
local noRewrite=True
--type 0 Life2Mid, 1 Mid2Rule, 2 Encoding and current value (if commented)
local function process_gap_lane(lane,type)
  g.show(lane.."("..string.len(lane).."|"..string.sub(lane,6,6)..")")
  if string.sub(lane,1,2)=='--' then
    if string.sub(lane,1,4)=='----' then
      return
    end
    local spaceInd = string.find(lane.." "," ")
    xorrule = string.sub(lane,3,spaceInd-1)
    lane = string.sub(lane,spaceInd+1)
  else
    xorrule = ""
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
  if type == 1 then
    RuleUsed[shift]=val
    if rulepartfile ~= nil then
      rulepartfile:write(string.sub(lane,3,3)..",anyMid2,anyMid3,"..string.sub(lane,2,2)..","..string.sub(lane,1,1)..","..string.sub(lane,4,4)..",anyMid7,anyMid8,anyMid9,"..string.sub(lane,6,6).."\n")
    end
  elseif type == 2 then
    orival = val
    if val % 7 == 0 and RuleUsed[shift]~=nil then
      val = RuleUsed[shift]
    end
    if xorrule == "" then
      if val > 0 then
        for i=shift,shift+24*(val-1),24 do
           -- glider phase %8 is perfect
           g.setcell(startX-2-i,startY-i,1)
           g.setcell(startX-1-i,startY-i,1)
           g.setcell(startX-i,startY-i,1)
           g.setcell(startX-2-i,startY+1-i,1)
           g.setcell(startX-1-i,startY+2-i,1)
        end
        if noChangeWrite then 
           noChangeWrite = False
           g.note("ChangeWrite "..val)
        end
      end
    elseif orival ~= val then
      -- now this depends on the xorrule
      if xorpatterns[xorrule]==nil then
        g.setlayer(1)
        g.open("xorRule"..xorrule..".mc", false)
        -- state 5 corresponds to signal 7, while state 4 to signal 0
        xorpatterns[xorrule]={}
        xorpatterns[xorrule][7]=g.getcells(g.getrect())
        xorpatterns[xorrule][0]=g.getcells(g.getrect())
        for i=3,#xorpatterns[xorrule][0],3 do
          xorpatterns[xorrule][0][i]=9-xorpatterns[xorrule][0][i]
        end
        g.setlayer(0)
      end
      g.putcells(xorpatterns[xorrule][val],startX-shift-1,startY-shift,1,0,0,1,"or")
      g.show("rule "..xorrule.." val "..val..(startX-shift)..","..(startY-shift))
      if noRewrite then 
        noRewrite = False
        g.note("Rewrite "..val.." "..lane)
      end
      --g.note(xorpatterns[xorrule][val][1]..","..xorpatterns[xorrule][val][2]..","..xorpatterns[xorrule][val][3].."("..shift..")")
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
g.setrule("LifeHistory")
process_gap_file("TLife2Mid.txt",0)
process_gap_file("TMid2"..ruleName..".txt",1)
-- ^ computes texts "all"

all.display("transition")

rulepartfile = io.open("meta"..ruleName..".rule",'r')
if rulepartfile == nil then
  rulepartfile = io.open("meta"..ruleName..".rule",'w')
else
  rulepartfile = nil
end

process_gap_file("TLife2Mid.txt",0)
process_gap_file("TMid2"..ruleName..".txt",1)
process_gap_file("TSet.txt",2)

if rulepartfile then
  rulepartfile:close()
  rulepartfile = nil
end

-- ^ adds graphic
transition = g.getcells(g.getrect())
g.setlayer(1)
g.open("gen.mc", false)
g.setrule("LifeHistory")
g.putcells(transition)
g.setrule("LifeHistoriesToLife")
g.run(1)
g.setrule("Life")
g.setgen(0)
g.save("gen_"..ruleName..".mc", "mc", false)
g.setlayer(0)
