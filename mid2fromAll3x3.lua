local g = golly()
local ruleName = g.getstring("Enter required rulename, file TMid2<ruleName>.txt would be created, based on All3x3 in layout0 and 1st generation in layout1 (using layer 2)", "")

local RuleUsed = {}
RuleUsed["0000"]=0
if g.numlayers()<2 then
 g.error("Try again")
end
if g.numlayers()<3 then
 g.addlayer()
end
rulefile =  io.open("TMid2"..ruleName..".txt",'w')
g.setlayer(0)
all3x3=g.getcells(g.getrect())
g.setlayer(1)
all3x3g1=g.getcells(g.getrect())
g.setlayer(2)
g.new("MetaLayer")
g.setrule("meta")
step = 2
if #all3x3 % 2 ~= 0 then
 step = 3
end
for i=1,#all3x3,step do
 if step==2 or all3x3[i+2] % 2 == 1 then
  g.setcell(all3x3[i],all3x3[i+1],7)
 end
end
g.run(1)
step = 2
if #all3x3g1 % 2 ~= 0 then
 step = 3
end
for i=1,#all3x3g1,step do
 if step==2 or all3x3g1[i+2] % 2 == 1 then
  x,y=all3x3g1[i],all3x3g1[i+1]
  metafrom=tostring(g.getcell(x+1,y+1))..tostring(g.getcell(x+1,y))..tostring(g.getcell(x,y))..tostring(g.getcell(x,y+1))
  if RuleUsed[metafrom]==nil then
   RuleUsed[metafrom]=7
   --rulefile:write(metafrom.."\t7--("..tostring(x)..","..tostring(y)..") \n")
   rulefile:write(metafrom.."\t7\n")
   g.show(metafrom)
  end
 end
end
metarange=g.getrect()
for x=metarange[1],metarange[1]+metarange[3]-1 do
 for y=metarange[2],metarange[2]+metarange[4]-1 do
  metafrom=tostring(g.getcell(x+1,y+1))..tostring(g.getcell(x+1,y))..tostring(g.getcell(x,y))..tostring(g.getcell(x,y+1))
  if RuleUsed[metafrom]==nil then
   RuleUsed[metafrom]=0
   rulefile:write(metafrom.."\t0\n")
  end
 end
end
rulefile:close()
g.note("done")