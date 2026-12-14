local g = golly()
local ruleName = g.getstring("Enter required rulename, file gen_<rulename>.mc should exist", "")

g.open("gen_"..ruleName..".mc", false)
local genrect=g.getrect()
g.setrule("Life")
local gen = g.getcells({genrect[1]+5+3, genrect[2]+1+3, genrect[3]-5-3, genrect[4]-1-3})
local rep = 0x400000
for i=1,10 do
  table.insert(gen,gen[i]+rep)
end
g.new("0e0pcells_"..ruleName)
g.open("0e0pcell.mc", false)
g.putcells(gen,525424,-174574,0,1,-1,0,"or")
g.save("0e0pcell_"..ruleName.."_0x0G.mc","mc",false)
