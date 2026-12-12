local g = golly()

local patt = g.getcells(g.getrect())

local ruleName = g.getstring("Enter required rulename, file 0e0pcell_<rulename>_0xaG.mc should exist", "")
g.show("Openning ".."0e0pcell_"..ruleName.."_0xaG.mc")
g.open("0e0pcell_"..ruleName.."_0xaG.mc", false)
local cell = g.getcells(g.getrect())

g.new("metapattern"..ruleName)
local DNAtimelog = 24
local DNAFDlog = DNAtimelog-2
local DNAloopOctavoDist = 2^(DNAFDlog-3) // 3
local quadsize = 2^(DNAFDlog-3)--5*DNAloopOctavoDist
local halfsize = 2*quadsize
local size = 2*halfsize

for i=1,#patt-1,2 do
    g.putcells(cell,patt[i]*size,patt[i+1]*size)
end

g.setbase(2)
g.setstep(16)
