local g = golly()
range = g.getrect()
currange = g.getselrect()
restrange = {currange[1]+currange[3],currange[2]+currange[4],range[3]-currange[3]+range[1]-currange[1],range[4]-currange[4]+range[2]-currange[2]}
cells = g.getcells(restrange)
g.select({cells[1],cells[2],currange[3],currange[4]})
g.fitsel() 