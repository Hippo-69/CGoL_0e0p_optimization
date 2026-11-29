local g = golly()
local gp = require "gplus"
local gpo = require "gplus.objects"
local gpt = require "gplus.text"
local pattern = gp.pattern

local patt = pattern(); patt.array = g.getcells(g.getrect())

g.open("0e0pcell_0xaG.mc", false)
local cell=pattern(); cell.array = g.getcells(g.getrect())

g.new("metapattern")
local DNAtimelog = 24
local DNAFDlog = DNAtimelog-2
local DNAloopOctavoDist = 2^(DNAFDlog-3) // 3
local quadsize = 2^(DNAFDlog-3)--5*DNAloopOctavoDist
local halfsize = 2*quadsize
local size = 2*halfsize

for i=1,#patt.array-1,2 do
    g.putcells(cell.array,patt.array[i]*size,patt.array[i+1]*size)
end

g.setbase(2)
g.setstep(16)
